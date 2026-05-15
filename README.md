# Founder Brand

A 3D coordinate system for managing founder-brand content memory and writing on-brand copy that stays anchored to who you are, what you ship, and what you uniquely know.

**Author:** Max (@maxjiang) · Hockey Stick Growth

## The Model

Every piece of founder content is a vector `(X, Y, Z)`:

- **X — Who You Are**: founder story, lived experience, values, beliefs, turning points.
- **Y — Your Product**: delivery, features, methodology, customer cases, vision.
- **Z — Industry Information Gap**: trends, judgment, non-consensus takes, insider knowledge.

A piece of content is a vector. Magnitude `√(X² + Y² + Z²)` measures how good the topic is. Magnitude `< 50` → weakly related. Generated copy should target magnitude `≥ 120`.

## What This Skill Does

- **Score** any submitted content across the three axes (raw × memory-fit coefficient).
- **Extract** axis-aligned candidate snippets, ask for confirmation before writing.
- **Maintain** three Markdown memory files as long-term founder memory.
- **Visualize** with a draggable 3D Canvas report (vector + weak-zone sphere + completion bars).
- **Write** new copy grounded in your memory, iterating until magnitude ≥ 120, with a credibility score derived from memory completeness.

## Install (Codex / OpenClaw skill)

```bash
git clone https://github.com/<you>/founder-brand.git \
  ~/.openclaw/skills/founder-brand
```

Then trigger via phrases like "评一下这条内容", "founder brand", "帮我写一篇小红书文案".

## CLI Quick Start

```bash
# init memory dir
python3 scripts/founder_brand_memory.py init --dir ./founder_brand_memory

# completion progress
python3 scripts/founder_brand_memory.py progress --dir ./founder_brand_memory

# append a confirmed snippet
python3 scripts/founder_brand_memory.py append \
  --dir ./founder_brand_memory --axis x --text "Founder story snippet"

# render a 3D HTML report
python3 scripts/founder_brand_memory.py report \
  --dir ./founder_brand_memory --x 72 --y 35 --z 81 \
  --title "Content vector" --out ./founder_brand_memory/report.html
```

## Memory Files

Three Markdown files seeded under `founder_brand_memory/`:

- `x-who-you-are.md`
- `y-product.md`
- `z-industry-info-gap.md`

Completion uses a slowed log curve capped at 100 — 10M units to fully fill, single-digit % until you cross thousands.

## License

MIT
