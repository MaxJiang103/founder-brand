---
name: founder-brand-coordinate
description: Analyze, manage, and write founder-brand content with a 3D coordinate system. Use when Codex needs to score founder/creator content across X=who the founder is, Y=product delivery, and Z=industry information gap; classify weak relevance; extract confirmable memory snippets; maintain three Markdown memory files; calculate log-based memory completion; generate a visual coordinate/progress report; or write copy/articles/posts based on the user's founder-brand memory and iterate until the content vector magnitude is high enough.
---

# Founder Brand Coordinate

## Overview

Use this skill to operate a founder-brand memory system with three axes:

- **X — Who you are**: founder story, lived experience, lifestyle, values, beliefs, turning points, personal reasons for building.
- **Y — Your product**: delivery, product/service definition, features, benefits, updates, use cases, methodology, customer cases, product vision.
- **Z — Industry information gap**: trends, industry context, unique interpretation, founder-level perspective, market analysis, hot takes, practical knowledge outsiders do not know.

Treat every submitted item as a vector `(X, Y, Z)`, each dimension 0-100. Scores must account for both the submitted content **and** the user's existing memory. Magnitude = `sqrt(X² + Y² + Z²)`. Magnitude < 50 → weakly related.

## Memory Files

Maintain three Markdown files in `founder_brand_memory/` (in active workspace, unless user specifies otherwise):

- `x-who-you-are.md`
- `y-product.md`
- `z-industry-info-gap.md`

Initialize via:
```bash
python3 ~/.openclaw/skills/founder-brand-coordinate/scripts/founder_brand_memory.py init --dir ./founder_brand_memory
```

## Content Analysis Workflow

For each user-submitted content item:

1. **Read** the three memory files if they exist. Use them as context for scoring and extraction.

2. **Score the item**:
   - Raw axis relevance from content alone (X/Y/Z 0-100). 0=absent, 50=clearly present but not central, 80+=highly central.
   - Memory fit coefficient per axis (see Memory Fit Weighting below).
   - Final axis score = `raw_score * memory_fit_coefficient`.

3. **Compute magnitude**: `sqrt(X² + Y² + Z²)`. Mark < 50 as weakly related.

4. **Extract axis-specific snippets**:
   - Only extract material worth long-term memory.
   - Preserve user's meaning, argument chain, examples, distinctive wording. Lightly clean formatting only when helpful.
   - **Prefer large, complete candidates over short summaries.** For article-length inputs, keep natural sections intact (thesis + supporting logic + examples + conclusion together).
   - Split one item into axis-specific candidate blocks. Multiple candidates per axis allowed when source has multiple independent sections.
   - Candidate blocks should usually be paragraph-scale or section-scale. Avoid tiny snippets unless source is small.
   - For Y/Z candidates, preserve enough context to be reusable without reopening the source.

5. **Show the user**:
   - `(X, Y, Z)` score and weak/strong relevance status.
   - Concise reason per score.
   - Extracted candidates grouped by axis, numbered X1, Y1, Z1, etc.
   - Use fenced Markdown blocks for candidates so user can see exact text that would be written.

6. **Generate one HTML report** (for the submitted content + current memory state, BEFORE appending):
   ```bash
   python3 ~/.openclaw/skills/founder-brand-coordinate/scripts/founder_brand_memory.py report --dir <memory-dir> --x <X> --y <Y> --z <Z> --title "Content vector" --out <memory-dir>/report.html
   ```
   Link the file to the user.

7. **Ask user** to confirm / edit / reject each snippet.

8. **After confirmation**, append accepted snippets:
   ```bash
   python3 ~/.openclaw/skills/founder-brand-coordinate/scripts/founder_brand_memory.py append --dir <memory-dir> --axis x --text "..."
   ```

9. **After appending**, show updated completion numbers in chat. Do NOT generate a second HTML report unless user explicitly asks.

**Rule**: Never append before confirmation. Exception: user explicitly confirms specific candidates, says "全部确认", or directly asks to write already-displayed candidates. If user says "保存候选内容" but no candidates are displayed yet, display them first and ask for selection.

## AI Writing Workflow

