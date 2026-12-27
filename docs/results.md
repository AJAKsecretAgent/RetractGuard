# Results in detail

All planners share the same mission logic, noisy observations, route replanning and deadline.
They never see the true stiffness, anchors or drift. The twin uses its own coarser mesh and
nominal stiffness. The router was tuned on
development seeds 0-399 only, then frozen and tested once on seeds 5000-5399.

Full tables: `../results/isaac/summary.md` and `../results/summary.md` (400 paired trials per cell). With
stiffness and anchors both perturbed and drift in every trial:

| Planner | Violations, Isaac Lab | Violations, proxy | Detour cost, Isaac Lab |
|---|---|---|---|
| greedy | 25.0% | 26.5% | +0.0% |
| myopic_barrier | 17.2% | 18.8% | +0.0% |
| static_inflation (2.5 mm) | 15.2% | 16.5% | +19.4% |
| commitment_aware | 2.2% | 3.0% | +55.5% |

The zero-drift control passes on both: the router matched greedy's time in all 400 trials.

## Against tuned baselines

`../results/frontier.md` tunes the padding and barrier baselines and varies how often drift occurs
(proxy). With drift in 10% of procedures:

| Method | Violations | Path cost |
|---|---|---|
| commitment_aware | 0.30% | +5.5% |
| best barrier setting (0.02 N) | 1.18% | +6.0% |
| padding 3.50 mm | 0.40% | +43.1% |
| padding 3.75 mm | 0.10% | +51.6% |
| always detour | 0.00% | +57.5% |

![Breach rate against extra path length at 10% and 100% drift rates](images/frontier_by_drift_rate.png)

At every drift rate tested up to 75%, no baseline setting was both as safe and as cheap as the
router. Heavy padding is still safer in absolute terms, and with drift in every procedure 3.75 mm
padding beats the router on both measures.

## Ablation: only the exit check matters

The router without its entry check gives identical results, and the entry check alone is identical to
greedy. Trials start before any drift is visible, so there is nothing to see at the mouth. These
experiments support exit-aware retraction, not "delaying commitment".

## Version 1

The first router assumed the shaft stayed fully inserted while withdrawing, fitted drift over 2 s
instead of 1 s, and could re-enter. On the same fresh seeds (proxy, combined) the new router costs
less: +54.6% path over all trials against +72.9% (paired 95% CI of the difference: -24.5 to -12.4
points), with violations of 3.0% against 3.25%. The violation difference is not significant.
Version 1 results (seeds 1000-1199) are in `../results/v1/`.

## Limits

- Some breaches cannot be avoided at this withdrawal speed. On development seeds, a planner that
  knew the future still breached in 2.0% of trials, against 2.5% for the router.
- About 40% of the router's detours (62 of 156) were unnecessary: greedy would have been safe.
- Drift is a smooth linear ramp, which suits the twin's linear extrapolation.
- No MPC or backup-barrier baseline has been tested. The exit check is close to a backup policy.
- Violations barely change between the matched and perturbed conditions, so these perturbation
  ranges are a mild test of model mismatch.
- "Safe exit" is close to the complement of the violation rate among trials that entered.
- Tissue acts on the shaft but the shaft does not push back on the tissue. Drift is imposed as
  displacement, so stiffness changes contact force but not the slab's shape.
- Tissue values and the 0.30 N limit are plausible placeholders, not calibrated to an organ.
