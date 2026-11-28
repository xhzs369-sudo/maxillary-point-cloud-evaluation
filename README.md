# Maxillary point cloud completion evaluation

This repository supports a technical study of simulated unilateral posterior defects involving three or four missing crowns. It provides the evaluation code, the coordinate update used by the F0 head, the frozen comparison settings, and aggregate results for the 70-scan IOSLandmarks-1k evaluation.

U is the frozen task-adapted AdaPoinTr pipeline. O is the ordinary placement stage. O+F0 adds the learned coordinate refinement after O. The prespecified primary comparison is O+F0 Run 1 against U. Run 2 is the prespecified sensitivity fit. The O replay and the external geometric and standalone neural comparisons are post hoc. Poseidon3D was used for development and method selection.

## What can be reproduced

The scorer and bootstrap can be run on compatible **local** predictions and references. You can also check the reported estimates against the deposited aggregate tables. The same scan contributes four scenes, which are averaged before paired resampling across scans.

The original end-to-end U/O inference and training pipeline, patient or scan keys, case-level predictions or measurements, dental meshes and point clouds, and trained weights and atlas assets are outside this release. Reproducing the historical model outputs or rerunning the published bootstrap from underlying paired measurements requires additional materials. The [archive checksums](docs/archive-checksums.md) identify the frozen source artifacts. For additional access, contact the manuscript's corresponding author. Release depends on the relevant data licenses and applicable institutional permissions. Obtain source data from their original repositories under their own terms.

## Public files

| File | Purpose |
|---|---|
| [evaluate.py](evaluate.py) | Missing-region metrics from normalized clouds and the paired bootstrap from scene-level metric values |
| [refinement.py](refinement.py) | F0 head displacement and protected-point handling from prepared features, frames and parameters |
| [protocol.json](protocol.json) | Cohort and endpoint roles, units, masks, seeds, and scoring settings |
| [external_prespecified.csv](data/external_prespecified.csv) | Primary and sensitivity comparisons, including both defect lengths |
| [external_endpoint_means.csv](data/external_endpoint_means.csv) | Aggregate metrics for the external endpoints |
| [external_placement_attribution.csv](data/external_placement_attribution.csv) | Post hoc U-to-O and O-to-O+F0 comparisons |
| [external_post_hoc.csv](data/external_post_hoc.csv) | Matched post hoc comparator results |
| [surface_deviation_by_tooth.csv](data/surface_deviation_by_tooth.csv) | Aggregate surface deviation by FDI position |
| [Data dictionary and sources](docs/data-dictionary.md) | Units, sign conventions, missing values, and source-data links |

## Run locally

The archived evaluation was checked with Python 3.9.25, NumPy 1.26.4, and SciPy 1.13.1 on Windows. Keep these versions for numerical comparisons. Nearest-neighbor ties can be resolved differently by other SciPy releases, changing tooth assignment and downstream geometry metrics.

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s . -v
python evaluate.py score path/to/local_scene.npz --radius-mm 40
python evaluate.py bootstrap path/to/local_pairs.csv
```

A local scene NPZ contains `prediction` and `reference` (finite XYZ arrays in the same normalized frame), `reference_labels` (one FDI label per reference point), and `missing_fdi` (the three or four masked FDI labels). The scoring code uses reference labels only for evaluation. Supply the measured radius for the specific scene if millimeter outputs are needed. The local paired CSV contains `scan,reference,candidate`; input rows should follow the frozen scene order to obtain identical bootstrap draws. Leave undefined matched values blank. Use `--higher-is-better` for coverage when counting scans improved.

The package includes synthetic unit tests. Scoring parity was also checked against 24 archived scene-method entries. Aggregation and resampling were checked against 72 archived comparisons and strata. These checks used previously recorded outputs.

## Scope

The experiment evaluates simulated defects under a frozen system. Anonymous scan keys and geometric duplicate screening do not establish unique patient identities across collections. The main evidence is scan-level and does not establish performance for clinical restorations.

