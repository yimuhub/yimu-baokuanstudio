"""企业级大模型网关中枢与供应商控制台 (OpenAI 兼容 /v1/chat/completions)。

支持主流全球与国产大模型供应商一键切换、毫秒级连通性测速 (Ping)、多 Agent 智能分工路由。
"""
from __future__ import annotations
import logging
import threading
import time
from pathlib import Path

import httpx

from core import provider_registry as _reg

logger = logging.getLogger(__name__)
BASE = Path(__file__).resolve().parent.parent
_CFG_CACHE: dict = {}
_ORIG_RAW_CONFIG = _reg.raw_config

# ---------------------------------------------------------------------------
# 模块级共享 httpx 连接池（v15.9.8）
# why：此前每次调用都 `with httpx.Client(...)` 新建——每请求都要完整 TCP+TLS
# 握手，高并发下延迟与 fd 开销成倍增加。httpx.Client 本身线程安全，可全局
# 共享；按 (timeout, trust_env, follow_redirects) 分桶以兼容既有各异的参数。
# 传输层异常后连接池里可能残留坏连接，用 _drop_http_client 丢弃重建。
# ---------------------------------------------------------------------------
_HTTP_CLIENTS: dict[tuple, httpx.Client] = {}
_HTTP_CLIENTS_LOCK = threading.Lock()


def _get_http_client(timeout: float, *, trust_env: bool = True,
                     follow_redirects: bool = False) -> httpx.Client:
    """取（或建）共享 httpx 客户端；调用方**不要** close 它。

    兼容性说明：测试会用 monkeypatch 把 ``httpx.Client`` 换成假实现。
    缓存里若还留着「上一个工厂」创建的实例，直接返回会绕过打桩——
    因此除 ``is_closed`` 外，还校验缓存实例的**确切类型**与当前工厂一致，
    不一致（工厂被换）就重建。getattr 兜底兼容无 is_closed 属性的假对象。
    """
    key = (round(float(timeout), 3), bool(trust_env), bool(follow_redirects))
    cli = _HTTP_CLIENTS.get(key)
    if cli is not None and type(cli) is httpx.Client and not getattr(cli, "is_closed", False):
        return cli
    with _HTTP_CLIENTS_LOCK:
        cli = _HTTP_CLIENTS.get(key)
        if cli is None or type(cli) is not httpx.Client or getattr(cli, "is_closed", False):
            cli = httpx.Client(timeout=timeout, trust_env=trust_env,
                               follow_redirects=follow_redirects)
            _HTTP_CLIENTS[key] = cli
        return cli


def _drop_http_client(client: httpx.Client) -> None:
    """传输层异常后丢弃该客户端（含连接池），下次取用时重建。"""
    try:
        client.close()
    except Exception:
        pass
    with _HTTP_CLIENTS_LOCK:
        for k, v in list(_HTTP_CLIENTS.items()):
            if v is client:
                _HTTP_CLIENTS.pop(k, None)

# 13 大主流模型供应商企业级预设（含国产主力：火山引擎、混元、星火、百川等）
MODEL_PROVIDERS = {
    "yimu_official": {
        "id": "yimu_official",
        "name": "一幕·YIMU 官方",
        "icon": "🎭",
        "badge": "官方计费",
        "base_url": "https://gateway.yimu.studio/v1",
        "default_model": "yimu-chat",
        "models": ["yimu-chat", "yimu-reasoner", "yimu-vision"],
        "doc_url": "https://yimu.studio",
        "tips": "官方通道：按实际 Token 消耗扣减会员额度，免去自备 Key 的麻烦",
        "official": True,
        "metered": True,
    },
    "deepseek": {
        "id": "deepseek",
        "name": "DeepSeek 深度求索 (官方)",
        "icon": "🚀",
        "badge": "爆款推荐",
        "base_url": "https://api.deepseek.com",
        "default_model": "deepseek-chat",
        "models": ["deepseek-chat", "deepseek-reasoner"],
        "doc_url": "https://platform.deepseek.com",
        "tips": "V3 文案极佳，R1 深度思考适合反思与逻辑解构，性价比天花板"
    },
    "openai": {
        "id": "openai",
        "name": "OpenAI (GPT-4o / o1 / DALL-E)",
        "icon": "🧠",
        "badge": "全球旗舰",
        "base_url": "https://api.openai.com/v1",
        "default_model": "gpt-4o",
        "models": ["gpt-4o", "gpt-4o-mini", "o1", "o3-mini", "dall-e-3", "sora"],
        "doc_url": "https://platform.openai.com",
        "tips": "全球综合能力基准，含 DALL-E 3 高清生图与 Sora 视频旗舰"
    },
    "claude": {
        "id": "claude",
        "name": "Anthropic Claude",
        "icon": "🟣",
        "badge": "文笔之王",
        "base_url": "https://api.anthropic.com/v1",
        "default_model": "claude-3-5-sonnet-20241022",
        "models": ["claude-3-7-sonnet", "claude-3-5-sonnet-20241022", "claude-3-5-haiku"],
        "doc_url": "https://docs.anthropic.com",
        "tips": "细腻文学感、长篇叙事最强音色（建议配合中转格式）"
    },
    "gemini": {
        "id": "gemini",
        "name": "Google Gemini (多模态)",
        "icon": "🔷",
        "badge": "超长上下文",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "default_model": "gemini-2.0-flash",
        "models": ["gemini-2.0-flash", "gemini-1.5-pro", "gemini-1.5-flash", "imagen-3.0-generate-002"],
        "doc_url": "https://ai.google.dev",
        "tips": "极速文本与 Imagen 3 原生电影级文生图"
    },
    "qwen": {
        "id": "qwen",
        "name": "阿里通义千问 (Qwen & 万相)",
        "icon": "🔴",
        "badge": "国内顶流",
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "default_model": "qwen-max",
        "models": ["qwen-max", "qwen-plus", "qwen-turbo", "wanx-v1", "wanx-video"],
        "doc_url": "https://help.aliyun.com/document_detail/271257.html",
        "tips": "中文语境顶级，通义万相生图与视频模型全面集成"
    },
    "glm": {
        "id": "glm",
        "name": "智谱 GLM (智谱清言 & Cog)",
        "icon": "🟢",
        "badge": "中文权威",
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "default_model": "glm-4-plus",
        "models": ["glm-4-plus", "glm-4-flash", "glm-4-long", "cogview-3-plus", "cogvideox"],
        "doc_url": "https://open.bigmodel.cn",
        "tips": "配备 CogView 3+ 高清生图与 CogVideoX 影视级生成"
    },
    "kimi": {
        "id": "kimi",
        "name": "月之暗面 (Kimi / Moonshot)",
        "icon": "🌙",
        "badge": "超长长文本",
        "base_url": "https://api.moonshot.cn/v1",
        "default_model": "moonshot-v1-32k",
        "models": ["moonshot-v1-32k", "moonshot-v1-128k", "moonshot-v1-auto"],
        "doc_url": "https://platform.moonshot.cn",
        "tips": "万字材料吃透、爆款逆向拆解神器"
    },
    "ollama": {
        "id": "ollama",
        "name": "本地私有化 (Ollama / vLLM)",
        "icon": "⚡",
        "badge": "100% 本地隐私",
        "base_url": "http://localhost:11434/v1",
        "default_model": "deepseek-r1:8b",
        "models": ["deepseek-r1:8b", "qwen2.5:7b", "llama3.3:8b"],
        "doc_url": "https://ollama.ai",
        "tips": "零 Token 成本，纯离线保护核心数据资产"
    },
    "custom": {
        "id": "custom",
        "name": "自定义聚合网关 (硅基流动 / OneAPI)",
        "icon": "🌐",
        "badge": "中转网关",
        "base_url": "https://api.siliconflow.cn/v1",
        "default_model": "deepseek-ai/DeepSeek-V3",
        "models": [
            "deepseek-ai/DeepSeek-V3", "deepseek-ai/DeepSeek-R1", "Qwen/Qwen2.5-72B-Instruct",
            "black-forest-labs/FLUX.1-schnell", "deepseek-chat", "gpt-4o"
        ],
        "doc_url": "",
        "tips": "接入 SiliconFlow 硅基流动、OneAPI、NewAPI 或企业自建中转池"
    },
    "volcengine": {
        "id": "volcengine",
        "name": "火山引擎 (字节豆包 / Ark)",
        "icon": "🔥",
        "badge": "字节旗舰",
        "base_url": "https://ark.cn-beijing.volces.com/api/v3",
        "default_model": "doubao-pro-32k",
        "models": ["doubao-pro-32k", "doubao-pro-128k", "doubao-lite-32k", "doubao-1-5-pro-32k", "doubao-1-5-pro-256k"],
        "doc_url": "https://www.volcengine.com/product/ark",
        "tips": "字节跳动豆包大模型，中文创作强劲，长上下文 128k/256k，国内访问极速"
    },
    "hunyuan": {
        "id": "hunyuan",
        "name": "腾讯混元 (Hunyuan)",
        "icon": "🐧",
        "badge": "腾讯出品",
        "base_url": "https://api.hunyuan.tencent.com/v1",
        "default_model": "hunyuan-pro",
        "models": ["hunyuan-pro", "hunyuan-standard", "hunyuan-lite", "hunyuan-turbo", "hunyuan-vision"],
        "doc_url": "https://cloud.tencent.com/product/hunyuan",
        "tips": "腾讯混元大模型，深度融合腾讯生态，适合微信公众号、视频号场景创作"
    },
    "spark": {
        "id": "spark",
        "name": "讯飞星火 (Spark)",
        "icon": "✨",
        "badge": "国产权威",
        "base_url": "https://spark-api-open.xf-yun.com/v1",
        "default_model": "4.0Ultra",
        "models": ["4.0Ultra", "max-32k", "pro-128k", "lite", "generalv3.5"],
        "doc_url": "https://xinghuo.xfyun.cn/sparkapi",
        "tips": "科大讯飞星火认知大模型，语音+文本双优，适合音视频内容创作场景"
    },
    "baichuan": {
        "id": "baichuan",
        "name": "百川智能 (Baichuan AI)",
        "icon": "🌊",
        "badge": "中文专精",
        "base_url": "https://api.baichuan-ai.com/v1",
        "default_model": "Baichuan4-Turbo",
        "models": ["Baichuan4-Turbo", "Baichuan4-Air", "Baichuan3-Turbo", "Baichuan3-Turbo-128k"],
        "doc_url": "https://platform.baichuan-ai.com",
        "tips": "百川智能专注中文语言理解，医疗/法律/金融垂类内容极强，RAG 检索增强"
    }
}


