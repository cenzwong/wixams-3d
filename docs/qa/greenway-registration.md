# Greenway registration cross-check

The joint sheet and the individual developer sheets share visible linework.
A gradient-patch comparison found 123 high-correlation matches. A spatial
holdout of 41 matches reduced key-sheet disagreement from 2.04 m to 0.79 m
with a candidate similarity transform.

The original independent ground controls disagree with that candidate.
Their RMSE rises from 2.16 m to 4.25 m. The candidate was rejected and
published geometry remains unchanged. The key sheets are not survey truth.
Resolve the conflicting controls with independently identifiable ground
landmarks before changing the joint transform.

Run `python scripts/qa_greenway_registration.py` from the repository root.
The optional audit requires NumPy, SciPy and Pillow. The recorded output is
[greenway-registration.json](greenway-registration.json).
