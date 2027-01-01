# RasterMason-TS

Independent 2D character-animation engine for the TasavvurSmith media pipeline. It consumes approved character artwork from PhotoMason-TS and supplies animated character-frame sequences to VideoMason-TS.

## Project boundary

- This repository is the dedicated home for all Raster implementation code.
- Keep Raster implementation independent from HyperAutomation-TS.
- HyperAutomation-TS may later retain only the integration contract/adapter needed to call this engine.
- Do not remove existing Raster work from HyperAutomation-TS until the corresponding replacement here is implemented, tested, and verified.
- Target workflow: Android-friendly operation through GitHub; compute and rendering in GitHub Actions on CPU-only runners.
- No third-party hosted inference/API providers.

## Original implementation rule

facebookresearch/AnimatedDrawings may be studied only as a conceptual/research reference. Do not directly use, fork, vendor, copy, or adapt its source code, bundled assets, or implementation. Implement required capabilities independently. Record and review the exact version, source, and license of every independently selected dependency or asset before use.

## Animation direction: digital flipbook

The selected direction is frame-based 2D character animation, following the principles of traditional hand-drawn/flipbook animation.

The engine should not depend on rotating large, rigid image cutouts as its primary animation method. Instead, it should construct a sequence of deliberate poses and produce the small visual changes between them:

1. **Character preparation:** preserve the supplied drawing, identify its silhouette and important anatomical landmarks, and prepare the image for controlled animation.
2. **Key poses:** define the important poses for an action (for example, contact, down, passing, and up in a walk cycle).
3. **In-between frames:** generate or construct the intermediate drawings between key poses. A 2D mesh/deformation system may assist with controlled local movement and consistency, but it must not force the entire character to behave like rigid cutout pieces.
4. **Frame-by-frame review:** inspect the resulting sequence for anatomy, shape continuity, drawing consistency, and unwanted gaps or distortions. Correct bad frames before rendering.
5. **Sequence rendering:** assemble the approved frames into a real MP4 at the requested frame rate and resolution.

The intended result is closer to a digitally produced flipbook than a slideshow or a simple cutout puppet. Mesh deformation is a possible supporting technique, not a substitute for correct poses and frame-level quality control. The exact implementation method remains subject to prototype evidence.

## Goals and quality requirements

- Natural joint articulation, especially visible knee and elbow bending where the action requires it.
- No visibly torn, detached, or missing parts during movement.
- No unwanted gaps between connected body regions.
- Face, clothing, proportions, and character identity remain recognisable throughout the sequence.
- Feet should not show obvious sliding during locomotion.
- Motion should read as continuous frame-by-frame animation, not a static image with small rigid-part rotations.
- Preview artifacts should make key poses, intermediate frames, and any mesh/landmark guidance inspectable.
- A successful build alone is not acceptance; deliver and inspect the actual MP4 and representative frames.

## Approved checkpoints

Work sequentially. Before each checkpoint, list required inputs and assumptions. Wait for the user's approval before starting that checkpoint. Do not silently skip a failed checkpoint.

| Checkpoint | Scope | Required evidence | Status |
|---|---|---|---|
| 1. Bundled example render | Implement the minimal independent pipeline and render one bundled original/example character to MP4 on a CPU-only GitHub Actions runner. | Actual MP4 artifact, successful push and PR workflow runs on the same head commit, pinned dependency list, render logs, and inspected video metadata/frames. | **Passed** |
| 2. Frame-based front-view character animation | Rework the supplied front-view character animation using the digital-flipbook direction: key poses, in-between frames, and frame-by-frame quality review. Mesh/deformation may assist where useful, but rigid cutout rotation is not the primary method. | Key-pose sheet, in-between/frame-sequence preview, mask/landmark or mesh diagnostic where relevant, and an actual MP4. Review knee/elbow articulation, connected contours, gaps, identity consistency, and foot contact. | **Rework required — previous cutout attempt rejected** |
| 3. Additional actions | Implement/test run, kick, and punch motions using the accepted frame-based animation foundation. | MP4 previews for each action; exact source and license for every motion definition/file. Prefer original motion definitions; do not use unlicensed motion data. | Not started |
| 4. Head-following lip sync | Integrate Rhubarb as a phonetic mouth-cue recognizer and attach mouth shapes to the moving/rotating head coordinate system. | Audio, cue/timing output, visual preview, and MP4 proving the mouth follows the head. | Not started |

