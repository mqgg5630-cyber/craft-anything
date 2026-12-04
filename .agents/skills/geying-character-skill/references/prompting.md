# Prompt composition notes

Geying Character prompts are intentionally layered so identity information stays reusable.

## Recommended order

1. Character identity lock
2. Controlled change
3. Expression/action
4. Camera/composition
5. Scene/lighting
6. Consistency guard
7. Motion block for video, when applicable

## Why identity goes first

Long cinematic prompts can dilute identity anchors. Repeating a stable identity block at the beginning gives downstream image/video systems a consistent description to condition on.

## Prefer measurable or visible anchors

Weak:

```text
beautiful, cool, mysterious girl
```

Stronger:

```text
soft oval face, narrow chin, wide-set almond eyes, short silver blunt bob,
small crescent clip above the left temple
```

## Avoid contradictory change requests

If `short blunt bob` is locked and the shot says `waist-length hair`, that is an identity redefinition, not a free scene variation. Resolve the conflict before generation.

## Video handoff

Keep appearance and motion separate when the API/runtime permits it. Appearance defines *who*. Motion defines *what changes over time*.
