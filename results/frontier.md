Proxy backend, 400 trials per condition, seeds 5000-5399. Path cost is the mean
over all trials, relative to the direct route (a breached trial stops early, which lowers it).

### Drift in 5% of procedures

| Method | Violations | Completed | Path cost | Time (s) | Beaten by |
|---|---|---|---|---|---|
| greedy | 1.33% | 98.7% | -0.7% | 28.8 | - |
| commitment_aware | 0.15% | 99.8% | +2.7% | 29.7 | - |
| entry_check_only | 1.33% | 98.7% | -0.7% | 28.8 | - |
| exit_check_only | 0.15% | 99.8% | +2.7% | 29.7 | - |
| padding_2.00mm | 1.29% | 98.7% | +0.8% | 29.1 | - |
| padding_2.50mm | 0.83% | 99.2% | +16.0% | 32.7 | commitment_aware exit_check_only barrier_0.02N barrier_0.05N barrier_0.10N |
| padding_2.75mm | 0.62% | 99.4% | +24.3% | 34.6 | commitment_aware exit_check_only barrier_0.02N |
| padding_3.00mm | 0.46% | 99.5% | +30.5% | 36.0 | commitment_aware exit_check_only |
| padding_3.25mm | 0.36% | 99.6% | +37.9% | 37.8 | commitment_aware exit_check_only |
| padding_3.50mm | 0.20% | 99.8% | +43.2% | 39.0 | commitment_aware exit_check_only |
| padding_3.75mm | 0.05% | 99.9% | +51.6% | 40.9 | - |
| always_detour | 0.00% | 100.0% | +57.5% | 42.3 | - |
| barrier_0.02N | 0.59% | 98.3% | +3.0% | 29.7 | commitment_aware exit_check_only |
| barrier_0.05N | 0.64% | 98.4% | +2.6% | 29.6 | - |
| barrier_0.10N | 0.83% | 98.5% | +1.6% | 29.3 | - |
| barrier_0.15N | 0.94% | 98.6% | +1.0% | 29.2 | - |

### Drift in 10% of procedures

| Method | Violations | Completed | Path cost | Time (s) | Beaten by |
|---|---|---|---|---|---|
| greedy | 2.65% | 97.4% | -1.4% | 28.6 | - |
| commitment_aware | 0.30% | 99.7% | +5.5% | 30.3 | - |
| entry_check_only | 2.65% | 97.4% | -1.4% | 28.6 | - |
| exit_check_only | 0.30% | 99.7% | +5.5% | 30.3 | - |
| padding_2.00mm | 2.58% | 97.4% | +0.1% | 28.9 | - |
| padding_2.50mm | 1.65% | 98.4% | +15.6% | 32.5 | commitment_aware exit_check_only barrier_0.02N barrier_0.05N barrier_0.10N |
| padding_2.75mm | 1.25% | 98.8% | +24.0% | 34.5 | commitment_aware exit_check_only barrier_0.02N |
| padding_3.00mm | 0.92% | 99.1% | +30.3% | 36.0 | commitment_aware exit_check_only |
| padding_3.25mm | 0.72% | 99.3% | +37.8% | 37.7 | commitment_aware exit_check_only |
| padding_3.50mm | 0.40% | 99.6% | +43.1% | 39.0 | commitment_aware exit_check_only |
| padding_3.75mm | 0.10% | 99.9% | +51.6% | 40.9 | - |
| always_detour | 0.00% | 100.0% | +57.5% | 42.3 | - |
| barrier_0.02N | 1.18% | 96.5% | +6.0% | 30.3 | commitment_aware exit_check_only |
| barrier_0.05N | 1.28% | 96.8% | +5.1% | 30.1 | - |
| barrier_0.10N | 1.65% | 97.0% | +3.1% | 29.7 | - |
| barrier_0.15N | 1.88% | 97.2% | +2.0% | 29.4 | - |

### Drift in 25% of procedures

| Method | Violations | Completed | Path cost | Time (s) | Beaten by |
|---|---|---|---|---|---|
| greedy | 6.62% | 93.4% | -3.4% | 28.0 | - |
| commitment_aware | 0.75% | 99.2% | +13.7% | 32.3 | - |
| entry_check_only | 6.62% | 93.4% | -3.4% | 28.0 | - |
| exit_check_only | 0.75% | 99.2% | +13.7% | 32.3 | - |
| padding_2.00mm | 6.44% | 93.6% | -1.9% | 28.4 | - |
| padding_2.50mm | 4.12% | 95.9% | +14.3% | 32.2 | commitment_aware exit_check_only barrier_0.05N barrier_0.10N |
| padding_2.75mm | 3.12% | 96.9% | +23.0% | 34.2 | commitment_aware exit_check_only barrier_0.02N |
| padding_3.00mm | 2.31% | 97.7% | +29.6% | 35.8 | commitment_aware exit_check_only |
| padding_3.25mm | 1.81% | 98.2% | +37.2% | 37.6 | commitment_aware exit_check_only |
| padding_3.50mm | 1.00% | 99.0% | +42.8% | 38.9 | commitment_aware exit_check_only |
| padding_3.75mm | 0.25% | 99.8% | +51.5% | 40.9 | - |
| always_detour | 0.00% | 100.0% | +57.5% | 42.3 | - |
| barrier_0.02N | 2.94% | 91.3% | +15.0% | 32.3 | commitment_aware exit_check_only |
| barrier_0.05N | 3.19% | 91.9% | +12.8% | 31.8 | - |
| barrier_0.10N | 4.12% | 92.6% | +7.8% | 30.6 | - |
| barrier_0.15N | 4.69% | 92.9% | +4.9% | 29.9 | - |

