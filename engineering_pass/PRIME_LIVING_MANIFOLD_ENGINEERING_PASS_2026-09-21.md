# Prime + Living-Manifold Engineering Pass — 2026-09-21

## Executive result

The Living-Manifold material is useful, but not as a new scalar Prime selector. The cleanest integration is a **structural context / regime layer** feeding Prime's calibration and warmup planner. It should not be added to the predictive-gain, CMI, or G* score by weighted voting.

The uploaded ledger defines the Living-Manifold as a measured sigma-surface with a GF(2) cliff and a line-graph/treewidth ridge; it also explicitly retires several earlier narrative/observer claims. The current experiment therefore treats those quantities as **structural metadata**, not as sensor-domain hardness labels.

## Source-grounded constraints

The ledger records T2 (GF(2) cliff), T6/T7 (constraint graph = line graph and width upper bound), T10/T11 (trees/cycles), and the open lower half of C1. It also says the manifold should continue through C1, lifting, and asymptotic scaling, with RGT exact, Brigade transition monitoring, and Novelty topology as the geometric probe. It explicitly retires pain and phi-as-signal as hardness mechanisms.

## Tests run

### 1. Synthetic predictive-contract falsification

20 seeds/world, n=1800. Compared cross-fitted Ridge predictive gain against a small manifold-inspired structural descriptor. The structural descriptor was deliberately kept target-free.

| world | predictive gain mean | predictive gain SD | manifold descriptor mean | descriptor SD |
|---|---:|---:|---:|---:|
| redundant | -0.000014 | 0.000020 | 0.000002 | 0.000028 |
| complement | 0.640590 | 0.024606 | 0.000064 | 0.000642 |
| nonlinear | 0.034043 | 0.019542 | 0.000067 | 0.000431 |
| noise | -0.000015 | 0.000021 | -0.000142 | 0.000422 |
| cliff-style complement | 1.010166 | 0.038010 | 0.000099 | 0.000655 |

**Result:** the manifold descriptor does not reproduce the predictive contract. This is expected and is evidence against adding it as a score term. The predictive signal remains target-authorized information, while the Living-Manifold quantities are structural metadata.

### 2. Real MHEALTH structural-context extraction

Raw MHEALTH subjects 2 and 9 were used. Windows: 128 samples, stride 64; non-null activity rows; eight physical families. The family-level predictive gains were recomputed with cross-fitted Ridge.

**S2:** 554 windows, 12 activity classes. Gains:
- ankle_acc 0.135554
- ankle_gyr 0.103856
- chest_acc 0.056518
- arm_gyr 0.047256
- ecg 0.027095
- arm_mag 0.004422
- ankle_mag 0.003035
- arm_acc -0.021848

**S9:** 535 windows, 12 activity classes. Gains:
- ankle_gyr 0.066843
- ecg 0.049084
- chest_acc 0.031742
- arm_mag 0.013409
- ankle_acc 0.005538
- ankle_mag 0.002838
- arm_gyr -0.005103
- arm_acc -0.015485

The extracted target-free structural context had three PCA coordinates. Explained-variance scaling is not interpreted as a hardness score.

### 3. Prime/Colony warmup allocation ablation with manifold-guided coverage

A controlled MHEALTH-derived anomaly fixture was used. Colony retained the complete 46-dimensional engineered observation space. Prime/manifold was allowed to influence only which 200 warmup windows were used to fit Colony's calibration covariance. Evaluation anomalies were injected after warmup and were not exposed to the allocator.

10 seeds per mode.

