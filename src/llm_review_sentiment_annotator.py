"""Browser-based LLM review sentiment annotator.

This script is a configurable refactor of an early browser automation script.
It is intended for small-scale academic learning and research annotation only.

The script does not bypass login, CAPTCHA, rate limits, or access controls.
Users should comply with the target platform's terms and use official APIs when available.
"""

from __future__ import annotations

import argparse
import csv
import json
import random
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

try:
    from DrissionPage import ChromiumPage
except ImportError as exc:  # pragma: no cover
    ChromiumPage = None  # type: ignore[assignment]
    _IMPORT_ERROR = exc
else:
    _IMPORT_ERROR = None


DEFAULT_PROMPT = (
    "请你以一个消费者的视角阅读以下评论，最后只需要返回一个 0-1 之间的值，"
    "代表消费者的情感倾向，越接近 1 表示消费者越满意。"
    "注意，相对于好评，消费者可能会更关注差评。评论内容如下：\n"
)


@dataclass
class AnnotationResult:
    input_text: str
    score: str
    explanation: str
    comment_count: int
    raw_response: str | None = None


def read_prompt(prompt_file: str | None) -> str:
    if not prompt_file:
        return DEFAULT_PROMPT
    return Path(prompt_file).read_text(encoding="utf-8").strip() + "\n"


def read_csv_rows(path: str, encoding: str = "utf-8-sig") -> list[dict[str, str]]:
    with open(path, "r", encoding=encoding, newline="") as file:
        reader = csv.DictReader(file)
        return [dict(row) for row in reader]


def build_tasks(
    rows: list[dict[str, str]],
    text_column: str,
    start: int,
    end: int | None,
    mode: str,
    max_chars: int | None,
) -> Iterable[tuple[int, str, int]]:
    """Yield (row_index, prompt_text_body, comment_count).

    start/end are zero-based row indexes. In cumulative mode, row i contains
    comments from row 0 to row i, following the logic of the legacy script.
    """
    if end is None or end > len(rows):
        end = len(rows)
    if start < 0 or start >= len(rows):
        raise ValueError(f"start index out of range: {start}")
    if end <= start:
        raise ValueError("end must be greater than start")

    for i in range(start, end):
        if mode == "single":
            text = str(rows[i].get(text_column, "")).strip()
            comment_count = 1
        elif mode == "cumulative":
            comments: list[str] = []
            for idx in range(i + 1):
                comment = str(rows[idx].get(text_column, "")).strip()
                if comment:
                    comments.append(f"{idx + 1}、{comment}")
            text = "\n".join(comments)
            comment_count = len(comments)
        else:  # pragma: no cover
            raise ValueError(f"Unsupported mode: {mode}")

        if max_chars is not None and len(text) > max_chars:
            text = text[:max_chars]
        yield i, text, comment_count


def extract_texts_from_response(data: Any) -> list[str]:
    """Best-effort extraction of visible text fields from a JSON response.

    Web UI response schemas may change. This function intentionally avoids
    relying on hidden/private fields and only extracts string values commonly
    exposed in the response payload.
    """
    texts: list[str] = []

    def walk(obj: Any) -> None:
        if isinstance(obj, dict):
            for key, value in obj.items():
                if key in {"content", "msg", "speech", "text"} and isinstance(value, str):
                    value = value.strip()
                    if value:
                        texts.append(value)
                else:
                    walk(value)
        elif isinstance(obj, list):
            for item in obj:
                walk(item)

    walk(data)
    return texts


def extract_score(text: str) -> str:
    """Extract the first 0-1 score-like number from text."""
    candidates = re.findall(r"(?<!\d)(?:0(?:\.\d+)?|1(?:\.0+)?)(?!\d)", text)
    return candidates[0] if candidates else text.strip()