Trigger phrases: "帮我写一篇...", "写一条文案", "生成一篇文章", "帮我写小红书/推特/公众号/朋友圈文案", or similar.

1. **Read the three memory files first**. Use them as the primary source of the user's voice, themes, product direction, and industry views.

2. **Compute credibility before writing**:
   - Run `progress` for the three memory files.
   - Credibility = average of the three completion percentages.
   - Show credibility rounded to nearest whole percent (decimals when useful).
   - Example: X=1.42%, Y=5.98%, Z=5.22% → credibility ≈ 4%.

3. **Draft the content**:
   - Prefer user's established themes over generic writing advice.
   - Preserve recurring vocabulary, examples, worldview from memory.
   - If memory is sparse, write anyway but label low credibility clearly, e.g. `可信度：1%`.

4. **Evaluate the draft** with same XYZ + memory-fit weighting.
   - Compute final `(X, Y, Z)` and magnitude.
   - Target magnitude for generated copy: **≥ 120**.

5. **Iterate internally**:
   - If magnitude < 120, revise to strengthen missing axis or improve memory fit.
   - Repeat until ≥ 120, or until further improvement would contradict the requested topic.

6. **Show the user**:
   - Final draft.
   - Credibility percentage.
   - Final score and magnitude.
   - Brief note on which memory axes the draft relied on.

7. **Do not write generated copy into memory automatically**. If user wants to save it, treat as submitted content: extract → display → confirm → append.

## Memory Fit Weighting

Compare submitted content with current Markdown memory for each axis. Look at recurring topics, product domain, customer type, worldview, vocabulary, examples, strategic direction. Coefficient table:

| Coefficient | Meaning |
|---|---|
| 1.00 | Strongly continues or deepens existing memory |
| 0.80-0.95 | Adjacent and useful, not a direct continuation |
| 0.55-0.75 | Broadly related but introduces a noticeable new direction |
| 0.25-0.50 | Fits generic axis definition but conflicts with established theme |
| 0.00-0.20 | Effectively unrelated to established memory |

If an axis memory is empty or too sparse to define a theme, use **1.00** and explain that no historical theme exists yet.

**Example**: If Y-axis memory has consistently described an AI growth service, a new piece about personal investing may have generic "business" language but receives a low Y memory-fit coefficient because it does not continue the established direction. It may fit X (personal values) or Z (industry insight) instead.

**When showing scores**, include raw and adjusted when memory fit materially changes the result:
> Y: raw 65, memory fit 0.35, final 23

## Completion Scoring

Capped slowed log curve:

```
completion = min(100, 100 * (log(1 + word_units) / log(1 + 10_000_000))^4)
```

`word_units` ≈ CJK character count + non-CJK word tokens. Full completion only near 10M units. The exponent 4 keeps early progress deliberately slow — hundreds or low thousands stay in single digits.

Use:
```bash
python3 ~/.openclaw/skills/founder-brand-coordinate/scripts/founder_brand_memory.py progress --dir <memory-dir>
```

## Visualization

`scripts/founder_brand_memory.py report` generates a standalone HTML file containing:

- Draggable 3D grid view of current content vector.
- Shallow red one-eighth sphere near origin for weak-relevance region (magnitude < 50).
- Shallow yellow grid regions for related content.
- Numeric `(X, Y, Z)` score and magnitude.
- Weak/strong relevance status.
- Per-axis completion bars for the three Markdown files.

Dependency-free Canvas rendering; opens directly in a browser.

## Script Examples

```bash
# Initialize
python3 ~/.openclaw/skills/founder-brand-coordinate/scripts/founder_brand_memory.py init --dir ./founder_brand_memory

# Progress
python3 ~/.openclaw/skills/founder-brand-coordinate/scripts/founder_brand_memory.py progress --dir ./founder_brand_memory

# Append confirmed snippet
python3 ~/.openclaw/skills/founder-brand-coordinate/scripts/founder_brand_memory.py append --dir ./founder_brand_memory --axis x --text "Founder story snippet"

# Generate report
python3 ~/.openclaw/skills/founder-brand-coordinate/scripts/founder_brand_memory.py report --dir ./founder_brand_memory --x 72 --y 35 --z 81 --title "Content vector" --out ./founder_brand_memory/report.html
```
