"""Đo cache token và TTFT qua API streaming của llama-server."""

import argparse
import csv
import json
from pathlib import Path
from statistics import median
from time import perf_counter
from urllib.request import Request, urlopen


POLICY = "\n".join(
    f"Điều {i:02d}: kiểm tra mã đơn và xác nhận ngày giao trước khi xử lý đổi trả."
    for i in range(1, 49)
)
QUESTION = "\nCâu hỏi: Khi nào đơn hàng được giao?\nTrả lời:"
ORDERS = ["A1", "B2", "C3", "A1", "B2", "D4", "E5", "F6", "G7", "H8"]


def measure(url, prompt, slot):
    body = {
        "prompt": prompt,
        "id_slot": slot,
        "cache_prompt": True,
        "stream": True,
        "n_predict": 4,
        "temperature": 0,
    }
    request = Request(
        f"{url}/completion",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    start = perf_counter()
    ttft_ms = timings = None
    with urlopen(request, timeout=60) as response:
        for line in response:
            if not line.startswith(b"data:"):
                continue
            payload = line[5:].strip()
            if payload == b"[DONE]":
                break
            event = json.loads(payload)
            if ttft_ms is None and event.get("content"):
                ttft_ms = (perf_counter() - start) * 1000
            if event.get("stop"):
                timings = event.get("timings")
    if ttft_ms is None or timings is None:
        raise RuntimeError("Phản hồi thiếu token đầu tiên hoặc số liệu timing.")
    return ttft_ms, timings["cache_n"], timings["prompt_n"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8080")
    parser.add_argument("--output", type=Path, default=Path("llama_prefix_benchmark.csv"))
    args = parser.parse_args()
    url = args.url.rstrip("/")
    layouts = ("stable_first", "order_first")
    # Warm up backend on both slots with unrelated prompts.
    for slot in range(len(layouts)):
        measure(url, "Reply with a single word: ready.", slot)

    rows = []
    for index, order_id in enumerate(ORDERS, start=1):
        order = f"Mã đơn: {order_id}"
        prompts = (f"{POLICY}\n{order}{QUESTION}", f"{order}\n{POLICY}{QUESTION}")
        for slot, (layout, prompt) in enumerate(zip(layouts, prompts)):
            ttft_ms, reused, processed = measure(url, prompt, slot)
            rows.append({
                "layout": layout,
                "request": index,
                "order_id": order_id,
                "cached_tokens": reused,
                "processed_tokens": processed,
                "ttft_ms": round(ttft_ms, 3),
            })

    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    for layout in layouts:
        sample = [row for row in rows if row["layout"] == layout]
        cached = sum(row["cached_tokens"] for row in sample)
        processed = sum(row["processed_tokens"] for row in sample)
        hits = sum(row["cached_tokens"] > row["processed_tokens"] for row in sample)
        ttft = median(row["ttft_ms"] for row in sample)
        print(f"{layout}: {hits}/{len(sample)} requests reused >50% of tokens, "
              f"{cached / (cached + processed):.1%} token reuse, median TTFT {ttft:.1f} ms")


if __name__ == "__main__":
    main()
