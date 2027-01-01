# RasterMason-TS

Independent raster-to-character-animation engine for the TasavvurSmith media pipeline.

## Project boundary

- This repository is the dedicated home for all Raster implementation code.
- Keep Raster implementation independent from `HyperAutomation-TS`.
- `HyperAutomation-TS` may later retain only the integration contract/adapter needed to call this engine.
- Do not remove existing Raster work from `HyperAutomation-TS` until the corresponding replacement here is implemented, tested, and verified.
- Target workflow: Android-friendly operation through GitHub; compute and rendering in GitHub Actions on CPU-only runners.
- No third-party hosted inference/API providers.

## Original implementation rule

`facebookresearch/AnimatedDrawings` may be studied only as a conceptual/research reference. Do not directly use, fork, vendor, copy, or adapt its source code, bundled assets, or implementation. Implement required capabilities independently. Record and review the exact version, source, and license of every independently selected dependency or asset before use.

## Goals and quality requirements

Build an original pipeline that prepares a character image, represents its articulated structure, animates it, and renders a real MP4. Camera pans or slideshow effects do not count as character animation.

- No visibly torn or detached limbs.
- Face, clothing, and character identity remain recognisable.
- Feet should not show obvious sliding during locomotion.
- Preview artifacts must show the character mask and joint/skeleton placement.
- A successful build alone is not acceptance; deliver and inspect the actual MP4.

## Approved checkpoints

Work sequentially. Before each checkpoint, list required inputs and assumptions. Wait for the user's approval before starting that checkpoint. Do not silently skip a failed checkpoint.

| Checkpoint | Scope | Required evidence | Status |
|---|---|---|---|
| 1. Bundled example render | Implement the minimal independent pipeline and render one bundled original/example character to MP4 on a CPU-only GitHub Actions runner. | Actual MP4 artifact, workflow run, pinned dependency list, render logs. | Not started |
| 2. Front-view character walk | Process the user's supplied/approved front-view character and create a walking animation. | Preview image showing mask and joints, plus MP4; assess identity, limb integrity, and foot sliding. | Waiting for checkpoint 1 |
| 3. Additional actions | Implement/test run, kick, and punch motions. | MP4 previews for each action; exact source and license for every motion definition/file. Prefer original procedural motion where feasible; do not use unlicensed motion data. | Not started |
| 4. Head-following lip sync | Integrate Rhubarb as a phonetic mouth-cue recognizer and attach mouth shapes to the moving/rotating head coordinate system. | Audio, cue/timing output, visual preview, and MP4 proving the mouth follows the head. | Not started |

## Engineering requirements

- Pin runtime, system packages, Python packages, and GitHub Action versions to explicit versions/SHAs.
- Use GitHub Actions with CPU-only runners; do not assume GPU availability.
- Keep workflows reproducible and avoid unbounded downloads at runtime.
- Record exact commands, versions, logs, and failure causes.
- On failure, report the exact error and evidence; fix and rerun where possible.
- Keep generated previews and MP4 outputs as clearly named workflow artifacts.
- Do not claim a checkpoint passed until its evidence is produced and reviewed.

## Initial implementation layout (proposed)

```text
src/rastermason/       Original raster, rigging, animation, and rendering code
tests/                 Unit, contract, and rendering tests
assets/examples/       Original or explicitly licensed test assets
.github/workflows/     GitHub Actions workflow definitions
docs/                  Design notes, quality criteria, dependency and asset licenses
```

This is a proposed layout, not a claim that these files or capabilities already exist.

## Acceptance and completion

A checkpoint is complete only when its stated evidence exists and quality criteria have been reviewed. Green CI without the requested MP4/preview is insufficient.

The repository is not complete until all four approved checkpoints pass and the independent engine is ready for integration. Migration/removal of legacy Raster implementation from `HyperAutomation-TS` is a separate final action and must happen only after replacement verification.

## Current status

- Repository plan and acceptance checkpoints documented.
- No animation implementation or MP4 renderer is claimed to exist yet.
- Checkpoint 1 is the next implementation target.
