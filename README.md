# LLM Review Sentiment Annotator

一个面向科研学习场景的 **浏览器自动化评论情感标注工具**。项目通过 DrissionPage 控制浏览器，将商品评论文本提交到网页端大模型对话界面，并把返回的情感倾向分值保存为 CSV，适用于小规模、低频、人工辅助的数据标注实验。

> 本项目仅用于科研学习与方法复现。请遵守目标平台的服务条款、robots/访问规则、隐私政策和数据使用规范。项目不包含绕过登录、验证码、风控、付费限制或访问控制的功能，也不建议用于大规模自动化访问。

## 项目来源

本仓库由早期个人脚本整理而来。原始脚本 `legacy/test.py` 的主要逻辑是：读取京东商品评论 CSV，将评论按序拼接后提交到腾讯元宝网页端对话页面，并监听接口返回内容，最终把“输入、输出、思考过程、评论数”等字段写入 CSV。

本次整理将其重构为一个更规范的 GitHub 项目，主要改动包括：

- 将硬编码的输入文件、输出文件、网页地址、监听地址改为命令行参数；
- 支持单条评论标注与累计评论标注两种模式；
- 支持自定义提示词文件；
- 支持输出 CSV 增量写入；
- 支持可选保存可见说明文本与原始 JSON；
- 增加伦理合规说明，强调仅用于科研学习；
- 保留原始脚本到 `legacy/`，方便展示项目演进过程。

## 项目结构

```text
llm-review-sentiment-annotator/
├── src/
│   ├── llm_review_sentiment_annotator.py
│   └── clean_annotation_csv.py
├── legacy/
│   └── test.py
├── docs/
│   ├── ethics-and-disclaimer.md
│   └── migration-note.md
├── examples/
│   └── commands.md
├── data/
│   └── .gitkeep
├── README.md
├── README_en.md
├── requirements.txt
├── pyproject.toml
├── .gitignore
└── LICENSE
```

## 安装

建议使用 Python 3.9+。

```bash
pip install -r requirements.txt
```

DrissionPage 需要本地可用的 Chromium/Chrome 浏览器环境。第一次运行时，建议先手动打开目标网页并完成必要的登录授权。

## 快速使用

先用 dry-run 检查提示词是否正确生成：

```bash
python src/llm_review_sentiment_annotator.py ^
  --input data/reviews.csv ^
  --output data/annotation_result.csv ^
  --text-column 评论 ^
  --start 0 ^
  --end 5 ^
  --mode cumulative ^
  --chat-url "https://example.com/chat/your-session" ^
  --listen-url "https://example.com/api/conversation/detail" ^
  --dry-run
```

正式运行示例：

```bash
python src/llm_review_sentiment_annotator.py ^
  --input data/reviews.csv ^
  --output data/annotation_result.csv ^
  --text-column 评论 ^
  --start 0 ^
  --end 20 ^
  --mode cumulative ^
  --chat-url "https://example.com/chat/your-session" ^
  --listen-url "https://example.com/api/conversation/detail" ^
  --input-selector "css:.ql-editor" ^
  --wait-seconds 120 ^
  --min-delay 3 ^
  --max-delay 8
```

说明：

- `--mode single`：每次只提交当前行评论；
- `--mode cumulative`：第 n 次提交第 1 条到第 n 条评论，复现原始脚本中的累计评论输入方式；
- `--chat-url`：网页端对话页面，需要用户自行确认有权访问；
- `--listen-url`：用于监听返回结果的接口 URL 前缀；
- `--save-explanation`：可选保存网页端可见说明文本；默认只保存输出分值；
- `--raw-json-dir`：调试时可保存原始响应 JSON，不建议上传到 GitHub。

## 输入数据格式

输入 CSV 至少需要包含一列评论文本，默认列名为：

```text
评论
```

示例：

```csv
昵称,地区,产品,日期,评论,评分,点赞量
用户A,浙江,黑色,2024-03-01,手机外观不错，续航也可以,5,12
用户B,江苏,白色,2024-03-02,发热比较明显，拍照一般,3,5
```

建议在送入网页端大模型之前，先删除或匿名化昵称、地区等可能涉及个人信息的字段。

## 输出结果

默认输出字段：

```text
row_index, 输入, 输出, 评论数
```

如果启用 `--save-explanation`，会额外输出：

```text
说明文本
```

## 数据清洗

```bash
python src/clean_annotation_csv.py \
  --input data/annotation_result.csv \
  --output data/annotation_result_cleaned.csv
```

## 合规与伦理声明

本项目仅用于科研学习、课程实验、个人方法复现和小规模辅助标注。使用者需要自行确认：

1. 数据来源合法合规；
2. 目标平台允许相关访问方式；
3. 不绕过登录、验证码、风控、访问频率限制或付费限制；
4. 不采集、存储或公开敏感个人信息；
5. 不将采集或标注结果用于违法、侵权、商业灰产或骚扰行为。

更详细说明见：[`docs/ethics-and-disclaimer.md`](docs/ethics-and-disclaimer.md)。

## License

MIT License.
