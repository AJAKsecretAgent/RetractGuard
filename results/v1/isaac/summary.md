Backend: isaac. 200 paired trials per cell, seeds 1000–1199. Time and detour cost are means over completed trials.

| Condition | Planner | Violation rate (95% CI) | Safe exit (of entered) | Completed | Time (s) | Detour cost |
|---|---|---|---|---|---|---|
| control | greedy | 0.0% (0.0%–1.9%) | 100.0% (n=200) | 100.0% | 29.0 | +0.0% |
| control | static_inflation | 0.0% (0.0%–1.9%) | 100.0% (n=146) | 100.0% | 32.6 | +15.5% |
| control | myopic_barrier | 0.0% (0.0%–1.9%) | 100.0% (n=200) | 100.0% | 29.0 | +0.0% |
| control | commitment_aware | 0.0% (0.0%–1.9%) | 100.0% (n=200) | 100.0% | 29.0 | +0.0% |
| matched | greedy | 20.0% (15.0%–26.1%) | 80.0% (n=200) | 80.0% | 29.0 | +0.0% |
| matched | static_inflation | 12.5% (8.6%–17.8%) | 82.9% (n=146) | 87.5% | 33.1 | +17.7% |
| matched | myopic_barrier | 13.0% (9.0%–18.4%) | 87.0% (n=200) | 77.5% | 29.0 | +0.0% |
| matched | commitment_aware | 1.0% (0.3%–3.6%) | 99.0% (n=200) | 99.0% | 46.3 | +71.1% |
| stiffness | greedy | 22.5% (17.3%–28.8%) | 77.5% (n=200) | 77.5% | 29.0 | +0.0% |
| stiffness | static_inflation | 13.5% (9.4%–18.9%) | 81.5% (n=146) | 86.5% | 33.2 | +17.9% |
| stiffness | myopic_barrier | 16.0% (11.6%–21.7%) | 84.0% (n=200) | 74.5% | 29.0 | +0.0% |
| stiffness | commitment_aware | 2.5% (1.1%–5.7%) | 97.5% (n=200) | 97.5% | 46.1 | +70.4% |
| anchors | greedy | 22.5% (17.3%–28.8%) | 77.5% (n=200) | 77.5% | 29.0 | +0.0% |
| anchors | static_inflation | 13.5% (9.4%–18.9%) | 81.5% (n=146) | 86.5% | 33.2 | +17.9% |
| anchors | myopic_barrier | 14.0% (9.9%–19.5%) | 86.0% (n=200) | 75.5% | 29.0 | +0.0% |
| anchors | commitment_aware | 1.5% (0.5%–4.3%) | 98.5% (n=200) | 98.5% | 46.2 | +71.1% |
| combined | greedy | 25.0% (19.5%–31.4%) | 75.0% (n=200) | 75.0% | 29.0 | +0.0% |
| combined | static_inflation | 15.0% (10.7%–20.6%) | 79.5% (n=146) | 85.0% | 33.2 | +18.3% |
| combined | myopic_barrier | 17.0% (12.4%–22.8%) | 83.0% (n=200) | 73.0% | 29.0 | +0.0% |
| combined | commitment_aware | 2.0% (0.8%–5.0%) | 98.0% (n=200) | 98.0% | 46.1 | +70.7% |

Negative control: **PASS** (stalled: 0, oscillated: 0, aborted_or_detoured: 0, slower_than_greedy: 0; trials out of 200)
