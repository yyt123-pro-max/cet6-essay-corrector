# 六级英文作文智能批改助手

面向大学英语六级写作备考的轻量批改工具：粘贴一篇英文作文，自动返回**参考分数、错误清单、高分润色版、高级替换词和写作思路**。

后端 Flask，批改能力来自 DeepSeek API，前端是单页界面，无需数据库。

![界面预览](docs/preview.png)

## 功能一览

| 功能 | 说明 |
| --- | --- |
| 作文输入 | 粘贴或直接写英文作文，实时显示词数与字符数 |
| 错误检测 | 逐条列出语法、时态、搭配、拼写、标点、句式问题，给出「原句 → 改后」对照和中文解释 |
| 作文润色 | 输出保留原意的高分版本，升级词汇与句式，可一键复制 |
| 评分与评语 | 100 分制参考分 + 内容 / 语言 / 结构三个维度分 + 中文总评 |
| 拓展素材 | 同主题高级替换词（含例句）与写作思路提示 |

## 目录结构

```
.
├── app.py              # Flask 后端：路由、Prompt 设计、DeepSeek 调用、结果整理
├── demo_data.py        # 演示数据：未配置 API Key 时展示的示例作文与示例批改结果
├── requirements.txt    # 依赖清单
├── .env.example        # 环境变量模板（复制成 .env 后填入自己的 Key）
├── templates/
│   └── index.html      # 前端页面
├── static/
│   └── style.css       # 样式
└── docs/
    ├── preview.png     # 网页界面效果图
    ├── build_report.py # 生成作业文档的脚本（python-docx）
    └── fig1_result.png # 文档中引用的界面图
```

课程作业说明文档：根目录的 `yyt-六级英文作文智能批改助手.docx`（11 页，含封面、目录、六个章节、三张表与界面截图，按课程要求覆盖「项目简介 / 功能介绍 / 运行说明 / 代码文件 / 网站网址」）。
需要改内容或换署名时，编辑 `docs/build_report.py` 里的文字后重新运行即可。

## 运行步骤

### 1. 准备环境（conda，推荐）

```bash
conda create -n cet6 python=3.10 -y
conda activate cet6
pip install -r requirements.txt
```

不用 conda 的话，Python 3.9+ 直接 `pip install -r requirements.txt` 也可以。

### 2. 配置 API Key

把 `.env.example` 复制成 `.env`，填入自己的 DeepSeek Key：

```
DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
```

Key 在 <https://platform.deepseek.com/api_keys> 申请。也可以直接设置系统环境变量 `DEEPSEEK_API_KEY`。

> 没有配置 Key 也能跑：程序会进入**演示模式**，返回内置的示例批改结果，方便先看界面和交互。
> `.env` 已写进 `.gitignore`，不会被提交到 GitHub；请不要把 Key 直接写在代码里。

### 3. 启动

```bash
python app.py
```

浏览器打开 <http://127.0.0.1:5000>，粘贴作文后点「提交批改」，等待 10–30 秒返回结果。

## 接口说明

`POST /correct`，请求体为 JSON：

```json
{ "essay": "With the rapid development of technology, ..." }
```

返回结构（便于前端直接渲染）：

```json
{
  "ok": true,
  "mock": false,
  "data": {
    "score": 71,
    "dimensions": { "content": 78, "language": 62, "structure": 74 },
    "comment": "中文总评……",
    "errors": [
      {
        "original": "online learning have become",
        "correction": "online learning has become",
        "type": "语法",
        "explanation": "online learning 是不可数名词，谓语要用单数 has。"
      }
    ],
    "polished": "润色后的完整作文……",
    "vocabulary": [
      {
        "basic": "more and more popular",
        "advanced": "increasingly popular",
        "example": "Online courses have become increasingly popular on campus."
      }
    ],
    "outline": ["同主题写作思路……"]
  }
}
```

参数异常时返回 `{"ok": false, "error": "中文提示"}` 与对应的 HTTP 状态码（400 / 502）。

## 实现要点

1. **Prompt 工程**：把批改任务拆成 5 个固定字段，要求模型只输出 JSON，并在 system 消息里设定「六级阅卷老师」身份、在 user 消息里写明评分标准与字段结构，保证结果稳定可解析。
2. **低温采样**：`temperature = 0.2`，批改类任务需要稳定而不是发散。
3. **结构化输出**：使用 `response_format={"type": "json_object"}`；模型偶尔多说话或包代码块时，用正则兜底提取 JSON 主体。
4. **容错**：超时、Key 无效、余额不足、返回格式异常都有对应的中文提示；字段缺失时会做类型收敛，保证前端不崩。
5. **降级演示**：未配置 Key 时走演示模式，不阻断界面体验。

## 部署到公网（可选）

项目已内置部署配置：`render.yaml`（Render 蓝图）、`Procfile`、`.python-version`（3.10.13），把仓库推上去就能一键部署。

### 方式 A：Render 蓝图（推荐）

1. 代码推到 GitHub 仓库。
2. 打开 <https://dashboard.render.com/blueprints>，点 **New Blueprint Instance**，选中该仓库。
3. Render 会自动读取 `render.yaml` 并创建 Web Service，无需手填构建命令。
4. 在环境变量里填 `DEEPSEEK_API_KEY`（配置里 `sync: false`，表示部署时手动填，不会进仓库）。
5. 构建完成后拿到形如 `https://cet6-essay-corrector.onrender.com` 的网址，写进作业文档。

### 方式 B：手动创建 Web Service

1. 代码推到 GitHub 仓库。
2. Render → **New** → **Web Service**，连接该仓库。
3. Build Command：`pip install -r requirements.txt`；Start Command：`python app.py`。
4. Environment Variables 里添加 `DEEPSEEK_API_KEY`（平台会注入 `PORT`，程序自动监听 `0.0.0.0`）。

### 注意事项

- 免费实例 15 分钟无访问会休眠，首次打开需要 30–60 秒唤醒。
- 单次批改 10–30 秒，免费版请求超时 100 秒，够用。
- 国内访问 Render 偶有波动；若打不开，可换 Railway、Koyeb，或改用国内云（阿里云函数计算、腾讯云 SCF，需要实名与计费配置）。

## 已知限制

- 批改结果由大模型生成，评分只是参考，不能替代老师的正式评分。
- 只做作文批改，暂不支持图片 OCR、口语评测、历史记录存储。
- 演示模式返回固定示例结果，与用户实际输入无关，仅用于展示界面。
