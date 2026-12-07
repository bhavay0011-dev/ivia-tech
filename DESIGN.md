# IVIA Technologies — design system

## Tokens (assets/site.css `:root`)
| Role | Dark | Light (inner bodies) |
|---|---|---|
| Background | `--bg #05070b`, `--bg2 #0a1020` | `--lbg #f4f6fa`, `--lbg2 #e9edf4` |
| Text | `--tx #eef2f8` | `--ink #0b1220` |
| Muted | `--mu #9aa6bb` | `--lmu #4a5568` |
| Accent | `--ac #8ec5ff`, `--ac2 #5b8cff` | `--lac #1f5fd6` |

Type (Quantum Human reference): Helvetica Neue, falling back to Inter Tight and Arial. Display headlines, h2s, labels and buttons in caps, weight 500, tight leading (.9 on the hero). One easing family `--e: cubic-bezier(.76,0,.24,1)`. 8px spacing grid. Buttons: radius 6, "(TEXT) +" with the plus turning 90° on hover.

Header: brand, nav, live India clock, "Start a project +" and a square menu button. Home hero: giant stacked caps bottom-left, short grey note right, bar with `[ SCROLL TO EXPLORE ]`, the CTA and WA / Email / Call.

## Motion (Motion v15 UMD + CSS) — none of these are used on Studio or Marketing
- **Circuit canvas:** home hero chip with traces and travelling pulses; lighter "field" version on inner heroes. Pauses off-screen and in hidden tabs.
- **Mask rise headlines (`[data-words]`):** each word slides up out of a line mask (105% → 0, 1.1 s, stagger 0.07 s). The h1 plays on load, h2s when scrolled to.
- **Border beam:** conic beam circles cards on hover (centred card on touch).
- **Velocity marquee:** tech marquee speeds with scroll velocity.
- **Switchboard:** practice tabs with a spring indicator.
- **Process rail:** scroll-linked progress line.
- **Dot spotlight:** industries grid lit by the pointer (self-drifting on touch).
- **Blinds page transition** and `press` squish on buttons.

## Safety
- `html.js` only when scripts run; removed after 3 s if they fail, so content never hides.
- `prefers-reduced-motion` → calm mode (no big movement). Phones/no-hover → lite mode (lower canvas density).
