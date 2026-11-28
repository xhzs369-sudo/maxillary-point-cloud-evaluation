# Reproducibility Record

The files listed below document the prespecified comparison and prediction freeze. The SHA-256 values identify the archived artifacts. Times are the local archive file modification times in UTC.

| Archived record | SHA-256 | Archive time (UTC) |
|---|---|---|
| Analysis protocol | 492543a831366c12a6aef1c651f37a5069dae39857c939bdded2e279cc6b4f58 | 2026-11-28T07:23:41+00:00 |
| Prediction hash manifest | 63f1553936da061ee4ee6f8572d8e2fefc93bbdea51c5a667c1242bccef187b3 | 2026-11-28T07:27:42+00:00 |
| Scoring result | 0105c2adc5b840434920a3a9aa784062347bca90bb3ecbed8405396362cc43c0 | 2026-11-28T07:28:47+00:00 |

The comparison used 70 distinct archive keys and four scenes per scan. The manifests are retained in the local research archive pending author review of release terms. The records document the order of the protocol and evaluation. Cross-collection patient linkage remains unavailable.

## Archived source entry points

The frozen protocol records the exact checkpoint and artifact hashes. The entries below identify the archived implementation and are provided for author and reviewer verification pending an approved release.

| Role | Recorded source | SHA-256 |
|---|---|---|
| IOSLandmarks-1k visible-input construction | prepare_ios.py | ffe58dcb0cbc53746c763e890b5075f83eae9f195b911a79051ef8725078d2e0 |
| IOSLandmarks-1k fixed inference entry point (U and O + F0) | run_ios.py | a8946d44d1b0ea8d7c020484b1e00c7db7de6165d9e1fea294857590ff72a6c4 |
| Original side-specific AdaPoinTr front end | native_ext.py | 0c705eaf61c31ad8ad974f1698577715651ee6f5e44095f8b2f0ef1d0c235316 |
| Further fixed geometric assembly and refinement in U | upper_chain.py | efa967170b7d9b58065134f0a7d7373a4306e0f30681fc60a0a462f535d26516 |
| Fixed placement replay | first_module.py | 8904094b3f1a1b5dd69e1601ffc005710a41bea937797109d14920fed2046659 |
| Placement head training and matched controls | trial.py | 938df1894f37c03a54b7d37ca5fd9449f0058fb6374d91f3a89ab2f8cd7bd93f |
| Coordinate head features and tooth-balanced training loss | run.py | ec390e6562433433d2744ecfd6cd2a08f72c31a99218e0c47e30efde2c689b70 |
| Scoring and scan-paired resampling | score_ios.py | 2565cf06d5d233cf8d1d4769eba4e1ae2414c045ce691f1abb85d229e5c88780 |
| Proximal spacing and crown center metrics | geometry.py | 50ce0af2f91d3c6fcdfbb9b65588d821c51433ef9cad6cfad64751da40919970 |
