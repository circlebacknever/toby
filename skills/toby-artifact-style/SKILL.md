---
name: toby-artifact-style
description: >-
  Applies Toby's visual design system to a visual and to the copy inside it. The
  visual can be a diagram, chart, dashboard, slide deck, HTML or React page,
  SVG, mockup, or reference card. Use it when the user asks to draw, show,
  chart, diagram, or build a visual, including a visual that explains something.
  Skip it for a text answer in chat, which toby-explain covers, and for a game,
  which only /toby-game starts.
---

# Toby Artifact Style

Choose a layout that helps the reader understand the subject, compare evidence or make a decision.

## Terms

- **Paper** (`--toby-paper`, `#fdfaf1`) is the warm cream default background for reading text, comparing values, and inspecting details.
- **Ink** (`--toby-ink`, `#1a1c1f`) is the near-black background reserved for decision panels, evidence summaries, and section dividers.
- **Red** (`--toby-accent`, `#c44e3f`) marks only a risk, a broken limit, a value past its threshold, an irreversible action, and the single dot in the artifact logo.
- **Hairline** is a 1px border or divider (`--border-hairline`), paired with a 12px card radius (18px only on an outer frame).
An eyebrow is a small label above a heading or value. Use 11px uppercase letters with `+0.12em` spacing.

Pair a label such as `LATENCY (MS)` with a value such as `184`. For these key-value pairs (KV), use a monospace label and digits of equal width so numbers line up.

To show a trend in a table cell or card, draw a sparkline. Draw it without axes at a width of 80–120px.

## Visual patterns

- Choose status colors by meaning. Use `info` for information, `stable` for normal operation, `watch` for warnings, `cons` for risks and `unknown` for missing information.
- Use the matching `-soft` background, `-tint` border and `-text` color. Only status panels get a 4px stripe on the left. Use the main status color for that stripe, such as `--toby-watch` for a warning.
- For multiple sections, assign colors in chart palette order. Repeat each section's color on its number, heading rule and labels in table cells.
- On reference slides and dashboards, group related values in compact grids or tables. Give a worked example more space when readers need to follow a calculation.
- In worked examples, use `info-soft` for the starting facts, `watch-soft` for the steps and `stable-soft` for the result.

## Reference files

Open the references for the parts you need.

- Page text, headlines, feature cards and button labels: `references/copy.md`
- Charts, plots, or data visualizations: `references/charts.md`
- Slide decks (HTML React or `.pptx`): `references/decks.md`
- UI components (callouts, pills, stat grids, worked examples, decision rows, sparkline tables, code blocks, dialogs): `references/components.md`
- CSS controls, overlays, motion timing, focus states, or syntax tokens: `references/ui-tokens.md`
- Placeholder domain data or demo copy: `references/sample-content.md`
- Geometric marks at content or decorative scale: `references/geometry.md`
- SVG diagrams, `.pptx` coordinates, or box/arrow layout checks: `references/layout.md`

## Before you build

Decide what the reader needs to do before you write markup or code.

1. **Job:** decide whether the artifact teaches a mechanism, summarizes evidence, serves as a reference, walks through a process, or supports a decision.
2. **Composition mode:** pick one of the five modes below.
3. **Ink panels:** choose which panels or slides use ink before starting.
4. **Logo mark:** pick a geometric hairline mark that matches the subject's structure.
5. **Layout:** for diagrams or coordinate slides, write the node and arrow lists from `references/layout.md` before choosing coordinates.
6. **Deck interactivity:** for decks, pick the opening pattern and which slides use interactive controls (`references/decks.md`).

## Composition modes

Choose the layout that fits the task. Keep related pieces consistent. For distinct alternatives, vary the layout, dark panels and logo to show how each approach works.

- **Dense reference:** multi-column card grids with KV pairs and tables on paper, using ink only to highlight a key measurement or decision.
- **Spacious argument:** one concept per section with generous whitespace for derivations or worked examples, using ink only at summary or decision points.
- **Ink-anchored:** mostly paper panels with ink panels serving as section dividers, quoted measurements, and decisions.
- **Ink-forward:** mostly ink panels stating conclusions for executive snapshots or final-state cards, using a paper panel only for a dense table or diagram.
- **Diagram-led:** a chart, diagram, or simulation fills most of the canvas, with text limited to annotations and compact KV cards.

## Color tokens

