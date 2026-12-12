"""
六级英文作文智能批改助手 —— Flask 后端

流程：网页提交英文作文 -> 拼接 prompt -> 调用 DeepSeek API -> 返回结构化 JSON -> 前端渲染
说明：未配置 API Key 时进入演示模式，返回内置示例结果，方便本地先看界面效果。
"""

import json
import os
import re

import requests
from flask import Flask, jsonify, render_template, request

from demo_data import DEMO_RESULT, SAMPLE_ESSAY

app = Flask(__name__)

# ---------------- 配置 ----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
API_URL = "https://api.deepseek.com/v1/chat/completions"
MODEL = "deepseek-chat"
MIN_WORDS = 30      # 作文太短不批改
MAX_CHARS = 6000    # 防止一次提交过长文本


def load_env_file(path):
    """读取同目录下的 .env，把 KEY=VALUE 写进环境变量（不覆盖已有变量）。"""
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env_file(os.path.join(BASE_DIR, ".env"))
API_KEY = os.environ.get("DEEPSEEK_API_KEY", "").strip()


# ---------------- Prompt 设计 ----------------
SYSTEM_PROMPT = (
    "你是一位有十余年经验的大学英语六级写作阅卷老师，"
    "熟悉六级写作评分标准，批改耐心、点评具体，善于指出学生真正能改掉的错误。"
)

PROMPT_TEMPLATE = """请批改下面这篇大学英语六级写作。

评分依据六级写作评分标准：内容切题、语言准确、结构清晰、衔接连贯，满分 100 分。

只输出一个 JSON 对象，不要输出任何解释文字，不要加 ```json 代码块。JSON 结构如下：

{{
  "score": 0 到 100 的整数总分,
  "dimensions": {{"content": 0-100, "language": 0-100, "structure": 0-100}},
  "comment": "中文总评，120 字以内，分别点评内容、语言、结构",
  "errors": [
    {{"original": "原文中的错误片段（照抄原文）", "correction": "修改后的写法", "type": "语法/时态/搭配/拼写/标点/句式 之一", "explanation": "中文说明为什么错，一句话"}}
  ],
  "polished": "润色后的高分版本，保留原意，升级词汇与句式，分 3-4 段，段落之间用 \\n\\n 分隔",
  "vocabulary": [
    {{"basic": "原文里的普通表达", "advanced": "更高级的替换表达", "example": "一个英文例句"}}
  ],
  "outline": ["同主题写作思路提示，中文，3 到 5 条"]
}}

具体要求：
1. errors 按文中出现顺序列出最重要的 6 到 10 处，original 必须是原文里真实存在的片段。
2. vocabulary 给 5 到 8 组，替换表达要地道、符合六级高分作文习惯。
3. polished 是一篇完整可读的高分作文，不要夹中文注释。
4. 所有中文说明使用简体中文。

作文如下：
<<<
{essay}
>>>
"""


# ---------------- 调用 DeepSeek ----------------
class ApiError(Exception):
    """调用大模型失败时抛出，便于统一返回友好提示。"""


def _extract_json(text):
    """模型偶尔会多说话或包代码块，这里把 JSON 主体抠出来。"""
    text = (text or "").strip()
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fenced:
        text = fenced.group(1).strip()
    start, end = text.find("{"), text.rfind("}")
    if start != -1 and end > start:
        text = text[start:end + 1]
    return json.loads(text)


def call_deepseek(essay):
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": PROMPT_TEMPLATE.format(essay=essay)},
        ],
        "temperature": 0.2,                                   # 批改要稳，温度调低
        "response_format": {"type": "json_object"},           # 要求返回 JSON
        "max_tokens": 3000,
    }
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }
    try:
        resp = requests.post(API_URL, headers=headers, json=payload, timeout=150)
    except requests.exceptions.Timeout:
        raise ApiError("调用 DeepSeek 超时了，网络有点慢，再提交一次试试～")
    except requests.exceptions.RequestException as exc:
        raise ApiError(f"网络请求失败：{exc}")

    if resp.status_code != 200:
        try:
            detail = resp.json().get("error", {}).get("message", "")
        except ValueError:
            detail = resp.text[:200]
        if resp.status_code == 401:
            raise ApiError("API Key 无效或已过期，请检查 .env 里的 DEEPSEEK_API_KEY。")
        if resp.status_code == 402:
            raise ApiError("DeepSeek 账户余额不足，请先充值后再试。")
        raise ApiError(f"DeepSeek 返回 {resp.status_code}：{detail or '未知错误'}")

    try:
        content = resp.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError):
        raise ApiError("DeepSeek 返回的内容格式异常，请稍后重试。")

    try:
        return _extract_json(content)
    except json.JSONDecodeError:
        raise ApiError("模型这次没有按 JSON 格式返回，再提交一次通常就好了～")


