# Example Commands

## Dry run

```powershell
python src/llm_review_sentiment_annotator.py `
  --input data/reviews.csv `
  --output data/annotation_result.csv `
  --text-column 评论 `
  --start 0 `
  --end 5 `
  --mode cumulative `
  --chat-url "https://example.com/chat/your-session" `
  --listen-url "https://example.com/api/conversation/detail" `
  --dry-run
```

## Run annotation

```powershell
python src/llm_review_sentiment_annotator.py `
  --input data/reviews.csv `
  --output data/annotation_result.csv `
  --text-column 评论 `
  --start 130 `
  --end 200 `
  --mode cumulative `
  --chat-url "https://example.com/chat/your-session" `
  --listen-url "https://example.com/api/conversation/detail" `
  --input-selector "css:.ql-editor" `
  --wait-seconds 120 `
  --min-delay 3 `
  --max-delay 8
```

## Clean output CSV

```powershell
python src/clean_annotation_csv.py `
  --input data/annotation_result.csv `
  --output data/annotation_result_cleaned.csv
```