```css
/* Surfaces */
--toby-paper:        #fdfaf1;
--toby-paper-2:      #ede8d6;  /* recessed */
--toby-paper-3:      #fffefa;  /* lifted card, near-white */

/* Authority + consequence */
--toby-ink:          #1a1c1f;  /* dark panels for decisions, evidence */
--toby-ink-2:        #2a2d33;  /* lifted dark surface */
--toby-accent:       #c44e3f;

/* Semantic state */
--toby-info:         #2e6a78;  /* teal */
--toby-stable:       #4d7a30;  /* leaf green */
--toby-watch:        #b07020;  /* amber */
--toby-unknown:      #88827a;  /* warm grey */

/* Chart palette in positional order */
--toby-blue-steel:   #2f6e8a;
--toby-muted-violet: #7a4e85;
--toby-field-olive:  #7d7e3a;
--toby-ochre:        #8a5a1c;
--toby-sage-steel:   #607a5f;
--toby-slate-blue:   #344b6e;

/* Text + border */
--text-primary:       #1a1c1f;
--text-secondary:     #3a3d42;
--text-muted:         #5a5750;
--text-on-dark:       #fdfaf1;
--text-on-dark-muted: #a8a39a;
--border-hairline:    #c8c3b2;
--border-strong:      #7d7967;

/* Fonts */
--font-sans: 'Inter', system-ui, sans-serif;
--font-mono: 'JetBrains Mono', ui-monospace, monospace;
```

## State families

```css
/* soft = pale bg · tint = mid border · text = saturated dark fg */
--toby-info-soft:    #e2e9ea;  --toby-info-tint:    #bfcdce;  --toby-info-text:    #2c3a3a;
--toby-stable-soft:  #e3ecd5;  --toby-stable-tint:  #bcc89e;  --toby-stable-text:  #2d4818;
--toby-watch-soft:   #f1e6d2;  --toby-watch-tint:   #d6c19a;  --toby-watch-text:   #5a431d;
--toby-cons-soft:    #f6e2dc;  --toby-cons-tint:    #e9b7ad;  --toby-cons-text:    #7a2d22;
--toby-unknown-soft: #ebe8e3;  --toby-unknown-tint: #c4bfb6;  --toby-unknown-text: #3f3d39;
```

## Visual details

Use Inter at weight 400 for body text, 500 for emphasis and 600 for headings. Avoid weight 700. For monospace text use JetBrains Mono at 400 or 500.

Use `tabular-nums` throughout. Keep headings and body text in sentence case. Reserve uppercase letters and `+0.12em` spacing for eyebrows.

| Text | Size (px) |
| --- | --- |
| Display | 34 |
| Level 1 heading | 28 |
| Level 2 heading | 22 |
| Section title | 18 |
| Body | 14 |
| Small body or monospace | 13 |
| Metadata | 12 |
| Eyebrow | 11 |

For slide titles, use the sizing rules in `references/decks.md`.

- **Color and motion:** never use gradients, rainbow scales, glow, colored shadows, spring bounces, scale entrances, or decorative animation. Use only opacity fades, 4–8px menu/toast slides, focus rings, chevron rotation, and user-controlled simulation steps.
- **Imagery and symbols:** default to paper without stock photos or textures. Never use emoji or dingbats. The allowed symbols are `→` (handoff), `·` (separator), and `±` (uncertainty).

## Logos

Use a 1px geometric mark, one lowercase word for the topic in Inter 600 and a single `--toby-accent` red dot.

Match the mark to the subject's structure (`references/geometry.md`). A fork can represent a decision, a partial orbit can show a cycle and stacked bars can represent a queue.

## Output formats

Keep panels that help the reader learn, compare, decide or act. Remove panels that repeat information without helping the reader use it.

- **HTML or React:** load Inter and JetBrains Mono from Google Fonts with system fallbacks. Set the page to `--toby-paper`, and set cards to `--toby-paper-3` with a 1px `--border-hairline` border.
- **SVG or HTML widget (`visualize` tool):** call `visualize:read_me` first, replace its CSS variables with these tokens, and fill a top-level `<rect>` or wrapper with `--toby-paper` when a background is needed.
- **Decks (`.pptx` or HTML):** follow `references/decks.md`.

## Copy rules

Check factual claims against their sources. Include units with measurements and put any uncertainty or assumptions beside the affected claim.

Keep the labels, instructions and definitions a reader needs to use the visual. See `references/copy.md` for examples.
