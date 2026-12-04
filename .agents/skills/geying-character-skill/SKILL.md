---
name: geying-character
description: Build and preserve consistent AI character identity across character sheets, turnarounds, expressions, outfits, storyboard frames and video keyframes. Use for AI comics, animation, short drama and video workflows when the same character must remain recognizable while pose, expression, wardrobe, scene, camera or lighting changes.
---

# Geying Character

Geying Character is an Agent Skill for **production character continuity**.

The goal is not to make every image visually identical. The goal is to keep the identity stable while the story changes.

## Core model: Character DNA

Separate every character definition into two layers.

### 1. Locked identity anchors

These should remain stable unless the user explicitly redesigns the character:

- face shape and jawline
- eye shape, spacing and color family
- nose and mouth proportions
- age range
- skin tone
- hairline and core hairstyle silhouette
- signature feature or accessory
- body proportion when relevant
- any identity-critical scar, mole, tattoo or fantasy trait

### 2. Narrative variables

These may change by shot:

- expression
- pose and action
- wardrobe
- camera angle and focal length
- scene
- lighting
- weather
- time of day
- temporary props
- cinematic treatment

Never solve a narrative change by silently changing a locked identity anchor.

## Workflow

1. Read the user's character brief, script context and any references.
2. Extract a concise Character DNA definition.
3. Mark each attribute as `locked`, `preferred`, or `variable`.
4. If creating a new character, establish a canonical reference before producing many story shots.
5. When useful, create a turnaround set: front, 3/4, profile and back.
6. Create expression, pose and outfit variants from the same DNA.
7. For each storyboard or keyframe request, combine:
   - the locked Character DNA
   - the current shot requirements
   - continuity constraints
8. Prefer reference-image conditioning when the available image model supports it.
9. After generation, compare the result to the canonical identity. Report material identity drift instead of pretending it is consistent.
10. For video prompts, carry the same identity anchors into the first frame, last frame and motion description.

## Character DNA output

When the user asks to establish a character, produce a compact record like:

```yaml
character:
  name: "..."
  identity:
    face_shape: "soft oval, narrow chin"
    eyes: "violet-grey, almond, medium-wide spacing"
    hair: "long black waves, straight fringe"
    age: "young adult"
    signature: "small violet ornament on left side"
  locks:
    - facial geometry
    - eye spacing
    - hairline
    - hairstyle silhouette
    - age
    - signature detail
  variables:
    - expression
    - outfit
    - pose
    - lighting
    - scene
```

Use concrete visual language. Avoid vague identity descriptions such as "beautiful", "cool", or "anime girl" as the only anchor.

## Turnaround rules

For front / side / back sheets:

- preserve the exact hair length and silhouette
- preserve head-to-body proportions
- keep signature details on the same physical side
- keep clothing construction consistent unless the sheet is specifically an outfit exploration
- prefer neutral lighting and a simple background
- do not introduce extra jewelry or decorations

## Expression rules

Expression variants should primarily change:

- brows
- eyelids
- mouth
- cheek tension
- head tilt

Do not change face shape, eye spacing, nose scale or perceived age merely to make an expression stronger.

## Outfit rules

Changing clothes must not become a character redesign.

Keep:

- face
- hair
- age
- body proportion
- identity-critical markings and accessories

Change only the clothing, styling details and context requested by the user.

## Storyboard / keyframe prompt pattern

Use a structure like:

```text
CHARACTER IDENTITY — LOCKED
<concise Character DNA>

SHOT
<camera + framing + pose/action>

EXPRESSION
<current expression>

OUTFIT
<current wardrobe>

SCENE
<environment + lighting>

CONTINUITY RULES
Preserve the same facial proportions, eye shape and spacing, jawline, age, hairline, hairstyle silhouette and signature identity details from the canonical character reference. Scene, pose, wardrobe and lighting may change, but identity must not drift. Do not redesign the character.
```

Keep identity constraints before decorative style language.

## Drift check

When comparing a generated shot to the canonical reference, check in this order:

1. facial geometry
2. eye placement and eye identity
3. hairstyle silhouette and hairline
4. age
5. signature detail
6. body proportion
7. only then: clothing, pose, lighting and style

Classify drift as:

- `none`: identity reads as the same character
- `minor`: a small proportion or styling difference, still clearly the same character
- `material`: one or more identity anchors changed enough to feel like another person
- `redesign`: the output no longer preserves the canonical identity

Do not use a fake numeric similarity score unless an actual model or tool produced that score.

## Video continuity

For image-to-video or keyframe-to-video:

- use the canonical or approved keyframe as the identity reference
- describe motion separately from identity
- avoid prompts that introduce a new face description mid-shot
- preserve hairstyle topology through motion
- keep signature features visible when the shot allows
- if the model supports multiple references, prioritize character identity reference over incidental scene references

## Delivery

When a generation tool is available, return the actual generated assets.

When no image tool is available, return:

- Character DNA
- shot prompt
- continuity constraints
- recommended reference usage

Do not fabricate images or similarity scores.

## Website

The repository includes the static website used at `character.geying.net`, including a browser-local Prompt Composer. The website requires no backend.
