# Revision experiments | v1.2.0

All additional analyses are exploratory. The original code and summary tables remain available at tag v1.0.0. These bundles supplement them; they do not contain the complete historical event archive or the NetLogo distribution.

| Bundle | Contents |
|---|---|
| S2.zip | Public single-aircraft data, extraction, timing models and synthetic replay evidence. Read [data credit, license and provenance](ATTRIBUTION.md) before reuse. |
| S2-timing.zip | Timing sensitivity scripts, four result tables and pair records for S2 Tables A4–A5. Uses inputs in S2.zip. |
| S3.zip | Small-instance exact references, solutions and independent checks. |
| S4.zip | Common-budget search, archived starting inputs, run records, audit and comparisons. |
| S5.zip | Frozen designs, scheduling code, calibration, analysis, resampling and references. |
| S5-single_merge.zip, S5-layered20.zip, S5-layered40.zip | Baseline records and checks for 160, 100 and 100 scenarios, respectively. |
| S5-sensitivity.zip | Parameter, nominal threshold and perturbed replay records. |

## Verify and extract

Run from the repository root at **v1.2.0**. Use a short path on Windows. The target directory must not exist. Extraction checks all nine ZIP hashes and each internal manifest. Use a new directory for each independent verification: analyses write into the extracted working copy. Run Python without `-O` or `PYTHONOPTIMIZE`.

```sh
python -B -X utf8 revision/verify.py extract ../uav-check
```

In a dedicated Python 3.12 environment for S2:

```sh
python -m pip install -r ../uav-check/S2/requirements.txt
python -B -X utf8 revision/verify.py S2 ../uav-check
python -B -X utf8 revision/verify.py timing ../uav-check
```

In a separate Python 3.13 environment for S3–S5:

```sh
python -m pip install -r revision/requirements-analysis.txt
python -B -X utf8 revision/verify.py estimates ../uav-check
python -B -X utf8 revision/verify.py S3 ../uav-check
python -B -X utf8 revision/verify.py S4 ../uav-check
python -B -X utf8 revision/verify.py S5 ../uav-check
python -B -X utf8 revision/verify.py solve ../uav-check single_merge_370000_uniform_6000 layered20_371012_length_120 layered40_372019_length_120
```

## What a pass means

- S2 re-extracts 364 segment observations, checks 488 predictions and timing discretization, and rebuilds 60 summary and 2,400 scenario rows from saved replay records. It does not rerun every continuous trajectory.
- `timing` reruns 6,400 synthetic replays (80 merge batches, 10 paired draws, two schedules and four timing models) with four workers. It compares four tables and the 1,913 decompressed pair records. The 1,600 baseline replays overlap the original analysis.
- `estimates` checks selected reported values against the supplied S3–S5 records, including the two-flight example, stopping limits, matched search budgets, parameter sensitivity and first differences between T and ALL. It does not rerun solvers.
- S3 audits saved exact solutions and objective values, including 75 optimal records, and compares three regenerated tables. This is not a new proof of optimality by a second solver.
- S4 checks the 2,800 saved runs and reproduces the summary, paired and stopping tables. Wall-clock outcomes are machine dependent. Use the supplied inputs, not the historical extraction script that references the original project.
- S5 rebuilds eight tables including 2,160 baseline plans and 88,166 interval rows from saved records and the paired resampling design (10,000 draws). Floating-point table checks use relative tolerance 1e-10 and absolute tolerance 1e-8. The analysis uses the supplied calibration; for fresh calibration, place copies of `S2/results/gates.csv` and `S2/raw/flights.zip` under `S5/step38_flight_validation_20261216/` with the same `results/` and `raw/` subpaths.
- `solve` independently constructs the start and reruns the protected and unprotected branches for the named S5 cases, checking start and final signatures and weighted delay. Supply other case identifiers to change the sample. The historical batch launchers retain their original environment checks; use `verify.py` for these portable checks. The default without identifiers checks one case.

The scripts report errors by nonzero exit status. The separate original-study checks are documented in the [root README](../README.md). Public flight observations inform timing stress tests only; the multi-aircraft schedules are synthetic.