def _to_score(value, default=0):
    """把模型给的分数收敛到 0-100 的整数，异常值用默认分兜底。"""
    try:
        return max(0, min(100, int(round(float(value)))))
    except (TypeError, ValueError):
        return default


def normalize(raw):
    """统一数据结构，避免模型少字段时前端崩掉。"""
    dims = raw.get("dimensions") or {}
    dimensions = {
        "content": _to_score(dims.get("content"), 0),
        "language": _to_score(dims.get("language"), 0),
        "structure": _to_score(dims.get("structure"), 0),
    }

    errors = []
    for item in (raw.get("errors") or [])[:15]:
        if not isinstance(item, dict):
            continue
        original = str(item.get("original", "")).strip()
        if not original:
            continue
        errors.append({
            "original": original,
            "correction": str(item.get("correction", "")).strip(),
            "type": str(item.get("type", "其他")).strip() or "其他",
            "explanation": str(item.get("explanation", "")).strip(),
        })

    vocabulary = []
    for item in (raw.get("vocabulary") or [])[:12]:
        if not isinstance(item, dict):
            continue
        basic = str(item.get("basic", "")).strip()
        advanced = str(item.get("advanced", "")).strip()
        if not basic or not advanced:
            continue
        vocabulary.append({
            "basic": basic,
            "advanced": advanced,
            "example": str(item.get("example", "")).strip(),
        })

    outline = [str(x).strip() for x in (raw.get("outline") or []) if str(x).strip()][:8]

    return {
        "score": _to_score(raw.get("score"), 0),
        "dimensions": dimensions,
        "comment": str(raw.get("comment", "")).strip(),
        "errors": errors,
        "polished": str(raw.get("polished", "")).strip(),
        "vocabulary": vocabulary,
        "outline": outline,
    }


# ---------------- 路由 ----------------
@app.get("/")
def index():
    return render_template(
        "index.html",
        demo_mode=not bool(API_KEY),
        sample_essay=SAMPLE_ESSAY,
    )


@app.post("/correct")
def correct():
    data = request.get_json(silent=True) or {}
    essay = (data.get("essay") or "").strip()

    if not essay:
        return jsonify({"ok": False, "error": "还没有作文哦，先把写好的文章贴进来～"}), 400
    if len(essay) > MAX_CHARS:
        return jsonify({"ok": False, "error": f"作文太长了，请控制在 {MAX_CHARS} 字符以内。"}), 400
    if len(essay.split()) < MIN_WORDS:
        return jsonify({"ok": False, "error": f"作文太短啦，至少写到 {MIN_WORDS} 个单词才有批改意义哦～"}), 400

    # 没有 Key：返回演示结果，页面顶部会标出"演示模式"
    if not API_KEY:
        return jsonify({
            "ok": True,
            "mock": True,
            "notice": "未配置 DEEPSEEK_API_KEY，当前展示的是内置示例批改结果。",
            "data": normalize(DEMO_RESULT),
        })

    try:
        raw = call_deepseek(essay)
    except ApiError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 502

    return jsonify({"ok": True, "mock": False, "data": normalize(raw)})


@app.get("/healthz")
def healthz():
    """部署到云平台时的健康检查入口。"""
    return jsonify({"status": "ok", "demo_mode": not bool(API_KEY)})


if __name__ == "__main__":
    # 本地默认 127.0.0.1:5000；云平台会注入 PORT 环境变量，此时监听 0.0.0.0
    port = int(os.environ.get("PORT", "5000"))
    on_cloud = bool(os.environ.get("PORT"))
    host = os.environ.get("HOST", "0.0.0.0" if on_cloud else "127.0.0.1")

    print("=" * 58)
    print("  六级英文作文智能批改助手")
    print("  演示模式：", "开启（未配置 API Key）" if not API_KEY else "关闭（已连接 DeepSeek）")
    print(f"  监听地址：http://{host}:{port}")
    print("=" * 58)
    app.run(host=host, port=port, debug=not on_cloud)