def classify_model(model_id: str) -> str:
    """智能分类模型类别：
    'text': 文字/对话/逻辑推理模型
    'image': 图片/绘画生成模型
    'video': 视频/影视生成模型
    """
    m = (model_id or "").lower()

    # 视频生成特征词
    video_keywords = ["video", "sora", "kling", "runway", "gen-3", "gen3",
                      "cogvideox", "cogvideo", "hailuo", "pika", "luma", "viggle",
                      "wanx-video", "wanx-v2-video", "veo", "pixverse", "seedance"]
    if any(k in m for k in video_keywords) or ("gen-2" in m and "generate" not in m) or ("gen2" in m and "generate" not in m):
        return "video"

    # 图片生成特征词
    image_keywords = ["image", "dall-e", "dalle", "flux", "midjourney", "stable-diffusion",
                      "sdxl", "sd-", "sd1", "sd2", "sd3", "imagen", "cogview", "kolors",
                      "wanx", "doubao-image", "qwen-vl-image", "agnes-image"]
    if any(k in m for k in image_keywords):
        return "image"

    return "text"


def _is_platform_endpoint(base: str) -> bool:
    """判断 base_url 是否属于「平台自己的」通道（可以带平台主 Key）。

    🔴 为什么必须有这个判断：修复前 fetch_remote_models 是
    ``key = api_key or MEDIAFLOW_APIPOOL_KEY``——只要不传 api_key，
    平台主 Key 就会跟着**用户提供的任意 base_url** 发出去。
    攻击者注册一个账号，把 base_url 填成自己的服务器即可收走明文 Key。
    现在只有落到配置里的网关地址、或预设里标记为官方/计费的供应商，
    才允许回退到平台主 Key。
    """
    b = (base or "").strip().rstrip("/")
    if not b:
        return True  # 空 base 会走供应商预设，属于平台内部调用
    try:
        gw = str((load_config().get("gateway") or {}).get("base_url") or "").strip().rstrip("/")
    except Exception:
        gw = ""
    if gw and (b == gw or b.startswith(gw + "/")):
        return True
    for meta in MODEL_PROVIDERS.values():
        pb = str(meta.get("base_url") or "").strip().rstrip("/")
        if pb and b == pb and (meta.get("official") or meta.get("metered")):
            return True
    return False


def clean_api_key(raw) -> str:
    """把用户粘进来的 Key 洗成可以直接放进 Authorization 头的形态。

    真实用户会从文档/聊天窗口复制，常见污染：前后空格、换行、零宽字符、
    全角空格、外层引号、以及自带 ``Bearer `` 前缀（再拼一次就成了
    ``Bearer Bearer sk-...``，上游一律回 401）。
    """
    k = str(raw or "")
    for ch in ("\u200b", "\u200c", "\u200d", "\ufeff"):
        k = k.replace(ch, "")
    k = k.replace("\u3000", " ").strip()
    if len(k) >= 2 and k[0] == k[-1] and k[0] in ("'", '"'):
        k = k[1:-1].strip()
    if k[:7].lower() == "bearer ":
        k = k[7:].strip()
    return k


def _norm_base(base: str) -> str:
    """base_url 归一化，用于判断「是不是同一个端点」。"""
    return (base or "").strip().rstrip("/").lower()


def _saved_base_for(provider_id: str) -> str:
    """取该供应商**已保存**的 base_url（优先供应商池，其次内置预设）。"""
    pid = (provider_id or "").strip()
    if not pid:
        return ""
    try:
        gw = load_config().get("gateway") or {}
    except Exception:
        gw = {}
    saved = (gw.get("providers") or {}).get(pid) or {}
    b = saved.get("base_url")
    if not b and pid in MODEL_PROVIDERS:
        b = MODEL_PROVIDERS[pid].get("base_url")
    return str(b or "")


def resolve_provider_key(base_url: str, api_key: str, provider_id: str = "") -> tuple[str, str]:
    """决定「这次请求用哪个 Key」。返回 ``(key, source)``。

    source 取值：``input`` 手填 / ``saved`` 已保存 / ``platform`` 平台主 Key / ``none`` 没带。

    🔴 为什么需要它：设置页编辑已有供应商时，Key 输入框是**故意清空**的
    （placeholder：留空则保持现有密钥不变）。以前 ``ping_provider`` 直接拿
    输入框的值当 Key，于是「编辑官方通道 → 点测速」永远不发 Authorization，
    必然 401；用户看到「密钥已存储在 .env」只会更困惑。这不是配置错误，
    是测速与保存两条链路对「空 Key」的解释不一致。

    🔴 安全边界（不能退化成把 Key 送给任意地址）：
      · 手填的 Key 永远优先，且只发往用户当前填写的 base_url；
      · 已保存的 Key 只在「base_url 与已保存的 base_url 完全一致」时才回退，
        防止把 base_url 指向自己的服务器骗走已存 Key；
      · 平台主 Key 只在「平台自己的端点」生效（复用 _is_platform_endpoint）。
    """
    k = clean_api_key(api_key)
    if k:
        return k, "input"

    pid = (provider_id or "").strip()
    target = _norm_base(base_url)

    if pid:
        # base 留空 = 按已保存/预设地址探测，属于平台内部调用
        if not target or target == _norm_base(_saved_base_for(pid)):
            k = _reg.key_for(pid, allow_global=False)
            if k:
                return k, "saved"
            try:
                active_pid = (load_config().get("gateway") or {}).get("provider_id")
            except Exception:
                active_pid = None
            if pid == active_pid:
                k = _reg.key_for(pid, allow_global=True)
                if k:
                    return k, "platform"

    if _is_platform_endpoint(base_url):
        k = _reg.global_key()
        if k:
            return k, "platform"
    return "", "none"


