# Data dictionary and source data

The deposited CSV files contain aggregated results from the archived IOSLandmarks-1k evaluation. There are no patient, scan, or scene identifiers in these files. Official public sources provide the original scans under their own terms.

- [IOSLandmarks-1k release used for external evaluation](https://doi.org/10.5281/zenodo.17281325).
- [Poseidon3D release used for development](https://doi.org/10.5281/zenodo.15608906).
- [Teeth3DS project data and access instructions for training and development](https://crns-smartvision.github.io/teeth3ds/).
- [AdaPoinTr original work](https://doi.org/10.1109/TPAMI.2023.3309253).
- [Bioengineering data and code guidelines](https://www.mdpi.com/journal/bioengineering/instructions#data-deposit).

## Metric names

| Field | Meaning and unit |
|---|---|
| missing_sym_CD | Mean of the tooth-specific bidirectional unsquared Euclidean Chamfer distances over missing teeth in normalized coordinates |
| forward, reverse | Within-tooth prediction-to-reference and reference-to-prediction distances in normalized coordinates |
| coverage | Fraction of reference surface samples within 0.02 normalized units of the full output, with zero assigned for an empty predicted tooth |
| gap_error | Absolute error of the fifth percentile of distances from first missing crown to its labeled mesial neighbor |
| terminal_center | Error in the centroid of the farthest posterior missing tooth |
| missing_crowns | Number of missing-tooth positions with no assigned output points |
| *_mm | Distance multiplied by the visible-input radius in millimeters for the scene before aggregation |

Each point is assigned the tooth label of its nearest complete reference point. The empty-tooth penalty for each directional Chamfer term is 2.0 in normalized units. Gap and center metrics are undefined when the respective crown has no assigned points.

## Tables and signs

The unit of resampling is the scan. For the normalized missing-region Chamfer distance, every scan contributed four scenes overall and two within each defect length. When geometry metrics are undefined, only matched scenes with both values are eligible for a comparison.

`reference_minus_candidate` is the mean paired difference. A positive difference indicates a lower error for the candidate. For coverage, higher is desirable, so the count of improved scans reverses direction. `relative_reduction_pct` divides the paired difference by the comparator mean. Its interval is the 2.5th and 97.5th percentiles of relative paired bootstrap differences. Blank fields indicate an undefined result, for example a relative change when the comparator mean is zero.

The sequential post hoc table reports both the reduction relative to the comparator in that row and its contribution in percentage points on the common U denominator. The decomposition does not estimate a placement-by-head interaction.

The surface deviation table aggregates by method and FDI position. `tooth_instances` counts scored tooth instances rather than unique people. A mean is taken across tooth instances for the median error, the 95th-percentile error, and the fraction within 1 mm. The 1 mm threshold describes error distributions and does not assert a restorative tolerance.