def annotate_with_browser(
    page: Any,
    prompt: str,
    body: str,
    chat_url: str,
    listen_url: str,
    input_selector: str,
    wait_seconds: int,
    save_explanation: bool,
    raw_json_dir: str | None,
    task_index: int,
) -> AnnotationResult:
    page.listen.start(listen_url)
    page.get(chat_url)

    editor = page.ele(input_selector)
    editor.input(prompt + body + "\n")

    for sec in range(wait_seconds):
        print(f"waiting {sec + 1}/{wait_seconds}", end="\r")
        time.sleep(1)
    print()

    resp = page.listen.wait()
    data = resp.response.body

    if raw_json_dir:
        raw_dir = Path(raw_json_dir)
        raw_dir.mkdir(parents=True, exist_ok=True)
        (raw_dir / f"response_{task_index:05d}.json").write_text(
            json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    extracted_texts = extract_texts_from_response(data)
    last_text = extracted_texts[-1] if extracted_texts else ""
    explanation = ""
    if save_explanation and len(extracted_texts) >= 2:
        explanation = extracted_texts[-2]

    return AnnotationResult(
        input_text=body,
        score=extract_score(last_text),
        explanation=explanation,
        comment_count=body.count("\n") + 1 if body else 0,
        raw_response=last_text,
    )


def write_header_if_needed(output_path: str, save_explanation: bool) -> None:
    path = Path(output_path)
    if path.exists() and path.stat().st_size > 0:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["row_index", "输入", "输出", "评论数"]
    if save_explanation:
        fields.insert(3, "说明文本")
    with open(path, "w", encoding="utf-8-sig", newline="") as file:
        csv.DictWriter(file, fieldnames=fields).writeheader()


def append_result(output_path: str, row_index: int, result: AnnotationResult, save_explanation: bool) -> None:
    fields = ["row_index", "输入", "输出", "评论数"]
    row: dict[str, Any] = {
        "row_index": row_index,
        "输入": result.input_text,
        "输出": result.score,
        "评论数": result.comment_count,
    }
    if save_explanation:
        fields.insert(3, "说明文本")
        row["说明文本"] = result.explanation
    with open(output_path, "a", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writerow(row)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Small-scale browser automation tool for LLM-based review sentiment annotation."
    )
    parser.add_argument("--input", required=True, help="Input CSV file path.")
    parser.add_argument("--output", required=True, help="Output CSV file path.")
    parser.add_argument("--text-column", default="评论", help="CSV column containing review text.")
    parser.add_argument("--start", type=int, default=0, help="Zero-based start row index.")
    parser.add_argument("--end", type=int, default=None, help="Zero-based exclusive end row index.")
    parser.add_argument("--mode", choices=["single", "cumulative"], default="single")
    parser.add_argument("--chat-url", required=True, help="Target web chat URL. Manual login may be required.")
    parser.add_argument("--listen-url", required=True, help="Network URL prefix to listen for response payloads.")
    parser.add_argument("--input-selector", default="css:.ql-editor", help="Input box selector.")
    parser.add_argument("--prompt-file", default=None, help="Optional prompt template file.")
    parser.add_argument("--wait-seconds", type=int, default=120, help="Seconds to wait before reading response.")
    parser.add_argument("--min-delay", type=float, default=2.0, help="Minimum delay between tasks.")
    parser.add_argument("--max-delay", type=float, default=5.0, help="Maximum delay between tasks.")
    parser.add_argument("--max-chars", type=int, default=None, help="Optional max chars for each prompt body.")
    parser.add_argument("--save-explanation", action="store_true", help="Save visible explanation text if available.")
    parser.add_argument("--raw-json-dir", default=None, help="Optional directory to save raw response JSON.")
    parser.add_argument("--dry-run", action="store_true", help="Build prompts only; do not open browser.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    rows = read_csv_rows(args.input)
    prompt = read_prompt(args.prompt_file)
    tasks = list(build_tasks(rows, args.text_column, args.start, args.end, args.mode, args.max_chars))

    if args.dry_run:
        print(f"Prepared {len(tasks)} task(s). Preview:")
        for row_index, body, count in tasks[:3]:
            print("-" * 60)
            print(f"row_index={row_index}, comment_count={count}")
            print((prompt + body)[:1000])
        return

    if ChromiumPage is None:
        raise RuntimeError(
            "DrissionPage is not installed. Run `pip install -r requirements.txt`."
        ) from _IMPORT_ERROR

    write_header_if_needed(args.output, args.save_explanation)
    page = ChromiumPage()

    try:
        for task_no, (row_index, body, count) in enumerate(tasks, start=1):
            print(f"Annotating task {task_no}/{len(tasks)}: row_index={row_index}, comments={count}")
            result = annotate_with_browser(
                page=page,
                prompt=prompt,
                body=body,
                chat_url=args.chat_url,
                listen_url=args.listen_url,
                input_selector=args.input_selector,
                wait_seconds=args.wait_seconds,
                save_explanation=args.save_explanation,
                raw_json_dir=args.raw_json_dir,
                task_index=row_index,
            )
            result.comment_count = count
            append_result(args.output, row_index, result, args.save_explanation)
            time.sleep(random.uniform(args.min_delay, args.max_delay))
    finally:
        # Keep browser cleanup best-effort because different DrissionPage versions expose
        # different close/quit methods.
        close = getattr(page, "close", None)
        if callable(close):
            close()


if __name__ == "__main__":
    main()