def fetch_remote_models(base_url: str, api_key: str = "", provider_id: str = "") -> dict:
    """调用远端供应商 /v1/models 或兼容端点获取模型清单并结构化分类，若失败自动降级到预设模型。"""
    base = (base_url or "").strip().rstrip("/")
    if base and not base.lower().startswith(("http://", "https://")):
        return {"ok": False, "models": [], "error": "base_url 必须以 http:// 或 https:// 开头"}
    if not base and provider_id in MODEL_PROVIDERS:
        base = MODEL_PROVIDERS[provider_id].get("base_url", "").rstrip("/")

    key, key_source = resolve_provider_key(base, api_key, provider_id)

    candidates = []
    if base.endswith("/v1") or base.endswith("/v4"):
        candidates.append(f"{base}/models")
    else:
        candidates.append(f"{base}/v1/models")
        candidates.append(f"{base}/models")
    if "localhost:11434" in base or "127.0.0.1:11434" in base:
        candidates.insert(0, f"{base}/api/tags")

    headers = {}
    if key:
        headers["Authorization"] = f"Bearer {key}"

    remote_models = []
    error_msg = ""
    is_local = "127.0.0.1" in base or "localhost" in base

    for url in candidates:
        try:
            client = _get_http_client(8.0, trust_env=not is_local)
            r = client.get(url, headers=headers)
            if r.status_code == 200:
                data = r.json()
                # OpenAI 标准: {"data": [{"id": "..."}]}
                if isinstance(data, dict) and "data" in data and isinstance(data["data"], list):
                    for item in data["data"]:
                        if isinstance(item, dict) and "id" in item:
                            remote_models.append(str(item["id"]))
                        elif isinstance(item, str):
                            remote_models.append(item)
                # Ollama: {"models": [{"name": "..."}]}
                elif isinstance(data, dict) and "models" in data and isinstance(data["models"], list):
                    for item in data["models"]:
                        if isinstance(item, dict) and "name" in item:
                            remote_models.append(str(item["name"]))
                        elif isinstance(item, str):
                            remote_models.append(item)
                elif isinstance(data, list):
                    for item in data:
                        if isinstance(item, dict) and "id" in item:
                            remote_models.append(str(item["id"]))
                        elif isinstance(item, str):
                            remote_models.append(item)
                if remote_models:
                    break
            else:
                error_msg = f"HTTP {r.status_code}"
        except Exception as e:
            error_msg = str(e)

    # 去重并保序
    seen = set()
    cleaned = []
    for m in remote_models:
        if m and m not in seen:
            seen.add(m)
            cleaned.append(m)

    # 若未拉取到（如网络阻断或不支持 /models），采用预设回退
    is_preset_fallback = False
    if not cleaned:
        is_preset_fallback = True
        p_info = MODEL_PROVIDERS.get(provider_id, {})
        preset_list = p_info.get("models", [])
        if not preset_list and provider_id == "custom":
            preset_list = MODEL_PROVIDERS["custom"]["models"]
        cleaned = preset_list or ["deepseek-chat", "gpt-4o", "flux-schnell"]

    # 结构化分类并赋予初始勾选状态
    classified_models = []
    for mid in cleaned:
        cat = classify_model(mid)
        classified_models.append({
            "id": mid,
            "name": mid,
            "category": cat,
            "is_enabled": True
        })

    return {
        "ok": True,
        "is_fallback": is_preset_fallback,
        "count": len(classified_models),
        "key_source": key_source,
        "models": classified_models,
        "msg": "成功从远端获取模型列表" if not is_preset_fallback else f"远端端点未响应模型列表 ({error_msg or '未开放 /v1/models'})，已载入高质量预设模型库"
    }


def _cfg_stat_sig(path: Path) -> tuple:
    try:
        st = path.stat()
        return (str(path), st.st_ino, st.st_mtime_ns, st.st_size)
    except OSError:
        return (str(path), None)


def load_config() -> dict:
    """读配置，返回**已派生**的视图（v15.8.3 起）。

    唯一真源是 ``gateway.providers``（见 :mod:`core.provider_registry`）。
    ``gateway.base_url`` / ``model`` / ``configured_models`` / ``agent_routing``
    不再是独立存储的事实，而是**每次读取时由活动供应商现算**。

    为什么这样改：旧实现把同一份「当前地址与模型」在 ``gateway`` 顶层和
    ``gateway.providers[pid]`` 各存一份，保存走池、解析走顶层；一旦不同步，
    用户改了地址，请求仍然打向老地址。现在老代码照旧读 ``gateway.base_url``，
    但读到的永远等于活动供应商的真实值，无需逐处改造调用点。
    """
    use_cache = _reg.raw_config is _ORIG_RAW_CONFIG
    sig = None
    if use_cache:
        sig = (
            _cfg_stat_sig(_reg.config_path()),
            _cfg_stat_sig(_reg.BASE / "data" / "config.local.yaml"),
        )
        if _CFG_CACHE.get("sig") == sig and "view" in _CFG_CACHE:
            # v15.9.8：去掉 deepcopy，直接返回缓存视图。
            # why：经逐一核查，全仓 38 个 load_config() 调用点全部只读
            # （.get() 链取值 / 遍历构建新 dict，无一写回）；deepcopy 整棵
            # 配置树挂在高频请求路径上属于纯开销。
            # ⚠️ **只读约定**：调用方不得修改返回视图的任何嵌套对象——缓存
            # 是共享实例，改了会把脏状态带进后续所有请求。需要写配置必须走
            # provider_registry.raw_config() + write_config()（写盘前有 .bak 保护）。
            return _CFG_CACHE["view"]
    cfg = _reg.raw_config()
    cfg, _dirty = _reg.normalize(cfg, presets=MODEL_PROVIDERS)
    view = _reg.derive_view(cfg, presets=MODEL_PROVIDERS)
    if use_cache:
        _CFG_CACHE["sig"] = sig
        _CFG_CACHE["view"] = view
        return view
    return view


def load_env() -> dict:
    """读取配置：进程环境变量 > 用户目录 secrets.env > 安装目录 .env。

    V15.8：密钥不再明文存放于随包分发的 ``.env``，统一落到用户目录并限权
    0600（见 ``core/user_paths.py``）。旧版配置仍可被读到，升级不丢配置。
    V15.8.3：合并规则收进 ``provider_registry.env()``，全站只有一份实现，
    避免「保存写一个文件、解析读另一个文件」再次分家。
    """
    return _reg.env()


def ping_provider(base_url: str, api_key: str, model: str, provider_id: str = "") -> dict:
    """向指定供应商端点发送极简测试握手，测算真实网络延迟并验证 Key 权限。

    ``api_key`` 可以留空——留空时按 :func:`resolve_provider_key` 回退到该供应商
    已保存的 Key（这正是设置页「编辑已有供应商」的正常路径）。
    """
    base = (base_url or "").strip().rstrip("/")
    key, key_source = resolve_provider_key(base, api_key, provider_id)
    if not base and key_source in ("saved", "platform"):
        base = _saved_base_for(provider_id).strip().rstrip("/")
    if not base:
        return {"ok": False, "error": "Base URL 不能为空", "latency_ms": 0,
                "key_source": key_source}
    if not base.endswith("/v1") and not base.endswith("/v4"):
        # 宽容拼接
        test_url = f"{base}/v1/chat/completions" if "bigmodel" not in base else f"{base}/chat/completions"
    else:
        test_url = f"{base}/chat/completions"

    headers = {}
    if key:
        headers["Authorization"] = f"Bearer {key}"
    headers["Content-Type"] = "application/json"

    body = {
        "model": (model or "gpt-3.5-turbo").strip(),
        "messages": [{"role": "user", "content": "hi"}],
        "max_tokens": 5,
        "temperature": 0.1,
    }

    t0 = time.time()
    try:
        is_local = "127.0.0.1" in test_url or "localhost" in test_url
        client = _get_http_client(10.0, trust_env=not is_local)
        r = client.post(test_url, json=body, headers=headers)
        latency = int((time.time() - t0) * 1000)
        if r.status_code == 200:
            res_json = r.json()
            reply = res_json.get("choices", [{}])[0].get("message", {}).get("content", "")
            return {
                "ok": True,
                "latency_ms": latency,
                "status_code": 200,
                "model": model,
                "key_source": key_source,
                "reply": (reply[:30] + "...") if len(reply) > 30 else reply,
                "msg": f"握手成功！响应延迟 {latency}ms"
            }
        else:
            err_text = r.text[:200]
            hint = ""
            if r.status_code in (401, 403):
                if key_source == "none":
                    hint = "请求没有携带 API Key：输入框为空，且该系统里没有可回退的已保存密钥"
                else:
                    src = {"input": "你刚填写的 Key", "saved": "已保存的 Key",
                           "platform": "平台主 Key"}.get(key_source, "当前 Key")
                    hint = f"上游拒绝了{src}，请确认它属于该供应商、未过期且额度正常"
            return {
                "ok": False,
                "latency_ms": latency,
                "status_code": r.status_code,
                "key_source": key_source,
                "hint": hint,
                "error": f"HTTP {r.status_code}: {err_text}",
                "msg": f"连接返回异常 ({r.status_code})"
            }
    except Exception as e:
        latency = int((time.time() - t0) * 1000)
        return {
            "ok": False,
            "latency_ms": latency,
            "key_source": key_source,
            "error": str(e),
            "msg": f"连接超时或网络不可达: {e}"
        }


