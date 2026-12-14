# Semantic cache · Gemini và character trigram

Tập dữ liệu gồm 16 cặp. Model Gemini là `gemini-embedding-001`.

| Embedding | Entity guard | Ngưỡng | Hit rate | True hit | False hit | False-hit rate |
|---|---|---:|---:|---:|---:|---:|
| Trigram | Tắt | 0.80 | 68.8% | 3 | 8 | 72.7% |
| Trigram | Tắt | 0.85 | 50.0% | 1 | 7 | 87.5% |
| Trigram | Tắt | 0.90 | 43.8% | 1 | 6 | 85.7% |
| Trigram | Tắt | 0.95 | 0.0% | 0 | 0 | 0.0% |
| Trigram | Bật | 0.80 | 18.8% | 3 | 0 | 0.0% |
| Trigram | Bật | 0.85 | 6.2% | 1 | 0 | 0.0% |
| Trigram | Bật | 0.90 | 6.2% | 1 | 0 | 0.0% |
| Trigram | Bật | 0.95 | 0.0% | 0 | 0 | 0.0% |
| Gemini | Tắt | 0.80 | 100.0% | 8 | 8 | 50.0% |
| Gemini | Tắt | 0.85 | 100.0% | 8 | 8 | 50.0% |
| Gemini | Tắt | 0.90 | 81.2% | 8 | 5 | 38.5% |
| Gemini | Tắt | 0.95 | 31.2% | 5 | 0 | 0.0% |
| Gemini | Bật | 0.80 | 50.0% | 8 | 0 | 0.0% |
| Gemini | Bật | 0.85 | 50.0% | 8 | 0 | 0.0% |
| Gemini | Bật | 0.90 | 50.0% | 8 | 0 | 0.0% |
| Gemini | Bật | 0.95 | 31.2% | 5 | 0 | 0.0% |
