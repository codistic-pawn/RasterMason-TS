# Checkpoint 2 — Front-view character walk

## Input
- Repository asset: `assets/characters/test-character-front.png`
- Dimensions: 768×1344; clean near-white background; front-facing illustrated full-body character.
- SHA-256: `d3ba19c6b3a7d9972f703a466fa6cca541a235a1a9393a28c63ceed136555154`

## Method
- Local foreground extraction from the supplied clean white background.
- Original hand-authored 2D polygon cutouts for head, torso, arms, thighs, shins, and shoes.
- Explicit joint landmarks; rigid-part rotation around shoulder, hip, knee, and ankle pivots.
- CPU-only Pillow compositing and imageio-ffmpeg H.264 output.
- No AnimatedDrawings source/assets, no hosted inference, no third-party segmentation service.

## Outputs
- `artifacts/rastermason-checkpoint2-mask-joints.png`
- `artifacts/rastermason-checkpoint2-walk.mp4` (4 seconds, 24 FPS, 768×1344)

## Limitations to review
This is a first-pass 2D cutout rig, not learned segmentation or a deformable mesh. The mask/joint preview must be visually reviewed for clipping and incorrect landmark placement. The MP4 must be inspected for limb seams, recognisability, and foot sliding before this checkpoint can be accepted.