def get_all_configured_providers() -> dict:
    """返回所有已配置/已保存的供应商字典，并融合内置预设信息与所有自定义供应商。"""
    cfg = load_config()
    gw = cfg.get("gateway", {})
    saved_providers = gw.get("providers", {})
    active_pid = gw.get("provider_id") or ""

    result = {}

    deleted_pids = set(gw.get("deleted_providers") or [])

    # 1. 载入官方预设供应商（过滤已被用户删除的预设）
    for pid, pinfo in MODEL_PROVIDERS.items():
        if pid in deleted_pids:
            continue
        saved = saved_providers.get(pid, {})
        # 官方/计费通道可能只有平台主 Key：非活动时也要如实显示「密钥就绪」，
        # 否则设置页会把它标成缺 Key，跨通道选择时用户不敢选。
        has_key = bool(_reg.key_for(
            pid, allow_global=(pid == active_pid or bool(pinfo.get("official") or pinfo.get("metered")))))

        saved_models = saved.get("configured_models")
        if not saved_models:
            saved_models = [
                {"id": m, "name": m, "category": classify_model(m), "is_enabled": True}
                for m in pinfo.get("models", [])
            ]

        result[pid] = {
            "id": pid,
            "name": saved.get("name") or pinfo["name"],
            "badge": pinfo.get("badge", ""),
            "tips": pinfo.get("tips", ""),
            "icon": pinfo.get("icon", "⚡"),
            "base_url": saved.get("base_url") or pinfo["base_url"],
            "default_model": saved.get("model") or pinfo["default_model"],
            "models": saved_models,
            "has_key": has_key,
            "is_active": pid == active_pid,
            "is_custom": False,
            "is_builtin": True,
        }

    # 2. 载入所有自定义供应商 (支持添加任意多个自定义中转、本地机群或独立供应商)
    for pid, p_saved in saved_providers.items():
        if pid in deleted_pids:
            continue
        if pid not in result and isinstance(p_saved, dict):
            spec_k = f"MEDIAFLOW_KEY_{pid.upper()}"
            has_key = bool(_reg.key_for(pid, allow_global=(pid == active_pid)))
            saved_models = p_saved.get("configured_models")
            if not saved_models:
                p_models = p_saved.get("models", [p_saved.get("model", "gpt-3.5-turbo")])
                saved_models = [
                    {"id": m if isinstance(m, str) else m.get("id"),
                     "name": m if isinstance(m, str) else m.get("name", m.get("id")),
                     "category": classify_model(m if isinstance(m, str) else m.get("id")),
                     "is_enabled": True}
                    for m in p_models
                ]

            result[pid] = {
                "id": pid,
                "name": p_saved.get("name") or f"自定义网关 ({pid})",
                "badge": "自定义",
                "tips": p_saved.get("tips", "第三方中转或自建 OpenAI 兼容端点"),
                "icon": p_saved.get("icon", "🌐"),
                "base_url": p_saved.get("base_url", ""),
                "default_model": p_saved.get("model", ""),
                "models": saved_models,
                "has_key": has_key,
                "is_active": pid == active_pid,
                "is_custom": True,
                "is_builtin": False,
            }

    return result


def get_configured_models() -> list[dict]:
    """返回当前活动供应商已配置/已启用的模型清单（若尚未配置则回退到预设精品模型池）。"""
    cfg = load_config()
    gw = cfg.get("gateway", {})
    provider_id = gw.get("provider_id") or ""
    if not provider_id:
        return []

    # 优先读取 gateway.configured_models
    models = gw.get("configured_models")
    if models and isinstance(models, list) and len(models) > 0:
        return models

    # 其次读取 providers[provider_id].configured_models
    p_saved = gw.get("providers", {}).get(provider_id, {})
    if p_saved.get("configured_models"):
        return p_saved["configured_models"]

    p_info = MODEL_PROVIDERS.get(provider_id) or {}
    res = []
    for m in p_info.get("models", []):
        res.append({
            "id": m,
            "name": m,
            "category": classify_model(m),
            "is_enabled": True
        })
    return res


def save_provider_config(provider_id: str, base_url: str, api_key: str, model: str,
                         agent_routing: dict | None = None, params: dict | None = None,
                         configured_models: list[dict] | None = None,
                         provider_name: str | None = None,
                         is_set_active: bool = False) -> bool:
    """保存供应商配置到**唯一真源**（供应商池 + 用户目录密钥）。

    ⭐ R12 矛盾修复：``is_set_active`` 默认 **False**（保存≠激活）。
       旧默认 True 导致「为交叉路由配置第二家供应商」时**静默覆盖全局活动
       供应商**。激活必须显式：前端「🌟 保存并设为主网关」按钮或
       ``/api/models/provider/set_active``。
    ⭐ v15.8.3 单一真源修复（客户缺陷）：
       - 只写 ``gateway.providers[pid]``，不再写 ``gateway.base_url/model``
         这份「出厂快照」——解析器读的是派生视图，改了立刻生效；
       - 密钥只写用户目录 ``secrets.env``。旧实现写安装目录 ``.env``，而
         ``load_env()`` 里 secrets.env 优先级更高，等于**写到永远读不到的地方**，
         用户填了新 Key 仍然用着旧的占位值。
    """
    pid = (provider_id or "custom").strip()
    cfg = _reg.raw_config()
    had_active = bool(str((cfg.get("gateway") or {}).get("provider_id") or "").strip())
    # 首次配置尚无活动供应商时保存即接管；其余情况只有显式要求才切换
    activate = bool(is_set_active) or not had_active

    if provider_name and provider_name.strip():
        name = provider_name.strip()
    elif pid in MODEL_PROVIDERS:
        name = MODEL_PROVIDERS[pid]["name"]
    else:
        name = f"自定义网关 ({pid})"

    ok = _reg.save_provider(
        pid,
        base_url=base_url,
        model=model,
        configured_models=configured_models,
        agent_routing=agent_routing,
        name=name,
        activate=activate,
    )
    if api_key and api_key.strip():
        _reg.set_key(pid, api_key.strip(), also_global=activate)
    return ok


def provider_key_saved(provider_id: str) -> bool:
    """Key 是否真的写进了用户配置文件（供「保存成功」做诚实回报）。"""
    return _reg.key_persisted((provider_id or "").strip())


def delete_provider(provider_id: str) -> bool:
    """删除供应商配置与其密钥（唯一真源统一处理）。"""
    pid = (provider_id or "").strip()
    if not pid:
        return False
    ok = _reg.delete_provider(pid)
    _reg.clear_key(pid)
    return ok


def set_active_provider(provider_id: str) -> bool:
    """切换当前活动供应商。

    v15.8.3：只改 ``gateway.provider_id``。地址/模型/路由全部由派生视图现算，
    不再往顶层复制一份快照——那份快照正是「切换后仍用老地址」的根源。
    """
    pid = (provider_id or "").strip()
    if not pid:
        return False
    ok = _reg.set_active(pid)
    # 该通道已有 Key 时同步到全局键位，保证历史读 MEDIAFLOW_APIPOOL_KEY 的代码也一致
    key = _reg.key_for(pid, allow_global=False)
    if key:
        _reg.set_key(pid, key, also_global=True)
    return ok


