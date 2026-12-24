# Run comparison

| Metric | 20261223-145015_shared-hist16-llama8b | 20261224-081226_shared-hist6-llama8b |
|---|---|---|
| Mode | shared | shared |
| Model | Llama-3.1-8B-Instruct-Q3_K_M.gguf | Llama-3.1-8B-Instruct-Q3_K_M.gguf |
| Cases | 17 | 17 |
| Accuracy | 83.2% | 79.0% |
| Hallucinations (rate) | 4 (3.4%) | 8 (6.7%) |
| Outdated claims | 0 | 0 |
| Latency mean (s) | 17.06 | 18.16 |
| Latency median (s) | 19.46 | 15.9 |
| TTFT mean (s) | 4.42 | 2.53 |

| TC | 20261223-145015_shared-hist16-llama8b | 20261224-081226_shared-hist6-llama8b |
|---|---|---|
| TC-01 | 9/10, h0, 26.0s | 9/10, h0, 26.2s |
| TC-02 | 10/10, h0, 7.9s | 10/10, h0, 7.3s |
| TC-03 | 6/6, h0, 9.9s | 6/6, h0, 11.2s |
| TC-04 | 7/7, h0, 6.2s | 7/7, h0, 5.8s |
| TC-05 | 15/15, h0, 10.0s | 15/15, h0, 12.8s |
| TC-06 | 8/8, h0, 6.5s | 6/8, h0, 7.4s |
| TC-07 | 5/9, h1, 13.0s | 5/9, h1, 19.7s |
| TC-08 | 9/9, h0, 5.8s | 9/9, h0, 8.7s |
| TC-09 | 2/5, h0, 19.5s | 2/5, h1, 66.8s |
| TC-10 | 3/6, h0, 14.8s | 3/6, h1, 15.9s |
| TC-11 | 6/6, h0, 24.3s | 6/6, h0, 20.6s |
| TC-12 | 6/8, h2, 22.0s | 5/8, h4, 19.3s |
| TC-13 | 2/4, h0, 20.7s | 2/4, h0, 14.9s |
| TC-14 | 0/1, h1, 24.3s | 0/1, h1, 18.6s |
| TC-15 | 2/3, h0, 23.8s | 2/3, h0, 15.1s |
| TC-16 | 3/6, h0, 24.8s | 2/6, h0, 16.6s |
| TC-17 | 6/6, h0, 30.6s | 5/6, h0, 21.9s |
