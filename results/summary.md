Backend: proxy. 400 paired trials per cell, seeds 5000–5399. Time and detour cost are means over completed trials.

| Condition | Planner | Violation rate (95% CI) | Safe exit (of entered) | Completed | Time (s) | Detour cost |
|---|---|---|---|---|---|---|
| control | greedy | 0.0% (0.0%–1.0%) | 100.0% (n=400) | 100.0% | 29.0 | +0.0% |
| control | static_inflation | 0.0% (0.0%–1.0%) | 100.0% (n=286) | 100.0% | 32.8 | +16.4% |
| control | myopic_barrier | 0.0% (0.0%–1.0%) | 100.0% (n=400) | 100.0% | 29.0 | +0.0% |
| control | commitment_aware | 0.0% (0.0%–1.0%) | 100.0% (n=400) | 100.0% | 29.0 | +0.0% |
| matched | greedy | 27.3% (23.1%–31.8%) | 72.8% (n=400) | 72.8% | 29.0 | +0.0% |
| matched | static_inflation | 16.5% (13.2%–20.5%) | 76.9% (n=286) | 83.5% | 33.5 | +19.7% |
| matched | myopic_barrier | 17.8% (14.3%–21.8%) | 82.2% (n=400) | 70.8% | 29.0 | +0.0% |
| matched | commitment_aware | 3.0% (1.7%–5.2%) | 97.0% (n=400) | 97.0% | 43.6 | +59.9% |
| stiffness | greedy | 28.0% (23.8%–32.6%) | 72.0% (n=400) | 72.0% | 29.0 | +0.0% |
| stiffness | static_inflation | 17.2% (13.9%–21.3%) | 75.9% (n=286) | 82.8% | 33.6 | +19.8% |
| stiffness | myopic_barrier | 19.0% (15.5%–23.1%) | 81.0% (n=400) | 70.2% | 29.0 | +0.0% |
| stiffness | commitment_aware | 3.0% (1.7%–5.2%) | 97.0% (n=400) | 97.0% | 43.6 | +59.9% |
| anchors | greedy | 24.5% (20.5%–28.9%) | 75.5% (n=400) | 75.5% | 29.0 | +0.0% |
| anchors | static_inflation | 14.2% (11.2%–18.0%) | 80.1% (n=286) | 85.8% | 33.4 | +19.1% |
| anchors | myopic_barrier | 16.8% (13.4%–20.7%) | 83.2% (n=400) | 73.0% | 29.0 | +0.0% |
| anchors | commitment_aware | 2.2% (1.2%–4.2%) | 97.8% (n=400) | 97.8% | 43.0 | +57.4% |
| combined | greedy | 26.5% (22.4%–31.0%) | 73.5% (n=400) | 73.5% | 29.0 | +0.0% |
| combined | static_inflation | 16.5% (13.2%–20.5%) | 76.9% (n=286) | 83.5% | 33.5 | +19.7% |
| combined | myopic_barrier | 18.8% (15.2%–22.9%) | 81.2% (n=400) | 71.8% | 29.0 | +0.0% |
| combined | commitment_aware | 3.0% (1.7%–5.2%) | 97.0% (n=400) | 97.0% | 43.0 | +57.4% |

Negative control: **PASS** (stalled: 0, oscillated: 0, aborted_or_detoured: 0, slower_than_greedy: 0; trials out of 400)
