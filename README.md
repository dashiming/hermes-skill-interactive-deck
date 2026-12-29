# interactive-deck — a Hermes Agent skill for animated web slide decks

A skill for [Hermes Agent](https://github.com/NousResearch/hermes-agent) that turns a topic into a
keyboard-driven, 16:9 **React + React Bits** presentation site: content fact-checked against
primary sources, official imagery and real screenshots, tokens and motion rules included,
verified slide by slide in headless Chromium, hardened against mobile flicker, and deployable to
any static host.

Built from a shipped 18-slide deck (PANTONE 14-4812 "Aqua Splash" 2027 + CJK typography) that went
through fact-checking, sourcing, overflow QA, mobile debugging and Netlify deployment.

## What's inside

| Path | Contents |
| --- | --- |
| `skills/interactive-deck/SKILL.md` | 8-step procedure with completion criteria, prerequisites, quick reference, pitfalls, verification checklist |
| `skills/interactive-deck/references/design-system.md` | Tokens, contrast rules, type scale and font stack, stage/interaction spec, per-component React Bits motion map |
| `skills/interactive-deck/references/open-source-stack.md` | Packages, versions, licences and repositories (React 19, Vite 8, Tailwind 4, shadcn CLI, React Bits, GSAP, motion, CJK webfonts, Playwright, Netlify CLI) |
| `skills/interactive-deck/references/authoritative-sources.md` | Where to get citable imagery, screenshot recipe, on-slide citation pattern |
| `skills/interactive-deck/references/mobile-and-deploy.md` | Phone-flicker root causes and fix checklist, static deployment notes |
| `skills/interactive-deck/scripts/shoot_deck.py` | Screenshots every slide at 1920×1080, flags any element leaving the stage, logs console errors |
| `skills/interactive-deck/scripts/contact_sheet.py` | Tiles screenshots into one contact sheet for a single vision pass |
| `tests/test_skill.py` | Standalone structural tests (stdlib + pytest, no network, no browser) |

## Install

### As a Hermes tap (recommended)

```bash
hermes skills tap add dashiming/hermes-skill-interactive-deck
hermes skills search interactive deck
hermes skills install dashiming/hermes-skill-interactive-deck/interactive-deck
```

### One-off install without adding the tap

```bash
hermes skills install dashiming/hermes-skill-interactive-deck/skills/interactive-deck
```

### Manual copy

```bash
git clone https://github.com/dashiming/hermes-skill-interactive-deck.git /tmp/interactive-deck
mkdir -p ~/.hermes/skills/creative
cp -R /tmp/interactive-deck/skills/interactive-deck ~/.hermes/skills/creative/interactive-deck
```

Start a new Hermes session and the skill shows up as `interactive-deck`
(`skill_view(name='interactive-deck')`).

## Requirements when using the skill

- Node 20+ with npm/npx
- Python 3 with `playwright` and `pillow` for the verification scripts
  (`python -m pip install playwright==1.49.1 pillow==11.0.0 && python -m playwright install chromium`)
- Optional: a static host CLI (Netlify, Cloudflare Pages) if you deploy

## Quick start

```
npx create-vite@9.4.2 my-deck --template react-ts --no-interactive
cd my-deck
npm install react@19.3.1 react-dom@19.3.1
npm install -D vite@8.4.5 @vitejs/plugin-react@6.4.0 typescript@7.1.2 tailwindcss@4.3.5 @tailwindcss/vite@4.3.5
npx shadcn@4.24.1 init
npx shadcn@4.24.1 add @react-bits/Aurora-TS-TW @react-bits/SplitText-TS-TW @react-bits/BlurText-TS-TW \
  @react-bits/ShinyText-TS-TW @react-bits/CountUp-TS-TW @react-bits/AnimatedContent-TS-TW
# add "@react-bits": "https://reactbits.dev/r/{name}.json" to components.json registries
python scripts/shoot_deck.py --url http://localhost:4173/ --total 18 --key deck-slide
```

## Tests

```bash
python -m pip install pytest==8.3.4
python -m pytest tests -q
```

## Licence

MIT — see `LICENSE`. React Bits itself is MIT + Commons Clause; keep its notice in projects that
copy its components.
