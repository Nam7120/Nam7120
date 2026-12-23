# Design System & Direction (`Nam7120` — v4 Optical Instrument Monograph)

## Unslop 5-Line Direction

- **Product:** An original, `1280px` HiDPI bilingual (EN / VI) engineering monograph for `Nam7120` (District 1, Ho Chi Minh City, Vietnam), active since 2017 across 16 languages, real-time graphics pipelines, and AI operations.
- **Character:** Optical, architectural, enigmatic, understated.
- **World:** Darkroom precision instrument (Leica / Braun aesthetic) built from cool slate-indigo neutrals (`#6d7184`), muted Burnished Brass (`#c89b6e` dark / `#8f6236` light), and calm Mineral Sage (`#5ea98b` dark / `#2f7a5c` light).
- **Moments:** (1) Rotating machined optical aperture & `N7` monogram dial inside the `1280×356` masthead; (2) Two side-by-side live SMIL engineering schematics — **Monte Carlo ray-traced 3DGS optics** & **disaggregated prefill–decode token bus**; (3) Live oscilloscope pulse colophon footer.
- **Signature Detail:** Native `1280px` coordinate system with `0.75–1.25px` hairlines, radial `16`-tick calibration dial, and pure SVG SMIL motion (`<animate>`, `<animateMotion>`, `<animateTransform>`).

## Originality Guarantee

Zero red pixel-art grids, zero contribution-square face portraits, zero `git log` timeline clones, zero `git push` progress bars, zero generic stat/trophy widgets.

## Typography (100% GitHub CSP-Safe)

- **SF Pro Display (`Semibold` / `Medium`):** Local OTF → exact SVG `<path>` outlines (`scripts/sf_pro_paths.json`).
- **Be Vietnam Pro (`400`):** Inline subsetted WOFF2 Base64 (Latin + Vietnamese).
- **Cascadia Mono (`400` / `500`, `tabular-nums`):** Inline subsetted WOFF2 Base64.

## Rebuilding Assets

```bash
python scripts/build_svgs.py
```

## Credits

- Anti-slop discipline adapted from [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Iconography sourced from [Lucide](https://github.com/lucide-icons/lucide) (ISC license).