### Drift in 50% of procedures

| Method | Violations | Completed | Path cost | Time (s) | Beaten by |
|---|---|---|---|---|---|
| greedy | 13.25% | 86.8% | -6.8% | 27.0 | - |
| commitment_aware | 1.50% | 98.5% | +27.3% | 35.6 | - |
| entry_check_only | 13.25% | 86.8% | -6.8% | 27.0 | - |
| exit_check_only | 1.50% | 98.5% | +27.3% | 35.6 | - |
| padding_2.00mm | 12.88% | 87.1% | -5.2% | 27.4 | - |
| padding_2.50mm | 8.25% | 91.8% | +12.1% | 31.6 | - |
| padding_2.75mm | 6.25% | 93.8% | +21.4% | 33.8 | - |
| padding_3.00mm | 4.62% | 95.4% | +28.4% | 35.4 | commitment_aware exit_check_only |
| padding_3.25mm | 3.62% | 96.4% | +36.3% | 37.3 | commitment_aware exit_check_only |
| padding_3.50mm | 2.00% | 98.0% | +42.4% | 38.8 | commitment_aware exit_check_only |
| padding_3.75mm | 0.50% | 99.5% | +51.4% | 40.9 | - |
| always_detour | 0.00% | 100.0% | +57.5% | 42.3 | - |
| barrier_0.02N | 5.88% | 82.6% | +30.1% | 35.6 | commitment_aware exit_check_only padding_3.00mm |
| barrier_0.05N | 6.38% | 83.8% | +25.5% | 34.6 | padding_2.75mm |
| barrier_0.10N | 8.25% | 85.1% | +15.7% | 32.3 | padding_2.50mm |
| barrier_0.15N | 9.38% | 85.9% | +9.8% | 30.9 | - |

### Drift in 75% of procedures

| Method | Violations | Completed | Path cost | Time (s) | Beaten by |
|---|---|---|---|---|---|
| greedy | 19.88% | 80.1% | -10.3% | 26.0 | - |
| commitment_aware | 2.25% | 97.8% | +41.0% | 38.9 | - |
| entry_check_only | 19.88% | 80.1% | -10.3% | 26.0 | - |
| exit_check_only | 2.25% | 97.8% | +41.0% | 38.9 | - |
| padding_2.00mm | 19.31% | 80.7% | -8.6% | 26.4 | - |
| padding_2.50mm | 12.38% | 87.6% | +10.0% | 30.9 | - |
| padding_2.75mm | 9.38% | 90.6% | +19.8% | 33.3 | - |
| padding_3.00mm | 6.94% | 93.1% | +27.2% | 35.1 | - |
| padding_3.25mm | 5.44% | 94.6% | +35.3% | 37.0 | - |
| padding_3.50mm | 3.00% | 97.0% | +41.9% | 38.6 | commitment_aware exit_check_only |
| padding_3.75mm | 0.75% | 99.2% | +51.3% | 40.9 | - |
| always_detour | 0.00% | 100.0% | +57.5% | 42.3 | - |
| barrier_0.02N | 8.81% | 73.9% | +45.1% | 38.9 | commitment_aware exit_check_only padding_3.00mm padding_3.25mm padding_3.50mm |
| barrier_0.05N | 9.56% | 75.6% | +38.3% | 37.4 | padding_2.75mm padding_3.00mm padding_3.25mm |
| barrier_0.10N | 12.38% | 77.7% | +23.5% | 33.9 | padding_2.50mm padding_2.75mm |
| barrier_0.15N | 14.06% | 78.8% | +14.7% | 31.8 | padding_2.50mm |

### Drift in 100% of procedures

| Method | Violations | Completed | Path cost | Time (s) | Beaten by |
|---|---|---|---|---|---|
| greedy | 26.50% | 73.5% | -13.7% | 25.0 | - |
| commitment_aware | 3.00% | 97.0% | +54.6% | 42.2 | padding_3.75mm |
| entry_check_only | 26.50% | 73.5% | -13.7% | 25.0 | - |
| exit_check_only | 3.00% | 97.0% | +54.6% | 42.2 | padding_3.75mm |
| padding_2.00mm | 25.75% | 74.2% | -11.9% | 25.5 | - |
| padding_2.50mm | 16.50% | 83.5% | +7.8% | 30.3 | - |
| padding_2.75mm | 12.50% | 87.5% | +18.2% | 32.8 | - |
| padding_3.00mm | 9.25% | 90.8% | +26.0% | 34.7 | - |
| padding_3.25mm | 7.25% | 92.8% | +34.4% | 36.8 | - |
| padding_3.50mm | 4.00% | 96.0% | +41.5% | 38.5 | - |
| padding_3.75mm | 1.00% | 99.0% | +51.2% | 40.8 | - |
| always_detour | 0.00% | 100.0% | +57.5% | 42.3 | - |
| barrier_0.02N | 11.75% | 65.2% | +60.2% | 42.2 | commitment_aware exit_check_only padding_3.00mm padding_3.25mm padding_3.50mm padding_3.75mm always_detour |
| barrier_0.05N | 12.75% | 67.5% | +51.0% | 40.2 | padding_2.75mm padding_3.00mm padding_3.25mm padding_3.50mm |
| barrier_0.10N | 16.50% | 70.2% | +31.3% | 35.5 | padding_2.50mm padding_2.75mm padding_3.00mm |
| barrier_0.15N | 18.75% | 71.8% | +19.6% | 32.8 | padding_2.50mm padding_2.75mm |