def resolve_llm_endpoint(model: str | None = None, stage: str | None = None, user_id: str | None = None) -> tuple[str, str, str, str]:
    # 注：``stage`` 仅为调用方兼容保留（阶段路由由 agents.model_for 在调用方完成），
    # 本函数不按阶段分支——避免出现第二套路由逻辑。
    """统一模型端点与凭据解析器 (Universal Endpoint Resolver)。

    返回四元组：(base_url, api_key, resolved_model, provider_id)

    解析机制：
    0. V6 多用户支持：若传入 user_id 且该用户在 API Vault 中配置了自定义生效的 Provider/Key，优先使用该用户的独立配置；
    1. 纯空/跟随全局：直接走当前活动供应商 (active_provider) 的主模型；
    2. 显式指定供应商前缀（如 'openai/gpt-4o' 或 'deepseek:deepseek-chat'）：精准路由至对应供应商；
    3. 纯模型名称匹配：
       - 优先在当前活动供应商的已配置模型池中匹配；
       - 若未匹配，检索其他已配置并具有 API Key 的供应商池（实现跨运营商多 Agent 协作）；
       - 若全网无匹配：自动平滑安全回退至当前活动供应商的主模型。
    """
    # V9.4.0：若未显式传入 user_id，自动从当前请求上下文提取
    if not user_id:
        try:
            from web import admin as _web_admin
            _u = _web_admin._CURRENT_USER.get()
            if isinstance(_u, dict) and _u.get("id"):
                user_id = str(_u["id"])
        except Exception:
            pass
    # V6 用户专属 API Key 优先（R12 融合：能力匹配制，修复跨供应商劫持）
    #   旧行为：用户配了 BYOK 就劫持**一切**请求——运营为 Agent 显式路由的
    #   模型（如 apipool 的 agnes-image）会被发往用户 Key 的供应商，必然 404。
    #   新规则（能力匹配制）：
    #   a) 未显式指定模型 → 用用户 Key + 用户默认模型（BYOK 本意，免扣费）；
    #   b) 显式模型 ∈ 用户供应商能力池（预设 models / 配置池 / custom 聚合透传）→ 用户 Key；
    #   c) 显式模型超出用户能力（如 agnes-* 指名要运营网关）→ 跳过 BYOK，
    #      走平台层解析——运营路由意志优先，用户不因配了 Key 而失去能力。
    if user_id:
        try:
            from core import auth
            user_key_info = auth.get_active_user_llm_config(user_id)
            if user_key_info and user_key_info.get("plain_api_key"):
                u_pid = user_key_info.get("provider", "custom")
                pinfo = MODEL_PROVIDERS.get(u_pid, {})
                u_base = (user_key_info.get("base_url") or pinfo.get("base_url") or "https://api.deepseek.com").rstrip("/")
                req_model = (model or "").strip()
                if not req_model:
                    u_model = user_key_info.get("model_id") or pinfo.get("default_model") or "deepseek-chat"
                    return u_base, user_key_info["plain_api_key"], u_model, u_pid
                # 能力池判定
                u_pool = set(pinfo.get("models") or [])
                u_pool.update(user_key_info.get("configured_models") or [])
                u_pool.add(user_key_info.get("model_id") or "")
                if u_pid == "custom" or req_model in u_pool:
                    return u_base, user_key_info["plain_api_key"], req_model, u_pid
                logger.info(
                    f"[LLM] 用户 BYOK [{u_pid}] 不支持模型 {req_model}，回落平台通道（运营路由优先）")
        except Exception as e:
            logger.warning(f"[LLM] 解析用户专属 API 异常，回退至系统托管: {e}")

    cfg = load_config()
    gw = cfg.get("gateway", {})

    active_pid = gw.get("provider_id") or ""
    active_pinfo = MODEL_PROVIDERS.get(active_pid) or {}

    active_base = (gw.get("base_url") or active_pinfo.get("base_url") or "").rstrip("/")
    active_model = gw.get("model") or active_pinfo.get("default_model") or ""
    # 取键统一走 registry：占位值（test_key 等）一律视为「没有 Key」，
    # 这样才能触发备用通道，而不是带着示例值去必然 401。
    active_key = _reg.key_for(active_pid, allow_global=True)

    req_model = (model or "").strip()

    # 1. 未指定模型：直接走当前活动供应商默认模型
    if not req_model:
        return active_base, active_key, active_model, active_pid

    # 2. 带供应商前缀（例如 "openai/gpt-4o" 或 "qwen:qwen-max"）
    if "/" in req_model or ":" in req_model:
        p_prefix, actual_m = req_model.replace(":", "/").split("/", 1)
        # 通道 ID 理论上小写；但用户自建通道可能带大写（custom_ABC），
        # 不做大小写归一会出现「下拉里能选、保存后解析不到」的死角。
        raw_prefix = p_prefix.strip()
        actual_m = actual_m.strip()
        for p_prefix in (raw_prefix, raw_prefix.lower()):
            if p_prefix in MODEL_PROVIDERS or p_prefix in gw.get("providers", {}):
                saved_p = gw.get("providers", {}).get(p_prefix, {})
                preset_p = MODEL_PROVIDERS.get(p_prefix, {})
                target_base = (saved_p.get("base_url") or preset_p.get("base_url", "")).rstrip("/")
                target_key = _reg.key_for(p_prefix, allow_global=(p_prefix == active_pid))
                if target_base:
                    return target_base, target_key, actual_m, p_prefix

    # 3. 检查当前活动供应商的模型池
    active_models_cfg = gw.get("configured_models") or []
    active_model_ids = [m.get("id") if isinstance(m, dict) else str(m) for m in active_models_cfg]
    if not active_model_ids and active_pid in MODEL_PROVIDERS:
        active_model_ids = MODEL_PROVIDERS[active_pid].get("models", [])

    if req_model in active_model_ids:
        return active_base, active_key, req_model, active_pid

    # 4. 跨供应商智能查找：检索其他已配置并具有密钥的供应商
    #    已被用户删除的通道不参与路由——否则「删掉了还在被调用」。
    deleted_pids = {str(x) for x in (gw.get("deleted_providers") or [])}
    saved_providers = gw.get("providers", {})
    for pid, pdata in saved_providers.items():
        if pid == active_pid or pid in deleted_pids:
            continue
        p_models = [m.get("id") if isinstance(m, dict) else str(m) for m in pdata.get("configured_models", [])]
        if not p_models and pid in MODEL_PROVIDERS:
            p_models = MODEL_PROVIDERS[pid].get("models", [])
        if req_model in p_models:
            p_base = (pdata.get("base_url") or MODEL_PROVIDERS.get(pid, {}).get("base_url", "")).rstrip("/")
            p_key = _reg.key_for(pid, allow_global=False)
            if p_base and (p_key or "11434" in p_base):
                logger.info(f"[LLM] 模型 '{req_model}' 命中已配置跨运营商通道 [{pid}] ({p_base})")
                return p_base, p_key, req_model, pid

    # 5. 跨供应商查找未存入 providers 但在内置预设中的供应商（且环境变量配置了该密钥）
    for pid, pinfo in MODEL_PROVIDERS.items():
        if pid == active_pid or pid in deleted_pids:
            continue
        if req_model in pinfo.get("models", []):
            p_key = _reg.key_for(pid, allow_global=False)
            if p_key:
                p_base = pinfo.get("base_url", "").rstrip("/")
                logger.info(f"[LLM] 模型 '{req_model}' 命中预设跨运营商通道 [{pid}] ({p_base})")
                return p_base, p_key, req_model, pid

    # 6. 防御性回退：模型无效或属于旧机器（如 agnes-3.0-flash），平滑回退到当前主模型
    logger.warning(
        f"[LLM] 目标模型 '{req_model}' 在当前供应商 [{active_pid}] 中未注册，自动平滑安全回退至当前主模型 '{active_model}'"
    )
    return active_base, active_key, active_model, active_pid


# ---------------------------------------------------------------------------
# 能力默认：文字 / 生图 / 生视频 三条线各自可以落在**不同**的通道上
# ---------------------------------------------------------------------------

def _normalize_model_entries(models) -> list[dict]:
    """把各种形态的模型清单统一成 ``[{id, name, category, is_enabled}]``。"""
    out: list[dict] = []
    for m in models or []:
        if isinstance(m, dict):
            mid = str(m.get("id") or m.get("name") or "").strip()
            if not mid:
                continue
            cat = str(m.get("category") or "").strip() or classify_model(mid)
            out.append({
                "id": mid,
                "name": str(m.get("name") or mid),
                "category": cat,
                "is_enabled": m.get("is_enabled", True) is not False,
            })
        else:
            mid = str(m or "").strip()
            if mid:
                out.append({"id": mid, "name": mid,
                            "category": classify_model(mid), "is_enabled": True})
    return out


def provider_models(pid: str, cfg: dict | None = None) -> list[dict]:
    """一家通道的模型清单：用户保存的优先，内置预设兜底。

    跨供应商选择的前提是「能看见别家的模型」——旧实现只有活动通道的
    ``gateway.configured_models``，所以 B 家明明有生图模型，设置页里
    也只列出 A 家的文本模型，用户自然选不到。
    """
    cfg = cfg if cfg is not None else load_config()
    gw = cfg.get("gateway", {}) or {}
    saved = (gw.get("providers") or {}).get(pid) or {}
    models = saved.get("configured_models") if isinstance(saved, dict) else None
    if not models and isinstance(saved, dict) and str(saved.get("model") or "").strip():
        # 用户只填了「默认模型」还没拉模型清单：它本身就是一条可用能力，
        # 不能因为 configured_models 为空就当作「这家什么都没有」。
        models = [str(saved["model"]).strip()]
    if not models:
        preset = MODEL_PROVIDERS.get(pid) or {}
        models = [{"id": m, "name": m, "category": classify_model(m), "is_enabled": True}
                  for m in (preset.get("models") or [])]
    return _normalize_model_entries(models)


def first_model_of(pid: str, category: str, cfg: dict | None = None) -> str:
    """某家通道里第一个**已启用**的该类别模型；没有返回空串。"""
    for m in provider_models(pid, cfg):
        if m["is_enabled"] and m["category"] == category:
            return m["id"]
    return ""


def _provider_ready(pid: str, cfg: dict, active_pid: str) -> bool:
    """跨通道自动挑选时，别家的模型必须有可用凭据（本机服务除外）。"""
    if not pid or pid == active_pid:
        return True
    saved = ((cfg.get("gateway", {}) or {}).get("providers") or {}).get(pid) or {}
    preset = MODEL_PROVIDERS.get(pid) or {}
    base = str((saved.get("base_url") if isinstance(saved, dict) else "") or preset.get("base_url") or "")
    if any(x in base for x in ("127.0.0.1", "localhost", "11434")):
        return True
    preset_meta = MODEL_PROVIDERS.get(pid) or {}
    # 官方/计费通道的凭据可能放在平台主 Key 上（非活动通道也能用）
    allow_global = bool(preset_meta.get("official") or preset_meta.get("metered"))
    return bool(_reg.key_for(pid, allow_global=allow_global))


