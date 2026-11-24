# Evaluation data: fitness of MR-ART and next datasets

Backlog notes, 2026-11-24. These ideas are not yet changes. Explore them while the first tests
(`add-iqm-quality-score`, `add-community-reference`, `add-mosaic-views`) run.

## MR-ART fitness for the task

MR-ART (OpenNeuro `ds004173`) is the dev dataset. It is narrow in four ways:

- **One artifact family.** Participant motion on instruction, seen as ringing and blur in a 3D
  T1w scan. Each subject has graded scans (`standard`, `headmotion1`, `headmotion2`).
- **One site, scanner and protocol.** Site differences are the known weak point of IQM
  classifiers. The MRIQC classifier lost much of its accuracy on unseen sites.
- **Unrealistic share of bad scans.** About 70 % of scans are `uncertain` or `fail`. A typical
  study has perhaps 5–15 %. The within-study flags and the two-sided outlier score fail here
  (AUC 0.46–0.61), because a bad scan is typical for the study.
- **Large effects.** The best single IQMs separate `pass` from `fail` with AUC 0.99–1.00, and a
  label-free direction-aware score reaches 0.92–0.96. These numbers describe MR-ART, not QC in
  general. `pass` against `uncertain` is harder: 0.73–0.89.

MR-ART has no ghosting, wrap-around, bias field, RF spikes, susceptibility or metal artifacts,
low SNR, cropping, or defacing damage. In MRIQC 24.0.2, its background is zero on 66 of 71
chunk 0 scans, so `fber` is −1 on about half of them and background views show nothing.

Keep MR-ART for development and for motion. Do not draw general conclusions from it alone.

## Simulated artifacts with known ground truth

Apply artifacts to clean scans, so that the artifact type and level are known by construction.
These labels are independent of any rater.

- Tools: TorchIO random transforms (motion simulated in k-space, ghosting, spikes, bias field,
  blur, noise, anisotropy, gamma); MONAI (Gibbs ringing, k-space spikes, Rician noise).
  Wrap-around and cropping need a few lines of code.
- Procedure: take clean scans (for example the MR-ART `standard` scans rated `pass`), apply each
  artifact at 3 levels with fixed seeds, and run MRIQC on the results.
- Tests it enables: does the quality score rise with the artifact level; which artifacts does
  each score or model detect; which views show which artifact.
- Caveats: most simulations act on magnitude images without phase, so motion and ghosting are
  approximations. Models can learn the simulator instead of the artifact.
- Compute: at about 1 min of MRIQC wall time per scan (chunk 0, 4 in parallel), 40 scans × 6
  artifacts × 3 levels = 720 scans, about 12 h of CPU.
- Location: the simulation scripts and MRIQC runs are analysis. They go in a Nipoppy study's
  `code/`, not in this repository.

## Real multi-site data with ratings

- **ABIDE I with the MRIQC ratings** (Esteban et al. 2017): over 1,000 T1w scans from 17 sites,
  rated by experts, with mixed real artifacts. The data behind the MRIQC classifier.
- **Healthy Brain Network with braindr ratings** (Keshavan et al. 2019): crowd-sourced
  `pass`/`fail` ratings of 2D slices. Large, but not whole-volume ratings.
- **ABCD QC ratings**: controlled access.

## Changes these would need

- `report.py` takes `pass`/`uncertain`/`fail` labels. Simulated data needs artifact type and
  level as labels (graded, several types). This is a small addition to the evidence diagnostic
  of `add-iqm-quality-score` section 2, or a change of its own.
- A second dataset needs its own `download.py` source, labels mapping and QC config, as MR-ART
  has.
- Order: simulation after `add-iqm-quality-score` exists, to test the score against artifact
  level before the views change. ABIDE when site generalization becomes the question.

## Decided against

- **Video input** (user, 2026-11-24). Video encoders reduce each frame far below the detail that
  ringing needs (196 tokens per frame for LLaVA-OneVision). In 3D T1w scans motion shows within
  slices, not between them. Reconsider for 4D BOLD.