## Checkpoint 1 evidence

- Original procedural articulated example character and walk-cycle renderer; no AnimatedDrawings code or assets.
- CPU-only GitHub Actions workflow passed for both push and pull_request events at head commit `b5c1205f33fdcd674dcb97ba08701a166`.
- MP4 artifact: `rastermason-checkpoint-1-mp4` (116,994 bytes; artifact ZIP 115,764 bytes).
- Video: H.264, 720×720, 24 FPS, 4 seconds, 96 frames, yuv420p.
- Tests passed; render and artifact upload steps passed.
- The example is a procedural pipeline smoke test only. It does not perform raster segmentation or automatic skeleton estimation, and it does not validate the user's uploaded character.
- PR #1 merged into main: https://github.com/codistic-pawn/RasterMason-TS/pull/1.

## Checkpoint 2 review history

The first front-view walk implementation used rigid image cutouts. Although its CI and MP4 rendering completed, the resulting animation was visually inadequate: the legs moved too rigidly, knee articulation was missing, and movement exposed gaps between separated regions. The user rejected this result. Its earlier “passed” status was incorrect and is superseded.

Do not treat the earlier Checkpoint 2 MP4, preview, CI result, or documentation as accepted evidence. The checkpoint remains open and must be redone using the digital-flipbook direction above.

## Engineering requirements

- Pin runtime, system packages, Python packages, and GitHub Action versions to explicit versions/SHAs.
- Use GitHub Actions with CPU-only runners; do not assume GPU availability.
- Keep workflows reproducible and avoid unbounded downloads at runtime.
- Record exact commands, versions, logs, and failure causes.
- Keep generated previews, key-pose sheets, frame sequences, diagnostics, and MP4 outputs as clearly named workflow artifacts.
- On failure, report the exact error and evidence; fix and rerun where possible.
- Do not claim a checkpoint passed until its visual and technical evidence has been produced and reviewed.

## Initial implementation layout (proposed)

Proposed directories: `src/rastermason/` for original raster preparation, pose/keyframe, in-between, deformation, animation, and rendering code; `tests/` for unit, contract, frame-quality, and rendering tests; `assets/examples/` for original or explicitly licensed test assets; `.github/workflows/` for GitHub Actions; `docs/` for design notes, quality criteria, dependency and asset licenses.

This is a proposed layout, not a claim that these files or capabilities already exist.

## Acceptance and completion

A checkpoint is complete only when its stated evidence exists and quality criteria have been reviewed. Green CI without the requested MP4 and frame previews is insufficient.

The repository is not complete until all four approved checkpoints pass and the independent engine is ready for integration. Migration/removal of legacy Raster implementation from HyperAutomation-TS is a separate final action and must happen only after replacement verification.

## Current status

- Repository plan and acceptance checkpoints documented.
- Checkpoint 1 passed and merged.
- Checkpoint 2 is open for rework. The rigid cutout walk was rejected; the new target is frame-based digital-flipbook animation with key poses, in-betweens, and frame-level review.


## Cross-engine ownership and output contract

**Input owner — PhotoMason-TS:** supplies the approved static character image, identity/reference sheet, optional pose references, transparent artwork, and asset identity/version metadata. RasterMason does not generate the original character design or replace PhotoMason's image-generation role.

**RasterMason owns character animation only:**
- Prepare the supplied character artwork for animation.
- Create key poses and frame-by-frame/in-between drawings.
- Review anatomy, silhouette continuity, identity, limb connections and foot contact.
- Export an ordered frame sequence (preferably PNG with alpha), frame rate/timing metadata, action labels and a machine-readable animation manifest.

**Output consumer — VideoMason-TS:** receives the ordered character frames and timing metadata, composites them with backgrounds/props, performs video editing and uses FFmpeg/FFprobe for final rendering, encoding and QC.

**Output boundary:** RasterMason is not the story-video editor and does not own final MP4 composition, audio mixing, transitions or mastering. A small MP4 may be used as a local/CI preview or checkpoint evidence, but the production handoff is the transparent frame sequence and its manifest; final story MP4 ownership belongs to VideoMason-TS.

HyperAutomation-TS supplies approved action/timing instructions and orchestrates the handoff. It must not contain a competing Raster implementation.