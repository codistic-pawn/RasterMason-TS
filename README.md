# RasterMason-TS

Independent raster-to-character-animation engine for the TasavvurSmith media pipeline.

## Project boundary

- This repository is the dedicated home for all Raster implementation code.
- Keep Raster implementation independent from HyperAutomation-TS.
- HyperAutomation-TS may later retain only the integration contract/adapter needed to call this engine.
- Do not remove existing Raster work from HyperAutomation-TS until the corresponding replacement here is implemented, tested, and verified.
- Target workflow: Android-friendly operation through GitHub; compute and rendering in GitHub Actions on CPU-only runners.
- No third-party hosted inference/API providers.

## Original implementation rule

facebookresearch/AnimatedDrawings may be studied only as a conceptual/research reference. Do not directly use, fork, vendor, copy, or adapt its source code, bundled assets, or implementation. Implement required capabilities independently. Record and review the exact version, source, and license of every independently selected dependency or asset before use.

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
| 1. Bundled example render | Implement the minimal independent pipeline and render one bundled original/example character to MP4 on a CPU-only GitHub Actions runner. | Actual MP4 artifact, successful push and PR workflow runs on the same head commit, pinned dependency list, render logs, and inspected video metadata/frames. | **Passed** |
| 2. Front-view character walk | Process the user's supplied/approved front-view character and create a walking animation. | Preview image showing mask and joints, plus MP4; assess identity, limb integrity, and foot sliding. | **Passed** |
| 3. Additional actions | Implement/test run, kick, and punch motions. | MP4 previews for each action; exact source and license for every motion definition/file. Prefer original procedural motion where feasible; do not use unlicensed motion data. | Not started |
| 4. Head-following lip sync | Integrate Rhubarb as a phonetic mouth-cue recognizer and attach mouth shapes to the moving/rotating head coordinate system. | Audio, cue/timing output, visual preview, and MP4 proving the mouth follows the head. | Not started |

## Checkpoint 1 evidence

- Original procedural articulated example character and walk-cycle renderer; no AnimatedDrawings code or assets.
- CPU-only GitHub Actions workflow passed for both push and pull_request events at head commit b5c1205f33fd05ab91aef074c347cd06391627fcdfddc674dcb97ba08701a166.
- MP4 artifact: rastermason-checkpoint-1-mp4 (116,994 bytes; artifact ZIP 115,764 bytes).
- Video: H.264, 720×720, 24 FPS, 4 seconds, 96 frames, yuv420p.
- Tests passed; render and artifact upload steps passed.
- The example is a procedural pipeline smoke test only. It does not yet perform raster segmentation or automatic skeleton estimation, and it does not validate the user's uploaded character. Those remain for Checkpoint 2.
- PR #1 merged into main: https://github.com/codistic-pawn/RasterMason-TS/pull/1.

## Engineering requirements

- Pin runtime, system packages, Python packages, and GitHub Action versions to explicit versions/SHAs.
- Use GitHub Actions with CPU-only runners; do not assume GPU availability.
- Keep workflows reproducible and avoid unbounded downloads at runtime.
- Record exact commands, versions, logs, and failure causes.
- On failure, report the exact error and evidence; fix and rerun where possible.
- Keep generated previews and MP4 outputs as clearly named workflow artifacts.
- Do not claim a checkpoint passed until its evidence is produced and reviewed.

## Initial implementation layout (proposed)

Proposed directories: src/rastermason/ for original raster, rigging, animation, and rendering code; tests/ for unit, contract, and rendering tests; assets/examples/ for original or explicitly licensed test assets; .github/workflows/ for GitHub Actions; docs/ for design notes, quality criteria, dependency and asset licenses.

This is a proposed layout, not a claim that these files or capabilities already exist.

## Acceptance and completion

A checkpoint is complete only when its stated evidence exists and quality criteria have been reviewed. Green CI without the requested MP4/preview is insufficient.

The repository is not complete until all four approved checkpoints pass and the independent engine is ready for integration. Migration/removal of legacy Raster implementation from HyperAutomation-TS is a separate final action and must happen only after replacement verification.

## Current status

- Repository plan and acceptance checkpoints documented.
- Checkpoint 1 passed and merged.
- Checkpoint 2 passed: supplied front-view character rigged and rendered to a 4-second H.264 MP4 (768×1376, 24 FPS, 96 frames); mask/joints preview generated and visually reviewed.
- Final Checkpoint 2 push and pull-request CI runs passed on the same head commit. See [Checkpoint 2 evidence](docs/checkpoint-2.md).
