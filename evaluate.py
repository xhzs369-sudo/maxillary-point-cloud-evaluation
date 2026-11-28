"""Missing-region scoring and scan-paired bootstrap for completed maxillary point clouds."""

import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree


def score_scene(prediction, reference, reference_labels, missing_fdi, radius_mm=None):
    """Score normalized XYZ clouds. Reference labels are used for evaluation only."""
    prediction = np.asarray(prediction)
    reference = np.asarray(reference)
    labels = np.asarray(reference_labels)
    missing = sorted(int(tooth) for tooth in missing_fdi)
    for name, cloud in (("prediction", prediction), ("reference", reference)):
        if cloud.ndim != 2 or cloud.shape[1] != 3 or not len(cloud) or not np.isfinite(cloud).all():
            raise ValueError(f"{name} must be a nonempty finite N-by-3 array")
    if labels.shape != (len(reference),):
        raise ValueError("reference_labels must contain one FDI label per reference point")
    if len(missing) not in (3, 4) or missing not in ([15, 16, 17], [14, 15, 16, 17],
                                                     [25, 26, 27], [24, 25, 26, 27]):
        raise ValueError("missing_fdi must match one of the four posterior defect masks")

    # Separate the assignment, within-tooth measurements, and full-cloud coverage.
    owners = labels[cKDTree(reference).query(prediction, workers=1)[1]]
    ref_all_distances = cKDTree(prediction).query(reference, workers=1)[0]
    by_tooth = {}
    for fdi in missing:
        target = reference[labels == fdi]
        if not len(target):
            raise ValueError(f"reference has no samples for FDI {fdi}")
        predicted = prediction[owners == fdi]
        if len(predicted):
            forward = cKDTree(target).query(predicted, workers=1)[0].mean()
            reverse = cKDTree(predicted).query(target, workers=1)[0].mean()
            coverage = (ref_all_distances[labels == fdi] <= 0.02).mean()
            center = np.linalg.norm(
                predicted.mean(axis=0, dtype=float) - target.mean(axis=0, dtype=float)
            )
        else:
            forward = reverse = 2.0
            coverage = 0.0
            center = None
        by_tooth[fdi] = (float(forward), float(reverse), float(coverage), center, len(predicted))

    first = missing[0]
    mesial_reference = reference[labels == first - 1]
    if not len(mesial_reference):
        raise ValueError(f"reference has no samples for mesial neighbor FDI {first - 1}")
    if by_tooth[first][-1]:
        neighbor = cKDTree(mesial_reference)
        predicted_gap = np.quantile(neighbor.query(prediction[owners == first])[0], 0.05)
        reference_gap = np.quantile(neighbor.query(reference[labels == first])[0], 0.05)
        gap_error = float(abs(predicted_gap - reference_gap))
    else:
        gap_error = None

    forward, reverse, coverage = np.asarray([v[:3] for v in by_tooth.values()]).mean(axis=0)
    center = by_tooth[missing[-1]][3]
    answer = dict(missing_sym_CD=float((forward + reverse) / 2),
                  forward=float(forward), reverse=float(reverse), coverage=float(coverage),
                  gap_error=gap_error, terminal_center=float(center) if center is not None else None,
                  missing_crowns=sum(not v[-1] for v in by_tooth.values()))
    if radius_mm is not None:
        r = float(radius_mm)
        if not np.isfinite(r) or r <= 0:
            raise ValueError("radius_mm must be positive and finite")
        for key in ("missing_sym_CD", "forward", "reverse", "gap_error", "terminal_center"):
            value = answer[key]
            answer[f"{key}_mm"] = value * r if value is not None else None
    return answer


def paired_bootstrap(rows, seed=20261126, replicates=10_000, higher_is_better=False):
    """Average matched scenes within each scan and resample matched scans."""
    scans = defaultdict(list)
    for scan, reference, candidate in rows:
        if reference is None or candidate is None:
            continue
        if not np.isfinite((reference, candidate)).all():
            raise ValueError("paired measurements must be finite")
        scans[scan].append((reference, candidate))
    if not scans or replicates < 1:
        raise ValueError("provide at least one usable paired scan and one resample")
    x, y = np.asarray([np.mean(v, axis=0) for v in scans.values()]).T
    difference = x - y
    draws = np.random.default_rng(seed).integers(len(x), size=(replicates, len(x)))
    draw_delta = difference[draws].mean(axis=1)
    draw_ref = x[draws].mean(axis=1)
    q = (0.025, 0.975)

    return dict(
        reference=float(x.mean()), candidate=float(y.mean()), scans=len(scans),
        scenes=sum(map(len, scans.values())),
        baseline_minus_candidate=float(difference.mean()),
        difference_ci=np.quantile(draw_delta, q).tolist(),
        relative_reduction_pct=float(100 * difference.mean() / x.mean()) if x.mean() > 0 else None,
        relative_ci_pct=np.quantile(100 * draw_delta / draw_ref, q).tolist() if np.all(draw_ref > 0) else None,
        improved_scans=int(np.sum(difference < 0 if higher_is_better else difference > 0)),
    )


def _value(raw):
    return float(raw) if raw.strip() else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    score = commands.add_parser("score", help="Score one scene from a local NPZ")
    score.add_argument("scene", type=Path)
    score.add_argument("--radius-mm", type=float)
    boot = commands.add_parser("bootstrap", help="Summarize a local paired scene CSV")
    boot.add_argument("pairs", type=Path)
    boot.add_argument("--higher-is-better", action="store_true")
    args = parser.parse_args()
    if args.command == "score":
        with np.load(args.scene, allow_pickle=False) as arrays:
            result = score_scene(arrays["prediction"], arrays["reference"], arrays["reference_labels"],
                                 arrays["missing_fdi"], args.radius_mm)
    else:
        with args.pairs.open(newline="", encoding="utf-8-sig") as stream:
            required = ("scan", "reference", "candidate")
            reader = csv.DictReader(stream)
            if not set(required).issubset(reader.fieldnames or ()):
                raise ValueError("paired CSV must contain scan, reference, candidate")
            result = paired_bootstrap(
                ((row["scan"], _value(row["reference"]), _value(row["candidate"])) for row in reader),
                higher_is_better=args.higher_is_better,
            )
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

