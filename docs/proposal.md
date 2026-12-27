# Reversibility-Preserving, Commitment-Aware Surgical Routing

*Backed by a Secondary Isaac Lab Soft-Tissue Digital Twin — Deliberately Lightweight Framework*

> **Design Constraint (Intentional Simplicity):** Technical complexity is deliberately capped to protect a clean, auditable narrative: **one routing rule**, **one secondary drift/margin estimator**, **one irreversible failure event**, and a **fixed surgical manipulator**. Anything that does not sharpen the core comparison is excluded.

## 1. Core Thesis & Motivation

A surgical manipulator navigating deformable soft tissue should not merely minimize path length or pad obstacles with static clearance margins. Instead, it should explicitly protect **exit feasibility**—verifying whether a safe retraction or abort path remains open without breaching force or strain limits—and delay irreversible commitments until local drift and margin bounds warrant them.

The project uses a **secondary soft-tissue digital twin** strictly to supply two horizon-level numbers to the router:
1. A predicted local displacement drift bound.
2. The remaining margin to a single irreversible failure threshold.

## 2. Brief Literature Review & Positioning

Sampling- and model-based motion planners for flexible and interventional instruments—spanning RRT/PRM variants, Markov decision formulations, and real-time finite-element replanners—have historically framed safety as forward collision avoidance or target-reach probability (Wang et al., 2022; IEEE TIM, 2024). While recent work highlights evaluating monitoring and reaction latency directly against a task’s *reversibility window* (Preprints.org, 2026), deformable-tissue planners rarely treat retractability as an explicit routing constraint.

On the simulation side, GPU-accelerated platforms such as NVIDIA Isaac Sim and Isaac Lab have rapidly lowered the barrier to reproducible, vectorized surgical robotics environments—including *ORBIT-Surgical* and *SUFIA* (arXiv, 2026). However, benchmarking studies caution that rigid-soft body interactions and deformable solver stability require strict validation against contact and discretization artifacts (NSF PAR, 2025). This proposal leverages Isaac Lab’s `DeformableObject` infrastructure for parallel rollouts while enforcing an asymmetric evaluation oracle (perturbed stiffness and boundary constraints) to avoid inverse-crime circularity.

## 3. Minimal System Architecture

| Component | Role in Framework | Scope & Simplicity Boundary |
| :--- | :--- | :--- |
| **Commitment-Aware Router** (Primary) | Online trajectory & corridor selection | Evaluates a single retract-feasibility check before advancing across a commitment boundary; delays entry if predicted drift threatens safe exit. |
| **Soft-Tissue Twin** (Secondary) | Compact drift & margin estimator | Feeds only two scalar bounds per horizon (local displacement drift bound and margin to the irreversible threshold). No multi-organ coupled physiology. |
| **Isaac Lab Harness** (Eval & Visuals) | GPU-batched rollouts & figure generation | Uses `DeformableObject` + `InteractiveScene` with perturbed stiffness/boundary sweeps; exports keyframe meshes for clean offline scalar-overlay renders. |
| **Fixed Manipulator** | Standardized clinical-utility testbench | One standard articulated/RCM arm kept identical across all baselines—no mechanism co-design rabbit hole. |

## 4. Experimental Protocol, Baselines & Venue Framing

- **Required Baselines (Same Fixed Manipulator & Seeds):**
  1. *Shortest-path / greedy* planner (ignores commitment).
  2. *Fixed-radius inflation* planner (static obstacle padding, no state-dependent retract check).
  3. *Myopic reactive force/barrier* controller (no horizon awareness of traps).
- **Negative Control:** Zero-fault / nominal-tissue runs confirming the commitment-aware router does not stall, oscillate, or induce unnecessary detours when no drift is injected.
- **Metrics:** Irreversible-event violation rate (single pre-defined force/strain/no-go breach), safe retraction/abort success rate, procedure completion time, and detour cost under asymmetric oracle perturbations.
- **Venue Strategy:** Defer final venue selection until the locked ablation tables indicate whether the strongest empirical claim is *control/routing performance* (robotics venues) or *safety-margin verification* (biomedical/clinical-engineering venues).

## References

1. Review of research on path planning and control methods of flexible steerable needles. *Int. J. Med. Robotics / Taylor & Francis* (2022). Surveys numerical, RRT/PRM, and FEM-based planning bottlenecks in deformable soft tissue.
2. Variable Curvature Path Planning for Robot-Assisted Flexible Needle Insertion Based on Improved Bi-RRT Algorithm. *IEEE Trans. Instrumentation and Measurement*, 73:1–14 (2024). Demonstrates improved Bi-RRT and dynamic FEM replanning within soft tissue.
3. Medical Embodied Artificial Intelligence in Healthcare Delivery. *Preprints.org* (2026). Highlights evaluating monitoring and reaction latency directly against the reversibility window of surgical tasks.
4. NVIDIA Isaac Sim: Enabling Scalable, GPU-Accelerated Simulation. *arXiv* (2026). Reviews surgical robotics environments built on Isaac Sim/Lab (e.g., ORBIT-Surgical, SUFIA) and digital-twin integration.
5. Surgical Robotics Environment in NVIDIA Isaac Sim for Robot-Assisted Suturing. *NSF Public Access Repository* (2025). Documents deformable body vs. particle modeling performance and rigid-soft interaction caveats.