def resolve_capability_default(category: str) -> dict:
    """解析某条能力线当前的默认：``{category, provider_id, model, model_tag, source}``。

    优先级：
    1. ``gateway.capability_defaults.<cat>`` 的**显式**绑定（用户在卡片上
       「设为生图默认 / 生视频默认」选的，或设置页里选的模型）；
    2. **自动跨通道**：活动通道优先，其次其它已保存且带 Key 的通道，
       取第一个该类别的已启用模型；
    3. 都没有 → 空字典，由调用方给出「未配置」提示或走免 Key 保底。

    ⭐ 这就是「A 家只有文字、B 家才有生图」的解法：解析不再只看活动通道。
    """
    cat = (category or "").strip().lower()
    if cat not in ("text", "image", "video"):
        return {}
    try:
        cfg = load_config()
    except Exception:
        return {}
    gw = cfg.get("gateway", {}) or {}
    active = str(gw.get("provider_id") or "").strip()
    deleted = {str(x) for x in (gw.get("deleted_providers") or [])}
    pool = gw.get("providers") or {}

    spec = ((gw.get("capability_defaults") or {}).get(cat) or {})
    if isinstance(spec, dict):
        pid = str(spec.get("provider_id") or "").strip()
        model = str(spec.get("model") or "").strip()
        if pid and pid not in deleted:
            if not model:
                model = first_model_of(pid, cat, cfg)
            if model:
                tag = model if (pid == active or "/" in model or ":" in model) else f"{pid}/{model}"
                return {"category": cat, "provider_id": pid, "model": model,
                        "model_tag": tag, "source": "explicit"}

    order: list[str] = []
    if active and active not in deleted:
        order.append(active)
    for pid in pool.keys():
        if pid not in order and pid not in deleted:
            order.append(pid)
    for pid in MODEL_PROVIDERS.keys():
        if pid not in order and pid not in deleted:
            order.append(pid)

    for pid in order:
        if not _provider_ready(pid, cfg, active):
            continue
        # ⭐ v15.9.15 实测修复：活动通道优先用用户选定的「主模型」。
        # why：主模型保存在 providers.<pid>.model（设置页「默认主模型」下拉），
        # 但原实现直接取 first_model_of（模型池字典序第一个）。真实走查实锤：
        # agnes 通道主模型选 agnes-3.0-flash 并「保存并设为主通道」，文字能力线
        # 却解析成池里排第一的 agnes-2.5-pro-alpha——主视图显示的模型与实际
        # 生成用的模型分叉。修复口径：活动通道的主模型属于当前类别（或类别
        # 就是 text，主模型天然是文字模型）时必须优先；其余类别仍走池内挑选。
        saved_entry0 = pool.get(pid) if isinstance(pool.get(pid), dict) else {}
        saved_main = str(saved_entry0.get("model") or "").strip()
        model = ""
        if pid == active and saved_main and (
            cat == "text"
            or any(isinstance(m, dict) and str(m.get("id")) == saved_main
                   and m.get("category") == cat
                   for m in (saved_entry0.get("configured_models") or []))
        ):
            model = saved_main
        if not model:
            model = first_model_of(pid, cat, cfg)
        if model:
            tag = model if pid == active else f"{pid}/{model}"
            # V15.9.7：标记这份默认是否来自**内置预设目录**（用户从未在该通道
            # 保存/启用过模型清单）。预设目录模型参与自动挑选意味着「只为文字
            # 存过 openai Key 的用户，生图会自动落到 openai/dall-e-3 走私钥计费」
            # ——这是 V15.9.6 的设计选择，但必须可见：前端「自动」标签与
            # /api/status 回显都会带上 preset_only，明示「这是预设目录给的」。
            saved_entry = saved_entry0
            saved_models = (saved_entry.get("configured_models") if isinstance(saved_entry, dict) else None) or []
            saved_ids = {str(m.get("id") if isinstance(m, dict) else m) for m in saved_models}
            if str(saved_entry.get("model") or "").strip():
                saved_ids.add(str(saved_entry["model"]).strip())
            return {"category": cat, "provider_id": pid, "model": model,
                    "model_tag": tag, "source": "auto",
                    "preset_only": not (saved_ids and model in saved_ids)}
    return {}


def resolve_default_model(category: str) -> str:
    """解析「系统默认」的指定类别模型，返回可直接交给解析器的模型标识。

    与旧版的区别：不再只看**当前活动通道**的模型池。活动通道只有文字模型时，
    生图/生视频会继续在其它已保存且带 Key 的通道里找；找到别家的模型时返回
    ``供应商/模型`` 前缀形式，``resolve_llm_endpoint`` 会据此切到正确的地址与密钥。

    没有任何该类别的模型时返回空串，由调用方决定兜底（生图走免 Key 引擎，
    视频给出明确的「未配置」提示）。
    """
    spec = resolve_capability_default(category)
    return spec.get("model_tag", "") if spec else ""


def set_provider_default(pid: str, scope: str = "text", model: str = "") -> dict:
    """把一家通道设为某条能力线（或全部能力线）的默认。

    返回 ``{ok, applied:[{category,model}], missing:[category], msg}``，
    让界面能如实说「已设为生图默认」或「这家没有生视频模型，已跳过」——
    而不是笼统回一句「设置成功」再让用户去猜。
    """
    pid = (pid or "").strip()
    scope = (scope or "text").strip().lower()
    model = (model or "").strip()
    if not pid:
        return {"ok": False, "applied": [], "missing": [], "msg": "provider_id 不能为空"}
    cfg = load_config()
    gw = cfg.get("gateway", {}) or {}
    deleted = {str(x) for x in (gw.get("deleted_providers") or [])}
    if pid in deleted:
        return {"ok": False, "applied": [], "missing": [], "msg": f"[{pid}] 已被删除，请先重新添加"}
    if pid not in (gw.get("providers") or {}) and pid not in MODEL_PROVIDERS:
        return {"ok": False, "applied": [], "missing": [], "msg": f"未找到通道 [{pid}]"}

    scopes = ["text", "image", "video"] if scope == "all" else [scope]
    if any(s not in ("text", "image", "video") for s in scopes):
        return {"ok": False, "applied": [], "missing": [], "msg": f"不支持的能力线：{scope}"}

    applied: list[dict] = []
    missing: list[str] = []
    for cat in scopes:
        m = model if (scope != "all" and scope == cat) else ""
        if not m:
            m = first_model_of(pid, cat, cfg)
        if cat == "text":
            # 文字线永远可以设为主通道：即使模型池还没拉回来，用户也可能刚填了主模型
            if not m:
                saved = (gw.get("providers") or {}).get(pid) or {}
                m = str(saved.get("model") or (MODEL_PROVIDERS.get(pid) or {}).get("default_model") or "")
            ok = _reg.set_capability_default("text", pid, m)
            if ok:
                applied.append({"category": "text", "model": m})
            continue
        if not m:
            missing.append(cat)
            continue
        if _reg.set_capability_default(cat, pid, m):
            applied.append({"category": cat, "model": m})
        else:
            missing.append(cat)

    labels = {"text": "文字", "image": "生图", "video": "生视频"}
    parts = [f"{labels[a['category']]}默认" + (f"（{a['model']}）" if a["model"] else "") for a in applied]
    msg = ("已设为 " + "、".join(parts)) if parts else "没有可设置的默认项"
    if missing:
        msg += "；" + "、".join(labels[c] for c in missing) + "未设置：这家通道的模型池里没有该类别模型"
    return {"ok": bool(applied), "applied": applied, "missing": missing, "msg": msg}



def _get_fallback_candidates(exclude_pid: str) -> list[tuple[str, str, str, str]]:
    """获取所有具备**真实**密钥/可用连接的备选供应商 (base, key, default_model, pid)。

    v15.8.3 两处修正：
    1. 旧实现只遍历内置预设，**用户自建的供应商永远进不了候选链**——用户明明
       配了可用通道，备用列表里却只有 ollama，于是「一跳到底」报全链路失败。
       现在按「预设 ∪ 用户已保存池」的并集枚举。
    2. Key 统一走 registry 取，占位值（``test_key`` 等）视为没有 Key，
       不再把它当成一条「可用备选」。
    """
    cfg = load_config()
    gw = cfg.get("gateway", {})
    saved_providers = gw.get("providers") or {}
    active_pid = gw.get("provider_id")
    deleted = set(gw.get("deleted_providers") or [])

    priority = ["deepseek", "qwen", "custom", "openai", "glm"]
    ordered = [p for p in priority if p not in deleted]
    for pid in list(saved_providers.keys()) + list(MODEL_PROVIDERS.keys()):
        if pid not in ordered and pid not in deleted:
            ordered.append(pid)

    out: list[tuple[str, str, str, str]] = []
    for pid in ordered:
        if pid == exclude_pid:
            continue
        p_info = MODEL_PROVIDERS.get(pid, {})
        saved = saved_providers.get(pid) or {}
        base = (saved.get("base_url") or p_info.get("base_url", "") or "").rstrip("/")
        if not base:
            continue
        is_local = "11434" in base or "127.0.0.1" in base or "localhost" in base
        key = _reg.key_for(pid, allow_global=(pid == active_pid))
        if key or is_local:
            model = saved.get("model") or p_info.get("default_model") or ""
            out.append((base, key, model, pid))
    return out


