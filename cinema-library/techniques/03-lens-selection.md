# 03. Lens selection

Focal length controls field of view, perspective compression and depth of field.

Labels: [K] general knowledge, [I] interpretation, [S] sourced (see ../sources.md). Focal lengths are starting points; test in preview.

## Wide lens (18-28 mm)

- **Means:** Short focal length, wide view.
- **Use when:** Establishing spaces and environments; deliberate distortion.
- **Why it works:** Exaggerates depth and distance between objects and shows surroundings.
- **Emotion:** Isolation, scale, unease when close to faces.
- **Blender:** camera.data.lens = 20-28; keep faces away from the edges. Owner rule: not close to the lead character.
- **Reference:** Wide establishing shots in epic films [K].
- **Original example:** The first shot of a fort at 20 mm: a small figure at the gate.

## Normal lens (35-50 mm)

- **Means:** Approximates natural human view.
- **Use when:** Everyday dialogue and action that should feel real.
- **Why it works:** Little perspective stretch; neutral.
- **Emotion:** Natural, observational.
- **Blender:** lens = 35-50; sensor width 36 mm.
- **Reference:** Observational drama [K].
- **Original example:** Two people at a bus stop at 40 mm.

## Portrait telephoto (85-135 mm)

- **Means:** Narrow view with compressed depth.
- **Use when:** Close-ups, emotional beats, isolating a face.
- **Why it works:** Compresses the background and flattens features; shallow depth separates the face.
- **Emotion:** Intimacy, focus, pressure.
- **Blender:** lens = 85-135; dof.use_dof = True; dof.aperture_fstop 1.8-2.8; dof.focus_object = the face.
- **Reference:** Performance-led scenes [K]; see directors/sandeep-reddy-vanga.md.
- **Original example:** The key confession at 100 mm, background reduced to soft light blobs.

## Long telephoto (200 mm+) and anamorphic look

- **Means:** Very narrow view; or widescreen with oval bokeh.
- **Use when:** Surveillance, distance, pressure; a cinematic widescreen feel.
- **Why it works:** Stacks planes together; anamorphic bokeh adds a film feel.
- **Emotion:** Voyeurism, tension, epic feeling.
- **Blender:** lens = 200; for anamorphic feel crop to 2.39:1 and set dof.aperture_ratio = 2.0.
- **Reference:** Spy and thriller framing [K].
- **Original example:** A stranger watched across a street at 200 mm so the crowd seems to press in.
