# Checkpoint 2 — Front-view character animation (rework required)

## Input

- Repository asset: `assets/characters/test-character-front.png`
- Additional permitted reference asset: `assets/characters/test-charactersheet.png`
- The original front-view character image remains the primary test input.

## Previous attempt — rejected

The first implementation used rigid image cutouts and per-layer rotation. Its CI and MP4 render completed, but the visual result did not meet the animation requirements:

- The legs moved mostly as rigid pieces; actual knee bending was absent.
- Movement exposed gaps between separated image regions.
- The walk did not look sufficiently natural.
- The user explicitly rejected the result.

The old MP4, mask/joints preview, and successful CI runs are historical debugging evidence only. They do not constitute Checkpoint 2 acceptance. The earlier “passed” label was incorrect and is superseded.

## Revised animation direction

Use a digital-flipbook / frame-based 2D animation process inspired by traditional hand-drawn animation.

1. Prepare the original character drawing and identify useful anatomical landmarks.
2. Define key poses for the action. For a walk cycle, begin with contact, down, passing, and up poses.
3. Construct or generate the in-between frames between those poses.
4. A 2D mesh/deformation technique may assist with controlled local movement and maintaining visual continuity, but rigid cutout rotation must not remain the primary animation method.
5. Review the sequence frame by frame. Correct joint articulation, contour gaps, shape distortion, character consistency, and foot contact before rendering.
6. Render the approved frame sequence to an actual MP4.

## Required evidence for acceptance

- Key-pose sheet showing the main poses.
- Inspectable in-between/frame sequence.
- Relevant diagnostics (mask, landmarks, or mesh view depending on the implementation).
- Actual MP4 artifact.
- Visual review confirming:
  - visible and anatomically plausible knee bending;
  - no gaps or torn regions during movement;
  - face, clothing, and character identity remain recognisable;
  - feet do not obviously slide during contact;
  - motion reads as a continuous walk rather than rigid cutout movement.
- Push and pull-request CI runs must pass on the exact same head commit.

## Status

**Rework required. Not accepted.** Do not proceed to Checkpoint 3 until the user reviews and accepts the revised Checkpoint 2 result.