| subject | warmup mode | ROC-AUC mean | ROC-AUC SD | PR-AUC mean | PR-AUC SD |
|---|---|---:|---:|---:|---:|
| S2 | random | 0.74391 | 0.05102 | 0.37754 | 0.08005 |
| S2 | manifold-guided | 0.74128 | 0.04864 | 0.37640 | 0.07876 |
| S2 | sequential | 0.73307 | 0.04718 | 0.37233 | 0.07928 |
| S9 | random | 0.75276 | 0.04318 | 0.53006 | 0.07733 |
| S9 | manifold-guided | 0.75758 | 0.04062 | 0.53677 | 0.06668 |
| S9 | sequential | 0.67202 | 0.04953 | 0.32313 | 0.07760 |

**Interpretation:** manifold-guided warmup was essentially neutral on S2 and modestly favorable on S9 in this fixture. It is not a universal improvement and is nowhere near sufficient to justify changing the detector contract. The correct claim is that a structural manifold can be tested as a **warmup-design prior**.

## What this says about the Prime triangle

The three quantities should remain separate:

1. **Conditional predictive gain / CMI** — target-authorized Contract P information.
2. **G*** — local differential geometry / redundancy diagnostic; not a universal selector.
3. **Living-Manifold** — higher-level structural context describing the regime/topology of the observation or candidate system.

The Living-Manifold can condition *where and how Prime measures*, but should not be algebraically added to the other two as another vote.

## Proposed Prime v1.16 interface

```text
RAW
  -> schema/family compiler
  -> Living-Manifold context compiler
       |-- regime / structural coordinates
       |-- graph/topology descriptors
       |-- rank / conditioning context
       |-- structural-transition flags
       v
  -> Contract G and/or authorized Contract P
  -> shared candidate-null matrix
  -> empirical max-null calibration
  -> PrimeCalibrationArtifact
       |-- family graph
       |-- redundancy/complement graph
       |-- locality diagnostics
       |-- Living-Manifold context
       |-- uncertainty / stability
       |-- WarmupAllocationPlan
       |-- WitnessSpec[]
  -> Colony retains COMPLETE observation space
  -> Colony-owned calibration
  -> independent Brigade / Pain / Novelty witnesses
  -> persistence / quorum
  -> decision / immutable audit
```

### Hard boundary

Prime may feed Colony:
- structural context;
- regime candidates;
- warmup allocation;
- redundancy/complement relations;
- locality and conditioning diagnostics;
- witness specifications;
- provenance and hashes.

Prime must not feed Colony:
- anomaly labels;
- evaluation statistics;
- test-derived thresholds;
- a ready-made anomaly score;
- a feature gate that removes raw families;
- final quorum/persistence.

## Engineering adaptations from the Living-Manifold stack

**RGT:** use for exact structural certificates and regression tests where applicable.

**Brigade:** independent transition/population-health witness. Prime may nominate relations; Brigade calibrates itself.

**Novelty:** topology/representation witness; do not make it the definition of Prime geometry.

**Pain/RMSC:** temporal regime-change witness, independently calibrated.

**Guild/Karma:** immutable ledger of source/schema/protocol/selector/null/artifact hashes.

**Colony:** full observation space, independent calibration, thresholding, persistence, quorum, audit.

## Engineering conclusion

The Living-Manifold is worth adding, but **as a compiler/context layer, not a score**.

The experiment did not find evidence that the Living-Manifold should replace or dominate Contract P, Contract G, or Colony. It did find a viable narrow role: manifold-guided warmup coverage can be executed without contaminating evaluation and can modestly alter calibration behavior.

The next implementation should therefore add:

- `LivingManifoldContext`;
- `StructuralRegime`;
- `ManifoldTransitionWitness`;
- `WarmupAllocationPlan.manifold_policy`;
- `PrimeCalibrationArtifact.manifold_context_hash`;
- held-out stability and calibration-error gates;
- an explicit `manifold_is_context_only=True` contract invariant.

No production promotion follows from this pass alone.

## Reproducibility

Seed: `20260921`.
Raw MHEALTH files were hashed during execution and included in the JSON result artifact.

Result JSON: `prime_living_manifold_results.json`.
Benchmark source: `prime_living_manifold_benchmark.py`.
