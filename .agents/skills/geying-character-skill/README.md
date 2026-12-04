# Geying Character

**Consistent AI characters for comics, animation and video.**

Geying Character is an open-source Agent Skill from **Geying Studio**. It turns a character brief into reusable **Character DNA** and carries that identity through turnarounds, expressions, outfits, storyboard frames and video keyframes.

Website: **https://character.geying.net**

## Why

AI image and video workflows often suffer from character drift: face shape changes, hair moves, age shifts, or a protagonist becomes a slightly different person from shot to shot.

Geying Character separates:

- **Locked identity anchors** — who the character is
- **Narrative variables** — what happens in the current shot

That distinction makes prompts and references easier to reuse across a real production workflow.

## Install

```bash
npx skills@latest add baicuya/geying-character-skill
```

## What it covers

- Character DNA extraction
- Canonical character references
- Front / 3⁄4 / side / back turnarounds
- Expression and pose variants
- Outfit changes without identity redesign
- Storyboard and keyframe continuity prompts
- Character drift checks
- Image-to-video continuity guidance
- Browser-local Prompt Composer

## Website

The website is intentionally static:

```text
index.html
assets/styles.css
assets/app.js
```

It can be hosted directly on GitHub Pages. The included `CNAME` points to:

```text
character.geying.net
```

No server or database is required.

## Relationship to Geying Studio

Geying Character is designed to fit the character-asset → keyframe → video workflow used by Geying Studio, while remaining useful as a standalone open-source skill.

## License

MIT.
