# Checkpoint 2 — Front-view character walk

## Input
- Repository asset: `assets/characters/test-character-front.png`
- Dimensions: 768×1376; clean near-white background; front-facing illustrated full-body character.
- SHA-256: `d3ba19c6b3a7d9972f703a466fa6cca541a235a1a9393a28c63ceed136555154`

## Method
- Local foreground extraction from the supplied clean near-white background.
- Original hand-authored polygon cutouts for head, continuous upper body, left/right legs, and shoes.
- Explicit landmark overlay for neck, shoulders, elbows, wrists, hips, knees, and ankles.
- Alternating foot lift with low-amplitude leg rotation; CPU-only Pillow compositing and imageio-ffmpeg H.264 output.
- No AnimatedDrawings source/assets, no hosted inference, no third-party segmentation service.

## Outputs
- `artifacts/rastermason-checkpoint2-mask-joints.png`
- `artifacts/rastermason-checkpoint2-walk.mp4` (4 seconds, 24 FPS, 768×1376, 96 frames, H.264/yuv420p)
- Final MP4 size: 346,010 bytes.
- Final preview size: 478,861 bytes.
- Final MP4 SHA-256: `0d16e12769f2b27ba4add30545292bb93f276fb19c3aadf0726faaa5c16d1420`
- Final mask/joints preview SHA-256: `331ad62db41e1da6be43adc0b1744b39ce929347735dc50204f9a6ab8c13a0da`

## CI evidence
- Push workflow run `53093023021`: success on head `b189bf707723e3ccaab84d1d96530a2b6f9139058f02f27d3f4fdbbf70353b11`.
- Pull-request workflow run `53093029703`: success on the same head.
- Checkpoint 1 workflow on the PR, run `53093029653`: success.
- Artifact ID: `18383575443`; artifact ZIP SHA-256: `sha256:6f52eea0dca0f2f1370dc1708cd21eda6fd31144d2aa3dfb0d2626f209c9fccb`.

## Failure and correction record
1. Initial test assumed 768×1344. The actual uploaded image is 768×1376. Exact dimensions were corrected; tests then passed.
2. First rendered preview showed arm/leg cutout seams. The rig was revised to keep the complete upper body as one continuous layer and each leg as one continuous cutout.
3. A white gap appeared at the belt/hip boundary during leg rotation. The upper-body/leg masks were given a deliberate overlap so the waist remains intact.
4. The gait was updated to alternate a small foot lift while the opposite foot remains planted.
5. After each correction, tests, rendering, and artifact upload were rerun. The final push and PR checks both passed on the same head commit.

## Visual acceptance review
- Face and clothing remain recognisable in sampled frames.
- Arms remain intact as part of the continuous upper-body cutout.
- Legs and shoes remain connected in sampled frames; no obvious limb tearing observed.
- Alternating foot lift is subtle; sampled frames do not show obvious foot sliding.
- The preview shows the extracted foreground mask and labelled joint/skeleton landmarks.

## Limitations
This is an original first-pass 2D cutout rig, not learned segmentation, a deformable mesh, or full 3D skeletal animation. Arms remain fixed relative to the torso in this checkpoint. These limitations do not block the approved front-view walk test, but should be retained as context when evaluating future character poses.