def chat(messages: list[dict], *, model: str | None = None,
         temperature: float = 0.8, timeout_s: float | None = None, stage: str | None = None,
         user_id: str | None = None, max_tokens: int | None = None) -> str:
    """大模型通用对话调用，全自动跨运营商路由与多通道自动熔断降级。支持 V6 独立用户 API 隔离。

    max_tokens：V14 新增。推理型模型（返回 reasoning_content）在不限制上限时会一路生成
    到上下文上限，交互式短任务（如提示词优化）会因此卡满超时。显式给一个上限可把
    单次调用从 40 秒级压到 2 秒级；不传则维持原有行为，不影响长文创作链路。
    """
    if not user_id:
        try:
            from web import admin as _web_admin
            _u = _web_admin._CURRENT_USER.get()
            if isinstance(_u, dict) and _u.get("id"):
                user_id = str(_u["id"])
        except Exception:
            pass
    base, key, target_model, provider_id = resolve_llm_endpoint(model, stage=stage, user_id=user_id)

    if not base:
        # 一家供应商都没有（用户把它们全删了）：别拿空地址去拼 URL，
        # 也别让报错写成「当前通道「」」这种看不懂的话。
        _fb = _get_fallback_candidates(provider_id)
        if _fb:
            base, key, target_model, provider_id = _fb[0]
        else:
            raise RuntimeError(
                "尚未配置任何模型服务：本次生成没有发出请求。\n"
                "请到「设置 → 模型与 Key」添加一家并填入地址、模型与 API Key。"
            )


    # 针对本地 Ollama 允许无 key 调用
    if not key and "localhost:11434" not in base and "127.0.0.1" not in base:
        fallbacks = _get_fallback_candidates(provider_id)
        if fallbacks:
            base, key, target_model, provider_id = fallbacks[0]
            logger.warning(f"[LLM] 主通道缺少密钥，自动切换至已配置备用通道 [{provider_id}]")
        else:
            raise RuntimeError(
                f"当前通道「{provider_id}」尚未配置密钥，本次生成未发出任何请求。\n"
                "请在「设置 → 模型服务」填入该通道的 API Key 并保存；"
                "若使用随包提供的通道，请联系管理员获取已开通的版本（内置官方凭证）。"
            )

    # 对话接口安全保护：若解析出的目标模型是生图/视频模型，回退到文字默认。
    # V15.9.7：优先用「文字能力线」的解析结果（capability_defaults.text /
    # 跨通道自动），而不是该供应商的预设 default——预设可能与用户配置
    # 的文字线不一致，且预设 default_model 也可能是图像类模型。
    if classify_model(target_model) in ("image", "video"):
        _cap_text = resolve_capability_default("text")
        _fallback_m = str((_cap_text or {}).get("model") or "").strip()
        if not _fallback_m:
            p_info = MODEL_PROVIDERS.get(provider_id) or {}
            _fallback_m = str(p_info.get("default_model") or "").strip()
        if _fallback_m and classify_model(_fallback_m) == "text":
            logger.warning(
                "[LLM] 对话请求解析到非文字模型 [%s]，回退文字默认 [%s]", target_model, _fallback_m)
            target_model = _fallback_m

    cfg = load_config().get("gateway", {})
    timeout = timeout_s if timeout_s is not None else cfg.get("timeout_s", 60)

    chain = [(base, key, target_model, provider_id)]
    for fb in _get_fallback_candidates(provider_id):
        chain.append(fb)

    last_err = None
    trail: list[str] = []
    for attempt_idx, (curr_base, curr_key, curr_model, curr_pid) in enumerate(chain):
        req_url = f"{curr_base}/chat/completions" if not curr_base.endswith("/chat/completions") else curr_base
        body = {
            "model": curr_model,
            "messages": messages,
            "temperature": temperature,
            "stream": False,
        }
        if max_tokens:
            body["max_tokens"] = int(max_tokens)
        headers = {"Content-Type": "application/json"}
        if curr_key:
            headers["Authorization"] = f"Bearer {curr_key}"

        is_local = "127.0.0.1" in req_url or "localhost" in req_url
        try:
            client = _get_http_client(timeout, trust_env=not is_local)
            r = client.post(req_url, json=body, headers=headers)
            if r.status_code == 200:
                payload = r.json()
                content = payload["choices"][0]["message"]["content"]
                # 双轨制计量：提取 usage，全 provider 记统计，官方通道扣费（R12 共用 helper）
                _u = payload.get("usage") or {}
                _pt = int(_u.get("prompt_tokens") or 0)
                _ct = int(_u.get("completion_tokens") or 0)
                _tt = int(_u.get("total_tokens") or 0) or (_pt + _ct)
                _meter_call(
                    curr_pid, curr_model, _pt, _ct, _tt, user_id=user_id,
                    prompt_text="\n".join(str(m.get("content", "")) for m in messages
                                           if isinstance(m, dict)),
                    completion_text=content or "",
                )
                return content
            else:
                last_err = RuntimeError(f"HTTP {r.status_code}: {r.text[:200]}")
                trail.append(f"{curr_pid} {curr_base} → {_explain_status(r.status_code, r.text[:200])}")
                logger.warning(f"[LLM] 渠道 [{curr_pid}] 返回异常状态码: {r.status_code}，尝试备用通道...")
        except Exception as e:
            last_err = e
            trail.append(f"{curr_pid} {curr_base} → 连接失败：{type(e).__name__}: {str(e)[:120]}")
            logger.warning(f"[LLM] 渠道 [{curr_pid}] 发生异常: {e}，正在尝试自动降级转移...")
            # 传输层异常后共享连接池可能残留坏连接：丢弃重建（v15.9.8）
            try:
                _drop_http_client(_get_http_client(timeout, trust_env=not is_local))
            except Exception:
                pass

    raise RuntimeError(_format_chain_failure(chain, trail, last_err))


def _explain_status(code: int, body: str = "") -> str:
    """把 HTTP 状态码翻译成用户能动手的提示（写进错误信息，前端直接展示）。"""
    hints = {
        401: "密钥无效或无权限（请检查 API Key 是否属于该地址）",
        403: "访问被拒绝（Key 权限不足，或该模型未对当前账号开放）",
        404: "地址或模型不存在（常见原因：base_url 少了或多了 /v1）",
        429: "触发限流或额度不足（稍后重试，或更换通道）",
        500: "上游服务内部错误",
        502: "上游网关错误（中转地址可能已失效）",
        503: "上游服务暂不可用",
        504: "上游响应超时",
    }
    hint = hints.get(code, "请求被上游拒绝")
    detail = (body or "").strip().replace("\n", " ")[:80]
    return f"HTTP {code} · {hint}" + (f" · {detail}" if detail else "")


def _format_chain_failure(chain: list, trail: list[str], last_err) -> str:
    """组装「逐通道诊断」错误信息，替代笼统的「全链路失败」。"""
    lines = [f"大模型调用失败：已尝试 {len(chain)} 条通道"]
    for item in trail:
        lines.append(f"  · {item}")
    if len(chain) == 1:
        lines.append("  （当前只有 1 条可用通道，建议在「设置 → 模型服务」再配置一条备用通道）")
    lines.append("请到「设置 → 模型服务」核对上面这些通道的地址与密钥；"
                 "地址需以 http(s):// 开头，OpenAI 兼容端点通常以 /v1 结尾。")
    if last_err is not None and not trail:
        lines.append(f"最后错误：{last_err}")
    return "\n".join(lines)


