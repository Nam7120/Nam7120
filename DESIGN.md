# Design System & Direction (`Nam7120` — v3 Bilingual Technical Monograph)

## Unslop 5-Line Direction

- **Product:** A bilingual (EN / VI) engineering monograph for `Nam7120` (Vietnam), active since 2017 across 16 languages, real-time graphics pipelines, complex game/compute ecosystems, and applied AI operations.
- **Character:** Grounded, architectural, understated.
- **World:** Darkroom precision instrument & SIGGRAPH/MLSys technical specification sheet anchored to the ghost avatar's cool slate-indigo pigment (`#6d7184`).
- **Moments:** (1) Machined masthead with drafting dot-grid, bilingual bio, telemetry module (`Country: Vietnam`), and 40/35/25 domain allocation bar; (2) Two orthographic engineering pipeline diagrams for 2026 frontier research (`3DGS` & `Disaggregated Inference`); (3) 5-ecosystem dossier (`Unreal Engine 5`, `Godot`, `Blender`, `vLLM / llama.cpp`, `Bevy / wgpu`); (4) Asymmetric 16-language keycap & runtime matrix.
- **Signature Detail:** A `36px × 2px` complementary Burnished Ochre mark (`#c89b6e` dark / `#8f6236` light), echoed quietly on focal pipeline stages, row `01` accent rail, and primary email contact.

## Typography (100% GitHub CSP-Safe)

| Role | Family | Delivery |
| :--- | :--- | :--- |
| Wordmark, Section & Engine Titles | **SF Pro Display** (`Semibold` / `Medium`) | Exported from local `.otf` to SVG `<path>` outlines ([sf_pro_paths.json](scripts/sf_pro_paths.json)) |
| Bilingual EN / VI Prose | **Be Vietnam Pro** (`400`, `500`) | Character-subsetted inline Base64 WOFF2 (Latin + Vietnamese) |
| Specs, Pipelines & Keycaps | **Cascadia Mono** (`400`, `500`, `tabular-nums`) | Character-subsetted inline Base64 WOFF2 |

## Rebuilding Assets

```bash
python scripts/build_svgs.py
```

## Credits

- Anti-slop workflow adapted from [unslop](https://github.com/heydamir/unslop) by Damir Sokolovsky ([@heydamir](https://x.com/heydamir)), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
- Iconography sourced from [Lucide](https://github.com/lucide-icons/lucide) (`16px` / `14px`, `1.5px` stroke, ISC license).
- Checklist cross-referenced with [ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill).
