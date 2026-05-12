# Brand & Design System

Customize these values for your presentation theme. Referenced by `/slides` and `/work` (slides sub-skill).

---

## Color Palette

| Element              | Value                                                                                     |
| -------------------- | ----------------------------------------------------------------------------------------- |
| **Slide background** | Navy `#14191F` (all slides — dark mode by default)                                        |
| **Card / surface**   | Dark card `#1E2330` with `1px solid rgba(255,255,255,0.06)` border, `border-radius: 12px` |
| **Primary accent**   | Blue `#1496FF`                                                                            |
| **Success / green**  | Green `#73BE28`                                                                           |
| **Teal**             | Teal `#00BFB3`                                                                            |
| **Purple**           | Purple `#B4A0FF`                                                                          |
| **Orange**           | Orange `#F5841F`                                                                          |
| **Pink**             | Pink `#EE79A2`                                                                            |
| **Heading colour**   | White `#FFFFFF` (gradient text: white → gray-200 via `background-clip: text`)             |
| **Body text**        | Gray 300 `#9CA3AF`                                                                        |
| **Muted text**       | Gray 400 `#6B7280`                                                                        |

## Typography

| Element        | Value                                                        |
| -------------- | ------------------------------------------------------------ |
| **Font stack**  | `'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif`  |
| **Mono font**   | `'DM Mono', monospace`                                      |

## Accent Elements

| Element        | Value                                                                    |
| -------------- | ------------------------------------------------------------------------ |
| **Top bar**     | 4 px gradient strip: `linear-gradient(90deg, #1496FF, #73BE28, #00BFB3)` |

## Role Styles (Orgchart)

| Style | Color | Use for |
|-------|-------|---------|
| `[product]` | teal | PMs, product owners |
| `[engineering]` | blue | Engineers, tech leads |
| `[architecture]` | purple | Architects, PAs |
| `[management]` | green | VPs, directors, leads |
| `[support]` | orange | Compliance, ops, support functions |
| `[customer]` | pink | External partners, customers |

---

## Notes

- This is a dark-mode, card-based design language — replace values above with your corporate brand
- Colors are referenced by `slides/SKILL.md` and `slides/slide-content.md`
- Build scripts in `workspace/*/build-slides.py` embed these values as CSS variables

---

**Created by:** <user-name> powered by <model-name> — 2026-05-12
