Backend: proxy. 200 paired trials per cell, seeds 1000–1199. Time and detour cost are means over completed trials.

| Condition | Planner | Violation rate (95% CI) | Safe exit (of entered) | Completed | Time (s) | Detour cost |
|---|---|---|---|---|---|---|
| control | greedy | 0.0% (0.0%–1.9%) | 100.0% (n=200) | 100.0% | 29.0 | +0.0% |
| control | static_inflation | 0.0% (0.0%–1.9%) | 100.0% (n=146) | 100.0% | 32.6 | +15.5% |
| control | myopic_barrier | 0.0% (0.0%–1.9%) | 100.0% (n=200) | 100.0% | 29.0 | +0.0% |
| control | commitment_aware | 0.0% (0.0%–1.9%) | 100.0% (n=200) | 100.0% | 29.0 | +0.0% |
| matched | greedy | 26.0% (20.4%–32.5%) | 74.0% (n=200) | 74.0% | 29.0 | +0.0% |
| matched | static_inflation | 15.5% (11.1%–21.2%) | 78.8% (n=146) | 84.5% | 33.2 | +18.4% |
| matched | myopic_barrier | 18.5% (13.7%–24.5%) | 81.5% (n=200) | 73.5% | 29.0 | +0.0% |
| matched | commitment_aware | 2.0% (0.8%–5.0%) | 98.0% (n=200) | 98.0% | 46.8 | +73.5% |
| stiffness | greedy | 27.0% (21.3%–33.5%) | 73.0% (n=200) | 73.0% | 29.0 | +0.0% |
| stiffness | static_inflation | 16.0% (11.6%–21.7%) | 78.1% (n=146) | 84.0% | 33.3 | +18.5% |
| stiffness | myopic_barrier | 20.5% (15.5%–26.6%) | 79.5% (n=200) | 71.5% | 29.0 | +0.0% |
| stiffness | commitment_aware | 3.0% (1.4%–6.4%) | 97.0% (n=200) | 97.0% | 46.6 | +72.6% |
| anchors | greedy | 24.0% (18.6%–30.4%) | 76.0% (n=200) | 76.0% | 29.0 | +0.0% |
| anchors | static_inflation | 14.5% (10.3%–20.0%) | 80.1% (n=146) | 85.5% | 33.2 | +18.2% |
| anchors | myopic_barrier | 15.0% (10.7%–20.6%) | 85.0% (n=200) | 74.5% | 29.0 | +0.0% |
| anchors | commitment_aware | 2.0% (0.8%–5.0%) | 98.0% (n=200) | 98.0% | 46.5 | +72.2% |
| combined | greedy | 25.5% (20.0%–32.0%) | 74.5% (n=200) | 74.5% | 29.0 | +0.0% |
| combined | static_inflation | 15.5% (11.1%–21.2%) | 78.8% (n=146) | 84.5% | 33.2 | +18.4% |
| combined | myopic_barrier | 18.5% (13.7%–24.5%) | 81.5% (n=200) | 73.0% | 29.0 | +0.0% |
| combined | commitment_aware | 2.0% (0.8%–5.0%) | 98.0% (n=200) | 98.0% | 46.5 | +72.2% |

Negative control: **PASS** (stalled: 0, oscillated: 0, aborted_or_detoured: 0, slower_than_greedy: 0; trials out of 200)