def chat_stream(messages: list[dict], *, model: str | None = None,
                temperature: float = 0.8, timeout_s: float | None = None, stage: str | None = None,
                user_id: str | None = None):
    """流式打字机输出生成器，实时 yield 文本 chunk (SSE)。

    v15.9.8 修复：
    1. ``user_id`` 全链路透传——此前签名收了但没传给 ``resolve_llm_endpoint``，
       BYOK 用户在流式链路上永远走不到自己的通道；且计量时 ``user_id=None``，
       官方通道调用全部落进「仅记统计未扣费」分支（资损）。
    2. 对齐 ``chat()`` 的逐通道降级链：主通道握手失败自动换备用通道，
       全链失败时给出 ``_format_chain_failure`` 的逐通道诊断。
    """
    # 与 chat() 同款：未显式传入时从请求上下文补齐（guard() 写入的 ContextVar）。
    # 没有 user_id，官方通道在 record_llm_call 里只会记统计不扣费——这是资损。
    if not user_id:
        try:
            from web import admin as _web_admin
            _u = _web_admin._CURRENT_USER.get()
            if isinstance(_u, dict) and _u.get("id"):
                user_id = str(_u["id"])
        except Exception:
            pass
    base, key, target_model, provider_id = resolve_llm_endpoint(
        model, stage=stage, user_id=user_id)

    if not base:
        # 一家供应商都没有（用户把它们全删了）：别拿空地址去拼 URL，
        # 也别让报错写成「当前通道「」」这种看不懂的话。
        _fb = _get_fallback_candidates(provider_id)
        if _fb:
            base, key, target_model, provider_id = _fb[0]
        else:
            raise RuntimeError(
                "尚未配置任何模型服务：本次生成没有发出请求。\n"
                "请到「设置 → 模型与 Key」添加一家并填入地址、模型与 API Key。"
            )

    if not key and "localhost:11434" not in base and "127.0.0.1" not in base:
        fallbacks = _get_fallback_candidates(provider_id)
        if fallbacks:
            base, key, target_model, provider_id = fallbacks[0]
            logger.warning(f"[LLM] 流式主通道缺少密钥，自动切换至已配置备用通道 [{provider_id}]")
        else:
            raise RuntimeError(f"供应商 [{provider_id}] 尚未配置 API Key")

    if classify_model(target_model) in ("image", "video"):
        # 对齐 chat()：优先用文字能力线解析结果，而不是该供应商的预设 default
        _cap_text = resolve_capability_default("text")
        _fallback_m = str((_cap_text or {}).get("model") or "").strip()
        if not _fallback_m:
            p_info = MODEL_PROVIDERS.get(provider_id) or {}
            _fallback_m = str(p_info.get("default_model") or "").strip()
        if _fallback_m and classify_model(_fallback_m) == "text":
            logger.warning(
                "[LLM] 流式请求解析到非文字模型 [%s]，回退文字默认 [%s]",
                target_model, _fallback_m)
            target_model = _fallback_m

    cfg = load_config().get("gateway", {})
    timeout = timeout_s if timeout_s is not None else cfg.get("timeout_s", 60)

    # 逐通道降级链（对齐 chat()）：主通道 + 备用通道依次尝试
    chain = [(base, key, target_model, provider_id)]
    chain.extend(_get_fallback_candidates(provider_id))

    last_err = None
    trail: list[str] = []
    for curr_base, curr_key, curr_model, curr_pid in chain:
        req_url = f"{curr_base}/chat/completions" if not curr_base.endswith("/chat/completions") else curr_base
        body = {
            "model": curr_model,
            "messages": messages,
            "temperature": temperature,
            "stream": True,
            # OpenAI 兼容协议：流式需显式声明才会在最后一个 chunk 返回 usage
            "stream_options": {"include_usage": True},
        }
        headers = {"Content-Type": "application/json"}
        if curr_key:
            headers["Authorization"] = f"Bearer {curr_key}"

        is_local = "127.0.0.1" in req_url or "localhost" in req_url
        _yielded_any = False
        _s_pt, _s_ct, _s_tt = 0, 0, 0
        _s_text_parts = []  # 累积流式输出文本，用于 usage 缺失时估算
        try:
            client = _get_http_client(timeout, trust_env=not is_local)
            with client.stream("POST", req_url, json=body, headers=headers) as response:
                response.raise_for_status()
                for line in response.iter_lines():
                    if not line:
                        continue
                    if line.startswith("data: "):
                        data_str = line[6:].strip()
                        if data_str == "[DONE]":
                            break
                        try:
                            import json as _json
                            chunk = _json.loads(data_str)
                            # SSE usage 累加（最后一个 chunk 通常带 usage；没有则记 0）
                            _u = chunk.get("usage") or {}
                            if _u:
                                _s_pt = int(_u.get("prompt_tokens") or _s_pt)
                                _s_ct = int(_u.get("completion_tokens") or _s_ct)
                                _s_tt = int(_u.get("total_tokens") or _s_tt)
                            delta = chunk["choices"][0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                _s_text_parts.append(content)
                                _yielded_any = True
                                yield content
                        except Exception as chunk_exc:
                            # why：单个 SSE chunk 损坏不应掐断整条流；原实现
                            # except Exception: pass 让坏块无声蒸发，排查流式
                            # 乱码/断流时毫无线索。debug 级别避免刷屏。
                            logger.debug("[LLM] 流式 chunk 解析失败（通道 %s）: %s (%r)",
                                         curr_pid, chunk_exc, data_str[:120])
            # 流结束：双轨制计量（R12 共用 helper；user_id 缺失会导致漏扣费）
            if not _s_tt:
                _s_tt = _s_pt + _s_ct
            _meter_call(
                curr_pid, curr_model, _s_pt, _s_ct, _s_tt, user_id=user_id,
                prompt_text="\n".join(str(m.get("content", "")) for m in messages
                                       if isinstance(m, dict)),
                completion_text="".join(_s_text_parts),
            )
            return  # 本通道完整走完，不再尝试后续通道
        except Exception as e:
            last_err = e
            trail.append(f"{curr_pid} {curr_base} → {type(e).__name__}: {str(e)[:120]}")
            logger.warning("[LLM] 流式渠道 [%s] 发生异常: %s，尝试自动降级转移...", curr_pid, e)
            # 传输层异常后共享连接池可能残留坏连接：丢弃重建（v15.9.8）
            try:
                _drop_http_client(_get_http_client(timeout, trust_env=not is_local))
            except Exception:
                pass
            if _yielded_any:
                # why：已经向客户端吐过 chunk，再换通道会出现「前半篇 A 模型、
                # 后半篇 B 模型」的缝合文本——此时只能终止并由前端失败气泡呈现。
                raise RuntimeError(_format_chain_failure(chain, trail, last_err)) from e

    raise RuntimeError(_format_chain_failure(chain, trail, last_err))


def _meter_call(provider_id: str, model: str, prompt_tokens: int, completion_tokens: int,
                total_tokens: int, *, user_id: str | None, prompt_text: str,
                completion_text: str) -> None:
    """双轨制计量统一入口（R12：chat 与 chat_stream 共用，消除重复实现）。

    官方通道扣额度，自备 Key 仅统计；失败只告警不阻塞返回。
    """
    try:
        from studio import llm_metering as _metering

        _metering.record_llm_call(
            provider_id, model, prompt_tokens, completion_tokens, total_tokens,
            user_id=user_id, prompt_text=prompt_text, completion_text=completion_text,
        )
    except _metering.InsufficientCreditsError:
        raise
    except Exception as me:  # noqa: BLE001
        logger.warning(f"[LLM] 用量计量失败（不阻塞返回）: {me}")


def available() -> bool:
    """是否有**真正可用**的通道（占位值不算）。

    旧实现只看「环境变量里有没有这个键」，于是 ``MEDIAFLOW_APIPOOL_KEY=test_key``
    这种出厂示例值会被判为「已配置」，界面显示正常、一点就 401。现在统一用
    registry 的取键规则：空值与占位值一律等同于没有 Key。
    """
    cfg = load_config().get("gateway", {})
    pid = str(cfg.get("provider_id") or "")
    base = str(cfg.get("base_url") or "")
    if "11434" in base or "127.0.0.1" in base or "localhost" in base:
        return True  # 本机 Ollama 允许无 Key
    if _reg.key_for(pid, allow_global=True):
        return True
    # 只有「带真实密钥」的备用通道才算可用；本机预设不能凭空撑起「可用」的判断
    return any(c[1] for c in _get_fallback_candidates(pid))


def diagnose() -> dict:
    """通道自检：当前用哪个地址、哪把 Key、来自哪里、为什么可能用不了。

    存在的意义：客户机（尤其 Windows）拿不到服务端日志。把「解析结果」直接
    暴露成结构化数据，设置页与诊断页可以直接展示，用户不用再猜。
    注意：**绝不返回 Key 明文**，只返回来源标识与末四位。
    """
    cfg = load_config().get("gateway", {})
    pid = str(cfg.get("provider_id") or "")
    preset = MODEL_PROVIDERS.get(pid, {})
    entry = (cfg.get("providers") or {}).get(pid) or {}

    raw_env = _reg.env()
    spec_name = f"MEDIAFLOW_KEY_{pid.upper()}"
    raw_spec = str(raw_env.get(spec_name) or "")
    raw_global = str(raw_env.get("MEDIAFLOW_APIPOOL_KEY") or "")

    key = _reg.key_for(pid, allow_global=True)
    if key and key == raw_spec.strip():
        key_source = spec_name
    elif key:
        key_source = "MEDIAFLOW_APIPOOL_KEY"
    else:
        key_source = "none"

    placeholders = [
        name for name, val in ((spec_name, raw_spec), ("MEDIAFLOW_APIPOOL_KEY", raw_global))
        if val and _reg.is_placeholder(val)
    ]
    candidates_all = _get_fallback_candidates(pid)
    candidates = [c[3] for c in candidates_all]
    keyed_fallbacks = [c[3] for c in candidates_all if c[1]]

    if key:
        advice = "当前通道已配置可用密钥，可直接调用。"
    elif placeholders:
        advice = ("检测到示例值（" + "、".join(placeholders) + "），已按「未配置」处理并自动忽略。")
    elif keyed_fallbacks:
        advice = f"当前通道缺少密钥，将自动改用备用通道：{'、'.join(keyed_fallbacks[:3])}。"
    else:
        advice = "当前没有任何可用通道（地址或密钥尚未配置）。"

    return {
        "provider_id": pid,
        "provider_name": entry.get("name") or preset.get("name") or pid,
        "base_url": str(entry.get("base_url") or preset.get("base_url") or ""),
        "model": str(entry.get("model") or preset.get("default_model") or ""),
        "key_present": bool(key),
        "key_source": key_source,
        "key_tail": (key[-4:] if len(key) >= 8 else ""),
        "placeholder_keys": placeholders,
        "fallback_providers": candidates,
        "ready": bool(key or keyed_fallbacks),
        "advice": advice,
    }



