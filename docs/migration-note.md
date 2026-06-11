# Migration Note

The original script was a personal browser automation experiment for review sentiment annotation. It used DrissionPage to open a web-based LLM chat page, input cumulative product review text, listen for a conversation response API, and save the returned result into CSV.

This repository reorganizes that script into a maintainable open-source project:

- `legacy/test.py` preserves the original implementation;
- `src/llm_review_sentiment_annotator.py` provides a configurable command-line version;
- hard-coded paths and URLs are replaced with parameters;
- documentation and ethical-use statements are added;
- data files are excluded from version control by default.

The goal is not to provide a mass automation tool, but to document and refactor an early research-learning script into a cleaner, reproducible project.
