"""So sánh Gemini và character trigram trên cùng tập near-miss."""

import argparse
from functools import lru_cache
import os
from pathlib import Path

import numpy as np

from trap import entity_guard, load_pairs, score_pairs, sweep


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("gemini_near_miss.md"))
    args = parser.parse_args()
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if not api_key:
        parser.error("Cần cấu hình GEMINI_API_KEY hoặc GOOGLE_API_KEY trong môi trường.")

    from google import genai

    client = genai.Client(api_key=api_key)
    model = "gemini-embedding-001"

    @lru_cache(maxsize=None)
    def gemini_embedding(text):
        response = client.models.embed_content(model=model, contents=text)
        return np.asarray(response.embeddings[0].values)

    pairs = load_pairs()
    thresholds = (0.80, 0.85, 0.90, 0.95)
    lines = [
        "# Semantic cache · Gemini và character trigram",
        "",
        f"Tập dữ liệu gồm {len(pairs)} cặp. Model Gemini là `{model}`.",
        "",
        "| Embedding | Entity guard | Ngưỡng | Hit rate | True hit | False hit | False-hit rate |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for label, scored in (("Trigram", score_pairs(pairs)), ("Gemini", score_pairs(pairs, gemini_embedding))):
        for guard_name, guard in (("Tắt", None), ("Bật", entity_guard)):
            for row in sweep(scored, thresholds, guard):
                lines.append(
                    f"| {label} | {guard_name} | {row['threshold']:.2f} | {row['hit_rate']:.1%} | "
                    f"{row['true_hits']} | {row['false_hits']} | {row['false_hit_rate']:.1%} |"
                )
    args.output.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
