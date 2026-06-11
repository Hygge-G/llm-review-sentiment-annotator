# LLM Review Sentiment Annotator

A small-scale browser automation tool for research-oriented review sentiment annotation. It uses DrissionPage to control a browser, submit product review text to a web-based LLM chat interface, and save the returned sentiment score to a CSV file.

> This project is for academic learning and research reproduction only. Users must comply with the target platform's terms of service, access rules, privacy policy, and data usage requirements. This project does not provide any mechanism for bypassing login, CAPTCHA, rate limits, paywalls, or access controls.

## Origin

This repository is refactored from an early personal script stored in `legacy/test.py`. The legacy script read product reviews from a CSV file, submitted cumulative review text to a web chat page, listened for a response payload, and wrote fields such as input text, output, explanation text, and comment count to CSV.

The refactored version provides:

- configurable input/output paths;
- configurable chat URL, listener URL, and input selector;
- single-review and cumulative-review annotation modes;
- custom prompt files;
- incremental CSV writing;
- optional visible explanation and raw JSON saving;
- clear research-use and ethical-use documentation.

## Installation

Python 3.9+ is recommended.

```bash
pip install -r requirements.txt
```

A local Chromium/Chrome browser environment is required by DrissionPage. Manual login may be required before running automation.

## Example

```bash
python src/llm_review_sentiment_annotator.py \
  --input data/reviews.csv \
  --output data/annotation_result.csv \
  --text-column 评论 \
  --start 0 \
  --end 20 \
  --mode cumulative \
  --chat-url "https://example.com/chat/your-session" \
  --listen-url "https://example.com/api/conversation/detail" \
  --input-selector "css:.ql-editor" \
  --wait-seconds 120 \
  --min-delay 3 \
  --max-delay 8
```

## Ethics

Use this tool only for small-scale research, coursework, and learning. Do not use it for mass automation, platform abuse, unauthorized scraping, privacy-invasive processing, or commercial gray-market activities.

See [`docs/ethics-and-disclaimer.md`](docs/ethics-and-disclaimer.md).

## License

MIT License.
