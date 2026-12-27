Backend: isaac. 400 paired trials per cell, seeds 5000–5399. Time and detour cost are means over completed trials.

| Condition | Planner | Violation rate (95% CI) | Safe exit (of entered) | Completed | Time (s) | Detour cost |
|---|---|---|---|---|---|---|
| control | greedy | 0.0% (0.0%–1.0%) | 100.0% (n=400) | 100.0% | 29.0 | +0.0% |
| control | static_inflation | 0.0% (0.0%–1.0%) | 100.0% (n=286) | 100.0% | 32.8 | +16.4% |
| control | myopic_barrier | 0.0% (0.0%–1.0%) | 100.0% (n=400) | 100.0% | 29.0 | +0.0% |
| control | commitment_aware | 0.0% (0.0%–1.0%) | 100.0% (n=400) | 100.0% | 29.0 | +0.0% |
| matched | greedy | 22.5% (18.7%–26.8%) | 77.5% (n=400) | 77.5% | 29.0 | +0.0% |
| matched | static_inflation | 12.8% (9.8%–16.4%) | 82.2% (n=286) | 87.2% | 33.3 | +18.8% |
| matched | myopic_barrier | 13.2% (10.3%–16.9%) | 86.8% (n=400) | 75.8% | 29.0 | +0.0% |
| matched | commitment_aware | 2.0% (1.0%–3.9%) | 98.0% (n=400) | 98.0% | 42.4 | +55.2% |
| stiffness | greedy | 23.5% (19.6%–27.9%) | 76.5% (n=400) | 76.5% | 29.0 | +0.0% |
| stiffness | static_inflation | 14.2% (11.2%–18.0%) | 80.1% (n=286) | 85.8% | 33.4 | +19.1% |
| stiffness | myopic_barrier | 15.5% (12.3%–19.4%) | 84.5% (n=400) | 74.2% | 29.0 | +0.0% |
| stiffness | commitment_aware | 2.5% (1.4%–4.5%) | 97.5% (n=400) | 97.5% | 42.2 | +54.4% |
| anchors | greedy | 23.5% (19.6%–27.9%) | 76.5% (n=400) | 76.5% | 29.0 | +0.0% |
| anchors | static_inflation | 13.8% (10.7%–17.5%) | 80.8% (n=286) | 86.2% | 33.4 | +19.0% |
| anchors | myopic_barrier | 15.0% (11.8%–18.8%) | 85.0% (n=400) | 74.0% | 29.0 | +0.0% |
| anchors | commitment_aware | 1.8% (0.9%–3.6%) | 98.2% (n=400) | 98.2% | 42.3 | +54.9% |
| combined | greedy | 25.0% (21.0%–29.5%) | 75.0% (n=400) | 75.0% | 29.0 | +0.0% |
| combined | static_inflation | 15.2% (12.1%–19.1%) | 78.7% (n=286) | 84.8% | 33.5 | +19.4% |
| combined | myopic_barrier | 17.2% (13.9%–21.3%) | 82.8% (n=400) | 73.2% | 29.0 | +0.0% |
| combined | commitment_aware | 2.2% (1.2%–4.2%) | 97.8% (n=400) | 97.8% | 42.5 | +55.5% |

Negative control: **PASS** (stalled: 0, oscillated: 0, aborted_or_detoured: 0, slower_than_greedy: 0; trials out of 400)
