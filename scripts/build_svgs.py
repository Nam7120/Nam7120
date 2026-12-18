#!/usr/bin/env python3
"""
Reproducible builder for Nam7120 GitHub Profile SVGs (v3 — Bilingual Technical Monograph).

Typography (100% GitHub CSP-safe):
- Display Wordmark, Section & Project Titles: Apple SF Pro Display (Semibold/Medium)
  converted from local OTF to exact SVG <path> outlines (scripts/sf_pro_paths.json).
- Bilingual Body Copy (EN / VI): Be Vietnam Pro (400 / 500), subsetted WOFF2 Base64.
- Technical Telemetry, Schematics & 16-Language Keycaps: Cascadia Mono (400 / 500),
  subsetted WOFF2 Base64 with tabular numerals.

Color System (Complementary Slate-Indigo + Burnished Ochre):
- Anchored to the ghost avatar pigment (#6d7184) paired with muted complementary
  Burnished Ochre (#c89b6e dark / #8f6236 light) restrained to <= 3% of pixels.
"""

from __future__ import annotations

import base64
import html
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SCRIPTS = ROOT / "scripts"
ASSETS.mkdir(parents=True, exist_ok=True)

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/128.0.0.0 Safari/537.36"
)

SF_PATHS = json.loads((SCRIPTS / "sf_pro_paths.json").read_text(encoding="utf-8"))

LUCIDE_ICONS = {
    "flask-conical": (
        '<path d="M14 2v6a2 2 0 0 0 .245.96l5.51 10.08A2 2 0 0 1 18 22H6'
        'a2 2 0 0 1-1.755-2.96l5.51-10.08A2 2 0 0 0 10 8V2"/>'
        '<path d="M6.453 15h11.094"/><path d="M8.5 2h7"/>'
    ),
    "boxes": (
        '<path d="M2.97 12.92A2 2 0 0 0 2 14.63v3.24a2 2 0 0 0 .97 1.71l3 1.8'
        'a2 2 0 0 0 2.06 0L12 19v-5.5l-5-3z"/>'
        '<path d="m7 16.5-4.74-2.85"/><path d="m7 16.5 5-3"/><path d="M7 16.5v5.17"/>'
        '<path d="M12 13.5V19l3.97 2.38a2 2 0 0 0 2.06 0l3-1.8a2 2 0 0 0 .97-1.71'
        'v-3.24a2 2 0 0 0-.97-1.71L17 10.5z"/>'
        '<path d="m17 16.5-5-3"/><path d="m17 16.5 4.74-2.85"/><path d="M17 16.5v5.17"/>'
        '<path d="M7.97 4.42A2 2 0 0 0 7 6.13v4.37l5 3 5-3V6.13a2 2 0 0 0-.97-1.71'
        'l-3-1.8a2 2 0 0 0-2.06 0z"/>'
        '<path d="M12 8 7.26 5.15"/><path d="m12 8 4.74-2.85"/><path d="M12 13.5V8"/>'
    ),
    "code-xml": (
        '<path d="m18 16 4-4-4-4"/><path d="m6 8-4 4 4 4"/><path d="m14.5 4-5 16"/>'
    ),
    "mail": (
        '<path d="m22 7-8.991 5.727a2 2 0 0 1-2.009 0L2 7"/>'
        '<rect x="2" y="4" width="20" height="16" rx="2"/>'
    ),
    "radio": (
        '<path d="M16.247 7.761a6 6 0 0 1 0 8.478"/>'
        '<path d="M19.075 4.933a10 10 0 0 1 0 14.134"/>'
        '<path d="M4.925 19.067a10 10 0 0 1 0-14.134"/>'
        '<path d="M7.753 16.239a6 6 0 0 1 0-8.478"/>'
        '<circle cx="12" cy="12" r="2"/>'
    ),
    "map-pin": (
        '<path d="M20 10c0 4.993-5.539 10.193-7.399 11.799a1 1 0 0 1-1.202 0'
        'C9.539 20.193 4 14.993 4 10a8 8 0 0 1 16 0"/>'
        '<circle cx="12" cy="10" r="3"/>'
    ),
    "chart-candlestick": (
        '<path d="M9 5v4"/><rect width="4" height="6" x="7" y="9" rx="1"/>'
        '<path d="M9 15v2"/><path d="M17 3v2"/>'
        '<rect width="4" height="8" x="15" y="5" rx="1"/><path d="M17 13v3"/>'
        '<path d="M3 3v16a2 2 0 0 0 2 2h16"/>'
    ),
}

# Authentic monochrome filled brand marks (Simple Icons, 24x24 viewBox)
BRAND_ICONS = {
    "bitcoin": (
        '<path d="M23.638 14.904c-1.602 6.43-8.113 10.34-14.542 8.736C2.67 22.05-1.244 15.525.362 9.105 '
        '1.962 2.67 8.475-1.243 14.9.358c6.43 1.605 10.342 8.115 8.738 14.548v-.002zm-6.35-4.613c.24-1.59-'
        '.974-2.45-2.64-3.03l.54-2.153-1.315-.33-.525 2.107c-.345-.087-.705-.167-1.064-.25l.526-2.127-'
        '1.32-.33-.54 2.165c-.285-.067-.565-.132-.84-.2l-1.815-.45-.35 1.407s.975.225.955.236c.535.136.'
        '63.486.615.766l-1.477 5.92c-.075.166-.24.406-.614.314.015.02-.96-.24-.96-.24l-.66 1.51 1.71.426.'
        '93.242-.54 2.19 1.32.327.54-2.17c.36.1.705.19 1.05.273l-.51 2.154 1.32.33.545-2.19c2.24.427 '
        '3.93.257 4.64-1.774.57-1.637-.03-2.58-1.217-3.196.854-.193 1.5-.76 1.68-1.93h.01zm-3.01 4.22c-'
        '.404 1.64-3.157.75-4.05.53l.72-2.9c.896.23 3.757.67 3.33 2.37zm.41-4.24c-.37 1.49-2.662.735-3.405.'
        '55l.654-2.64c.744.18 3.137.524 2.75 2.084v.006z"/>'
    ),
    "litecoin": (
        '<path d="M12 0a12 12 0 1012 12A12 12 0 0012 0zm-.2617 3.6777h2.584a.3425.3425 0 01.33.4356l-'
        '2.0312 6.918 1.9062-.582-.4082 1.3847-1.9238.5605-1.248 4.213h6.6757a.3425.3425 0 01.3282.4374l-'
        '.582 2a.4586.4586 0 01-.4395.3301H6.7324l1.7227-5.8223-1.9063.5801.42-1.3613 1.9101-.58 '
        '2.4219-8.1798a.4557.4557 0 01.4375-.334Z"/>'
    ),
}

THEMES = {
    "dark": {
        "surface": "#10141c",
        "surface_inset": "#0b0e15",
        "surface_keycap": "#151a24",
        "hairline": "#222836",
        "hairline_subtle": "#191e29",
        "top_highlight": "rgba(238, 240, 245, 0.07)",
        "dot_grid": "#6d7184",
        "dot_opacity": "0.14",
        "text_primary": "#eef0f5",
        "text_bio_en": "#c5ccdb",
        "text_secondary": "#a4acbd",
        "text_vi": "#828b9e",
        "text_muted": "#6d7184",     # Exact sampled pigment from ghost avatar
        "accent": "#c89b6e",         # Complementary Burnished Ochre (7.3:1 on #0d1117)
        "accent_soft": "rgba(200, 155, 110, 0.12)",
        "accent_border": "rgba(200, 155, 110, 0.42)",
        "bar_sys": "#c8d0df",
        "bar_gfx": "#6d7184",
        "bar_ai": "#c89b6e",
        "mkt_btc": "#c89b6e",
        "mkt_ltc": "#8e9bb5",
        "mkt_trade": "#5ea98b",
        "sheen": "rgba(238, 240, 245, 0.09)",
    },
    "light": {
        "surface": "#f8f9fb",
        "surface_inset": "#ffffff",
        "surface_keycap": "#f1f3f7",
        "hairline": "#dde2ec",
        "hairline_subtle": "#eaedf4",
        "top_highlight": "rgba(255, 255, 255, 0.9)",
        "dot_grid": "#6d7184",
        "dot_opacity": "0.18",
        "text_primary": "#111827",
        "text_bio_en": "#2b3342",
        "text_secondary": "#434c5e",
        "text_vi": "#5e677a",
        "text_muted": "#6d7184",
        "accent": "#8f6236",         # Complementary Deep Ochre (5.0:1 on #ffffff)
        "accent_soft": "rgba(143, 98, 54, 0.08)",
        "accent_border": "rgba(143, 98, 54, 0.40)",
        "bar_sys": "#334155",
        "bar_gfx": "#6d7184",
        "bar_ai": "#8f6236",
        "mkt_btc": "#8f6236",
        "mkt_ltc": "#52607a",
        "mkt_trade": "#2f7a5c",
        "sheen": "rgba(17, 24, 39, 0.05)",
    },
}

RESEARCH_ITEMS = [
    {
        "id": "R-01",
        "tag": "Vulkan · 3DGS",
        "title": "Sorting-Free Stochastic Ray-Traced 3D Gaussian Splatting & Relighting",
        "stages": ["3D Gaussians", "Stochastic Ray", "BVH / RT Core", "Relit Output"],
        "focus_idx": 1,
        "en": "Studying unbiased Monte Carlo ray sampling for relightable 3DGS to bypass per-frame global radix-sort bottlenecks.",
        "vi": "Nghiên cứu lấy mẫu tia Monte Carlo không cần sắp xếp cho 3DGS tái chiếu sáng động, giảm nút thắt radix-sort trên Vulkan/DX12.",
        "accent_bar": True,
    },
    {
        "id": "R-02",
        "tag": "MLSys · Inference",
        "title": "Disaggregated Prefill–Decode Serving with Sparse Self-Speculative Decoding",
        "stages": ["Prefill Pool", "2-Bit KV Quant", "Sparse Draft", "Decode SLO"],
        "focus_idx": 1,
        "en": "Benchmarking heterogeneous KV-cache quantization and activation-sparse drafting to keep multi-agent tail latency predictable.",
        "vi": "Thử nghiệm tách pha prefill–decode, lượng tử hóa KV-Cache 2-bit và suy đoán thưa nhằm giữ độ trễ ổn định cho hệ thống đa tác tử.",
        "accent_bar": False,
    },
]

PROJECTS = [
    {
        "idx": "01",
        "sf_key": "p1",
        "tags": ["C++20", "HLSL", "DX12"],
        "en": "Profiling Render Dependency Graph (RDG) passes, PSO pre-caching, and GPU-driven culling on dynamic lighting scenes.",
        "vi": "Phân tích hiệu năng Render Dependency Graph (RDG), tối ưu biên dịch PSO và cắt tỉa GPU-driven trên cảnh ánh sáng động.",
    },
    {
        "idx": "02",
        "sf_key": "p2",
        "tags": ["C++", "GLSL", "Vulkan"],
        "en": "Working with Vulkan RenderingDevice compute shaders, Forward+ light clustering, and native C++/Rust GDExtension bindings.",
        "vi": "Làm việc với compute shader trên RenderingDevice, phân cụm ánh sáng Forward+ và tích hợp native C++/Rust qua GDExtension.",
    },
    {
        "idx": "03",
        "sf_key": "p3",
        "tags": ["C++", "Python", "GLSL"],
        "en": "Writing custom OSL/GLSL shading nodes, BVH profiling scripts, and headless Python batch pipelines for asset validation.",
        "vi": "Viết node đổ bóng OSL/GLSL, kịch bản kiểm tra BVH và đường ống Python headless tự động hóa kiểm duyệt tài nguyên đồ họa.",
    },
    {
        "idx": "04",
        "sf_key": "p4",
        "tags": ["C++", "CUDA", "Python"],
        "en": "Evaluating PagedAttention block allocation, GGUF/AWQ quantization trade-offs, and local multi-model routing workloads.",
        "vi": "Đánh giá cơ chế bộ nhớ PagedAttention, cân bằng chất lượng lượng tử hóa GGUF/AWQ và điều phối đa mô hình cục bộ.",
    },
    {
        "idx": "05",
        "sf_key": "p5",
        "tags": ["Rust", "WGSL", "SPIR-V"],
        "en": "Experimenting with archetype ECS memory layouts, parallel system schedules, and portable WebGPU/Vulkan compute passes.",
        "vi": "Thử nghiệm bố cục bộ nhớ archetype ECS, lập lịch hệ thống song song bằng Rust và compute shader WGSL/SPIR-V đa nền tảng.",
    },
]

LANG_TIERS = [
    ("Systems & Native", ["C", "C++", "Rust", "Go", "C#"]),
    ("App & Automation", ["Python", "TypeScript", "JavaScript"]),
    ("Graphics & Shaders", ["GLSL", "HLSL"]),
    ("Shell, Data & Web", ["Bash", "PowerShell", "Lua", "SQL", "HTML", "CSS"]),
]

RUNTIME_ROWS = [
    ("Graphics APIs", "Vulkan · DX12 · WebGPU · OpenGL"),
    ("Compute & AI", "CUDA · ONNX · vLLM · MCP"),
    ("Systems & OS", "Linux · eBPF · Docker · Git"),
    ("Visual Craft", "Shaders · SVG · Typography"),
]

CHIPS = [
    ("chip-email", "mail", "nam7120.dev@gmail.com", 192, True),
    ("chip-discord", "radio", "Discord · Early Era", 172, False),
    ("chip-country", "map-pin", "Vietnam · Since 2017", 180, False),
]


def fetch_bytes(url: str) -> bytes:
    last_err: Exception | None = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=15) as resp:
                return resp.read()
        except Exception as exc:
            last_err = exc
    raise RuntimeError(f"Failed fetching {url}: {last_err}")


def fetch_subset_font_css(family_query: str, family_name: str, weight: int, text: str) -> str:
    unique_chars = "".join(sorted(set(text)))
    url = (
        f"https://fonts.googleapis.com/css2?family={family_query}:wght@{weight}"
        f"&text={urllib.parse.quote(unique_chars)}&display=block"
    )
    css = fetch_bytes(url).decode("utf-8")
    # Google Fonts may return multiple @font-face blocks (e.g. vietnamese + latin)
    blocks = re.findall(r"@font-face\s*\{[^}]+\}", css, flags=re.S)
    if not blocks:
        raise RuntimeError(f"No @font-face blocks for {family_name} {weight}")
    out_blocks = []
    for blk in blocks:
        m_url = re.search(r"url\((https://[^)]+)\)\s*format\(['\"]woff2['\"]\)", blk)
        if not m_url:
            continue
        woff2 = fetch_bytes(m_url.group(1))
        b64 = base64.b64encode(woff2).decode("ascii")
        m_ur = re.search(r"unicode-range:\s*([^;]+);", blk)
        ur_str = f"unicode-range:{m_ur.group(1)};" if m_ur else ""
        out_blocks.append(
            f"@font-face{{font-family:'{family_name}';font-style:normal;"
            f"font-weight:{weight};src:url(data:font/woff2;base64,{b64}) format('woff2');{ur_str}}}"
        )
    return "".join(out_blocks)


def sf_width(key: str) -> float:
    meta = SF_PATHS[key]
    return round(meta["x2"] - meta["x1"], 2)


def sf_path(key: str, x: float, y: float, fill: str) -> str:
    meta = SF_PATHS[key]
    tx = round(x - meta["x1"], 2)
    return f'<path d="{meta["d"]}" transform="translate({tx},{y})" fill="{fill}"/>'


def icon_svg(name: str, x: float, y: float, size: float, stroke: str, stroke_width: float = 1.5) -> str:
    scale = size / 24.0
    sw = round(stroke_width / scale, 2)
    return (
        f'<g transform="translate({x},{y}) scale({scale:.4f})" '
        f'fill="none" stroke="{stroke}" stroke-width="{sw}" '
        f'stroke-linecap="round" stroke-linejoin="round">'
        f"{LUCIDE_ICONS[name]}</g>"
    )


def keycap_pill(x: float, y: float, text: str, t: dict, height: int = 22, font_size: float = 11.0, pad_x: int = 8) -> tuple[str, float]:
    """Render a machined monospace keycap pill and return (svg_str, width)."""
    # Cascadia Mono character width at 11px is ~6.62px
    cw = font_size * 0.605
    w = round(len(text) * cw + pad_x * 2)
    ty = round(y + height * 0.68, 1)
    svg = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{height}" rx="4" '
        f'fill="{t["surface_keycap"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
        f'<text x="{x + pad_x}" y="{ty}" class="mono" font-size="{font_size}" '
        f'font-weight="400" fill="{t["text_primary"]}">{html.escape(text)}</text>'
    )
    return svg, w


def build_masthead(theme_name: str, font_css: str) -> str:
    t = THEMES[theme_name]
    w, h = 848, 256
    # Subtle drafting dot pattern across masthead surface
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="mh-title mh-desc">
  <title id="mh-title">Nam7120 — Systems, Graphics, and AI Operations Engineer</title>
  <desc id="mh-desc">Bilingual engineering profile masthead for Nam7120 based in Vietnam, active since 2017 across 16 languages.</desc>
  <defs>
    <style>
      {font_css}
      .body {{ font-family: 'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
      .mono {{ font-family: 'Cascadia Mono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
    </style>
    <pattern id="dotgrid-{theme_name}" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="1" r="0.8" fill="{t['dot_grid']}" opacity="{t['dot_opacity']}"/>
    </pattern>
  </defs>

  <!-- Machined outer frame -->
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1"/>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="url(#dotgrid-{theme_name})"/>
  <!-- Quiet 1px top specular highlight (no glow) -->
  <line x1="12" y1="1.5" x2="{w - 12}" y2="1.5" stroke="{t['top_highlight']}" stroke-width="1"/>

  <!-- Signature complementary ochre hairline mark -->
  <rect x="28" y="24" width="36" height="2" rx="1" fill="{t['accent']}"/>

  <!-- Left: SF Pro Display Semibold wordmark + Bilingual understated monograph bio -->
  {sf_path("wordmark", 28, 76, t["text_primary"])}

  <text x="28" y="110" class="body" font-size="13.5" font-weight="400" fill="{t['text_bio_en']}">Independent engineer working across systems, real-time graphics,</text>
  <text x="28" y="130" class="body" font-size="13.5" font-weight="400" fill="{t['text_bio_en']}">and AI operations since 2017. Focused on underlying runtimes,</text>
  <text x="28" y="150" class="body" font-size="13.5" font-weight="400" fill="{t['text_bio_en']}">GPU pipelines, and practical engineering tooling.</text>

  <line x1="28" y1="168" x2="520" y2="168" stroke="{t['hairline_subtle']}" stroke-width="1"/>

  <text x="28" y="190" class="body" font-size="12.5" font-weight="400" fill="{t['text_vi']}">Kỹ sư độc lập hoạt động từ 2017 trong mảng hạ tầng hệ thống,</text>
  <text x="28" y="210" class="body" font-size="12.5" font-weight="400" fill="{t['text_vi']}">đồ họa thời gian thực và vận hành AI. Ưu tiên đi sâu vào bản chất</text>
  <text x="28" y="230" class="body" font-size="12.5" font-weight="400" fill="{t['text_vi']}">kiến trúc, hiệu năng thực tế và tính bền vững của hệ thống.</text>

  <!-- Right: Machined Telemetry Spec Module -->
  <g transform="translate(556, 24)">
    <rect x="0.5" y="0.5" width="263" height="207" rx="8" fill="{t['surface_inset']}" stroke="{t['hairline']}" stroke-width="1"/>

    <text x="16" y="30" class="mono" font-size="11.5" font-weight="400" fill="{t['text_muted']}">Country</text>
    <text x="248" y="30" class="mono" font-size="11.5" font-weight="500" fill="{t['text_primary']}" text-anchor="end">Vietnam</text>
    <line x1="16" y1="42.5" x2="248" y2="42.5" stroke="{t['hairline_subtle']}" stroke-width="1"/>

    <text x="16" y="62" class="mono" font-size="11.5" font-weight="400" fill="{t['text_muted']}">Active</text>
    <text x="248" y="62" class="mono" font-size="11.5" font-weight="400" fill="{t['text_secondary']}" text-anchor="end">2017 — Present</text>
    <line x1="16" y1="74.5" x2="248" y2="74.5" stroke="{t['hairline_subtle']}" stroke-width="1"/>

    <text x="16" y="94" class="mono" font-size="11.5" font-weight="400" fill="{t['text_muted']}">Discord</text>
    <text x="248" y="94" class="mono" font-size="11.5" font-weight="400" fill="{t['text_secondary']}" text-anchor="end">Early Era (OG)</text>
    <line x1="16" y1="106.5" x2="248" y2="106.5" stroke="{t['hairline_subtle']}" stroke-width="1"/>

    <text x="16" y="126" class="mono" font-size="11.5" font-weight="400" fill="{t['text_muted']}">Languages</text>
    <text x="248" y="126" class="mono" font-size="11.5" font-weight="400" fill="{t['text_secondary']}" text-anchor="end"><tspan fill="{t['accent']}" font-weight="500">16</tspan> across 4 tiers</text>
    <line x1="16" y1="138.5" x2="248" y2="138.5" stroke="{t['hairline_subtle']}" stroke-width="1"/>

    <!-- Precision Domain Distribution Bar (40% Sys / 35% Gfx / 25% AI) -->
    <text x="16" y="158" class="mono" font-size="10.5" font-weight="400" fill="{t['text_muted']}">Domain weight</text>
    <text x="248" y="158" class="mono" font-size="10.5" font-weight="400" fill="{t['text_muted']}" text-anchor="end">40 / 35 / 25</text>

    <!-- Total bar width = 232px (x=16..248), 2px gaps -->
    <rect x="16" y="168" width="91" height="4" rx="1.5" fill="{t['bar_sys']}"/>
    <rect x="109" y="168" width="80" height="4" rx="1.5" fill="{t['bar_gfx']}"/>
    <rect x="191" y="168" width="57" height="4" rx="1.5" fill="{t['bar_ai']}"/>

    <!-- Bar legend -->
    <rect x="16" y="184" width="6" height="6" rx="1" fill="{t['bar_sys']}"/>
    <text x="27" y="191" class="mono" font-size="10.5" font-weight="400" fill="{t['text_muted']}">Sys</text>

    <rect x="92" y="184" width="6" height="6" rx="1" fill="{t['bar_gfx']}"/>
    <text x="103" y="191" class="mono" font-size="10.5" font-weight="400" fill="{t['text_muted']}">Gfx</text>

    <rect x="168" y="184" width="6" height="6" rx="1" fill="{t['bar_ai']}"/>
    <text x="179" y="191" class="mono" font-size="10.5" font-weight="400" fill="{t['text_muted']}">AI Ops</text>
  </g>
</svg>
'''


def build_research(theme_name: str, font_css: str) -> str:
    t = THEMES[theme_name]
    w, h = 848, 344
    cards = []

    for i, item in enumerate(RESEARCH_ITEMS):
        cy = 40 + i * 156
        ch = 144
        bar_color = t["accent"] if item["accent_bar"] else t["text_muted"]

        # Build 4-node orthographic engineering pipeline schematic inside x=24..824
        # 4 boxes width=176 each, 3 connectors width=32 each => 4*176 + 3*32 = 800 exact!
        pipe_parts = []
        bx = 24
        by = 46
        bw = 176
        bh = 28
        gap = 32
        for si, stage in enumerate(item["stages"]):
            is_focus = si == item["focus_idx"]
            fill = t["accent_soft"] if is_focus else t["surface_inset"]
            stroke = t["accent_border"] if is_focus else t["hairline"]
            txt_fill = t["accent"] if is_focus else t["text_secondary"]
            fw = "500" if is_focus else "400"
            pipe_parts.append(
                f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="4" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="1"/>'
                f'<text x="{bx + bw / 2}" y="{by + 18}" class="mono" font-size="11" '
                f'font-weight="{fw}" fill="{txt_fill}" text-anchor="middle">{html.escape(stage)}</text>'
            )
            if si < len(item["stages"]) - 1:
                lx0 = bx + bw + 4
                lx1 = bx + bw + gap - 5
                ly = by + bh / 2
                pipe_parts.append(
                    f'<line x1="{lx0}" y1="{ly}" x2="{lx1}" y2="{ly}" stroke="{t["text_muted"]}" stroke-width="1" opacity="0.7"/>'
                    f'<path d="M{lx1 - 4} {ly - 3} L{lx1} {ly} L{lx1 - 4} {ly + 3}" fill="none" stroke="{t["text_muted"]}" stroke-width="1" opacity="0.7"/>'
                )
            bx += bw + gap

        cards.append(f'''
  <g transform="translate(0, {cy})">
    <rect x="0.5" y="0.5" width="{w - 1}" height="{ch - 1}" rx="10" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1"/>
    <rect x="1" y="16" width="2" height="{ch - 32}" rx="1" fill="{bar_color}"/>

    <!-- Top header row -->
    <text x="24" y="29" class="mono" font-size="11.5" font-weight="500" fill="{bar_color}">{item['id']}</text>
    <text x="64" y="29" class="body" font-size="13.5" font-weight="500" fill="{t['text_primary']}">{html.escape(item['title'])}</text>
    <text x="{w - 24}" y="29" class="mono" font-size="11" font-weight="400" fill="{t['text_muted']}" text-anchor="end">{html.escape(item['tag'])}</text>

    <!-- Orthographic engineering pipeline diagram -->
    {"".join(pipe_parts)}

    <!-- Bilingual concise technical description -->
    <text x="24" y="102" class="body" font-size="12.5" font-weight="400" fill="{t['text_secondary']}">{html.escape(item['en'])}</text>
    <text x="24" y="124" class="body" font-size="12" font-weight="400" fill="{t['text_vi']}">{html.escape(item['vi'])}</text>
  </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="res-title res-desc">
  <title id="res-title">Frontier Research — Real-Time Graphics and AI Inference</title>
  <desc id="res-desc">Two active 2026 research areas: sorting-free stochastic ray-traced 3D Gaussian Splatting and disaggregated LLM prefill-decode serving.</desc>
  <defs>
    <style>
      {font_css}
      .body {{ font-family: 'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
      .mono {{ font-family: 'Cascadia Mono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
    </style>
  </defs>

  <!-- Section header -->
  {icon_svg("flask-conical", 0, 5, 16, t["text_muted"], 1.5)}
  {sf_path("sec_research", 26, 19, t["text_primary"])}
  <text x="{round(26 + sf_width('sec_research') + 14, 1)}" y="19" class="body" font-size="12" font-weight="400" fill="{t['text_muted']}">/  Nghiên cứu chuyên sâu</text>
  <text x="{w}" y="19" class="mono" font-size="11" font-weight="400" fill="{t['text_muted']}" text-anchor="end">2026 Focus</text>

  {"".join(cards)}
</svg>
'''


def build_projects(theme_name: str, font_css: str) -> str:
    t = THEMES[theme_name]
    w = 848
    row_h = 88
    top_y = 40
    box_h = row_h * len(PROJECTS)
    h = top_y + box_h + 4

    rows_svg = []
    for i, proj in enumerate(PROJECTS):
        ry = i * row_h
        idx_color = t["accent"] if i == 0 else t["text_muted"]
        row_parts = [f'<g transform="translate(0, {ry})">']
        if i > 0:
            row_parts.append(
                f'  <line x1="20" y1="0.5" x2="{w - 20}" y2="0.5" stroke="{t["hairline_subtle"]}" stroke-width="1"/>'
            )
        if i == 0:
            row_parts.append(
                f'  <rect x="1" y="16" width="2" height="{row_h - 32}" rx="1" fill="{t["accent"]}"/>'
            )
        row_parts.append(
            f'  <text x="24" y="30" class="mono" font-size="11.5" font-weight="500" fill="{idx_color}">{proj["idx"]}</text>'
        )
        row_parts.append(
            f'  {sf_path(proj["sf_key"], 56, 30, t["text_primary"])}'
        )

        # Right-aligned tech keycaps (build right-to-left cleanly)
        rx_cursor = w - 24
        for tag in reversed(proj["tags"]):
            cw = 10.5 * 0.605
            pw = round(len(tag) * cw + 14)
            rx_cursor -= pw
            pill_svg, _ = keycap_pill(rx_cursor, 14, tag, t, height=20, font_size=10.5, pad_x=7)
            row_parts.append(f"  {pill_svg}")
            rx_cursor -= 6

        row_parts.append(
            f'  <text x="56" y="54" class="body" font-size="12.5" font-weight="400" fill="{t["text_secondary"]}">{html.escape(proj["en"])}</text>'
        )
        row_parts.append(
            f'  <text x="56" y="74" class="body" font-size="12" font-weight="400" fill="{t["text_vi"]}">{html.escape(proj["vi"])}</text>'
        )
        row_parts.append("</g>")
        rows_svg.append("\n".join(row_parts))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="prj-title prj-desc">
  <title id="prj-title">Complex Systems and Engine Work</title>
  <desc id="prj-desc">Five complex game and technology ecosystems: Unreal Engine 5, Godot Engine, Blender, vLLM and llama.cpp, and Bevy and wgpu.</desc>
  <defs>
    <style>
      {font_css}
      .body {{ font-family: 'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
      .mono {{ font-family: 'Cascadia Mono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
    </style>
  </defs>

  <!-- Section header -->
  {icon_svg("boxes", 0, 5, 16, t["text_muted"], 1.5)}
  {sf_path("sec_projects", 26, 19, t["text_primary"])}
  <text x="{round(26 + sf_width('sec_projects') + 14, 1)}" y="19" class="body" font-size="12" font-weight="400" fill="{t['text_muted']}">/  Hệ sinh thái &amp; mã nguồn phức tạp</text>
  <text x="{w}" y="19" class="mono" font-size="11" font-weight="400" fill="{t['text_muted']}" text-anchor="end">05 Ecosystems</text>

  <!-- Architectural dossier frame -->
  <g transform="translate(0, {top_y})">
    <rect x="0.5" y="0.5" width="{w - 1}" height="{box_h - 1}" rx="10" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1"/>
    {"".join(rows_svg)}
  </g>
</svg>
'''


def build_stack(theme_name: str, font_css: str) -> str:
    t = THEMES[theme_name]
    w = 848
    top_y = 40
    panel_h = 196
    h = top_y + panel_h + 4
    left_w = 504
    right_x = 520
    right_w = 328

    # Left panel: 16 languages as machined keycaps across 4 rows
    lang_svg = []
    for i, (tier, langs) in enumerate(LANG_TIERS):
        ry = 22 + i * 44
        if i > 0:
            lang_svg.append(
                f'<line x1="20" y1="{ry - 10.5}" x2="{left_w - 20}" y2="{ry - 10.5}" stroke="{t["hairline_subtle"]}" stroke-width="1"/>'
            )
        lang_svg.append(
            f'<text x="20" y="{ry + 16}" class="body" font-size="12" font-weight="400" fill="{t["text_muted"]}">{html.escape(tier)}</text>'
        )
        px = 152
        for lang in langs:
            pill, pw = keycap_pill(px, ry, lang, t, height=24, font_size=11.0, pad_x=8)
            lang_svg.append(pill)
            px += pw + 6

    # Right panel: Core Runtimes & Tooling
    rt_svg = []
    for i, (cat, vals) in enumerate(RUNTIME_ROWS):
        ry = 22 + i * 44
        if i > 0:
            rt_svg.append(
                f'<line x1="20" y1="{ry - 10.5}" x2="{right_w - 20}" y2="{ry - 10.5}" stroke="{t["hairline_subtle"]}" stroke-width="1"/>'
            )
        rt_svg.append(
            f'<text x="20" y="{ry + 6}" class="mono" font-size="10.5" font-weight="400" fill="{t["text_muted"]}">{html.escape(cat)}</text>'
        )
        toks = [v.strip() for v in vals.split("·")]
        sep = f'<tspan fill="{t["text_muted"]}"> · </tspan>'
        markup = sep.join(html.escape(tok) for tok in toks)
        rt_svg.append(
            f'<text x="20" y="{ry + 24}" class="mono" font-size="11.5" font-weight="400" fill="{t["text_primary"]}">{markup}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="stk-title stk-desc">
  <title id="stk-title">Language and Runtime Architecture</title>
  <desc id="stk-desc">16 programming and shader languages grouped into 4 tiers alongside graphics, compute, and systems runtimes.</desc>
  <defs>
    <style>
      {font_css}
      .body {{ font-family: 'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
      .mono {{ font-family: 'Cascadia Mono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
    </style>
  </defs>

  <!-- Section header -->
  {icon_svg("code-xml", 0, 5, 16, t["text_muted"], 1.5)}
  {sf_path("sec_stack", 26, 19, t["text_primary"])}
  <text x="{round(26 + sf_width('sec_stack') + 14, 1)}" y="19" class="body" font-size="12" font-weight="400" fill="{t['text_muted']}">/  Ngôn ngữ &amp; hạ tầng kỹ thuật</text>
  <text x="{w}" y="19" class="mono" font-size="11" font-weight="400" fill="{t['text_muted']}" text-anchor="end"><tspan fill="{t['accent']}" font-weight="500">16</tspan> Languages</text>

  <!-- Asymmetric 2-panel split -->
  <g transform="translate(0, {top_y})">
    <rect x="0.5" y="0.5" width="{left_w - 1}" height="{panel_h - 1}" rx="10" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1"/>
    {"".join(lang_svg)}
  </g>

  <g transform="translate({right_x}, {top_y})">
    <rect x="0.5" y="0.5" width="{right_w - 1}" height="{panel_h - 1}" rx="10" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1"/>
    {"".join(rt_svg)}
  </g>
</svg>
'''


def brand_icon_svg(name: str, x: float, y: float, size: float, fill: str) -> str:
    scale = size / 24.0
    return f'<g transform="translate({x},{y}) scale({scale:.4f})" fill="{fill}">{BRAND_ICONS[name]}</g>'


def build_market_chip(theme_name: str, font_css: str, kind: str) -> str:
    """Build a restrained, CSS-animated market telemetry chip (BTC Nam / LTC Nam / Trading Nam)."""
    t = THEMES[theme_name]
    h = 32
    if kind == "btc":
        w, label, color, delay = 148, "BTC Nam", t["mkt_btc"], "0s"
        icon_markup = brand_icon_svg("bitcoin", 11, 9, 14, color)
        # Micro-sparkline on right (x=96..134)
        spark_d = "M96 20 L103 18 L108 21 L115 14 L121 16 L128 11 L134 12"
        viz_markup = f'''
  <path d="{spark_d}" fill="none" stroke="{t['hairline']}" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round"/>
  <path class="spark" d="{spark_d}" fill="none" stroke="{color}" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round"/>
  <circle class="dot" cx="134" cy="12" r="2" fill="{color}"/>'''
    elif kind == "ltc":
        w, label, color, delay = 148, "LTC Nam", t["mkt_ltc"], "1.1s"
        icon_markup = brand_icon_svg("litecoin", 11, 9, 14, color)
        spark_d = "M96 19 L102 15 L109 17 L116 15 L122 12 L128 14 L134 11"
        viz_markup = f'''
  <path d="{spark_d}" fill="none" stroke="{t['hairline']}" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round"/>
  <path class="spark" d="{spark_d}" fill="none" stroke="{color}" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round"/>
  <circle class="dot" cx="134" cy="11" r="2" fill="{color}"/>'''
    else:
        w, label, color, delay = 176, "Trading Nam", t["mkt_trade"], "2.2s"
        icon_markup = icon_svg("chart-candlestick", 11, 9, 14, color, 1.5)
        # 5 miniature architectural candlesticks on right (x=124..162)
        viz_markup = f'''
  <g class="candles" stroke-linecap="round">
    <g class="c1">
      <line x1="126" y1="12" x2="126" y2="22" stroke="{t['text_muted']}" stroke-width="1"/>
      <rect x="124.5" y="14.5" width="3" height="5" rx="0.75" fill="{t['text_muted']}"/>
    </g>
    <g class="c2">
      <line x1="134" y1="10" x2="134" y2="21" stroke="{color}" stroke-width="1"/>
      <rect x="132.5" y="12.5" width="3" height="6" rx="0.75" fill="{color}"/>
    </g>
    <g class="c3">
      <line x1="142" y1="13" x2="142" y2="22" stroke="{t['text_muted']}" stroke-width="1"/>
      <rect x="140.5" y="15" width="3" height="4.5" rx="0.75" fill="{t['text_muted']}"/>
    </g>
    <g class="c4">
      <line x1="150" y1="9" x2="150" y2="20" stroke="{color}" stroke-width="1"/>
      <rect x="148.5" y="11" width="3" height="6.5" rx="0.75" fill="{color}"/>
    </g>
    <g class="c5">
      <line x1="158" y1="8" x2="158" y2="18" stroke="{color}" stroke-width="1"/>
      <rect x="156.5" y="10" width="3" height="5.5" rx="0.75" fill="{color}"/>
    </g>
  </g>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}">
  <defs>
    <clipPath id="clip-{kind}-{theme_name}">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="5"/>
    </clipPath>
    <linearGradient id="sheen-{kind}-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['sheen']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['sheen']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['sheen']}" stop-opacity="0"/>
    </linearGradient>
    <style>
      {font_css}
      .mono {{ font-family: 'Cascadia Mono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
      .sheen {{
        animation: sweep 6.4s cubic-bezier(0.22, 1, 0.36, 1) {delay} infinite;
      }}
      .spark {{
        stroke-dasharray: 56;
        stroke-dashoffset: 56;
        animation: draw 4.8s cubic-bezier(0.22, 1, 0.36, 1) {delay} infinite;
      }}
      .dot {{
        animation: pulse 4.8s ease-in-out {delay} infinite;
      }}
      .c1 {{ animation: bob 4.2s ease-in-out 0.0s infinite; }}
      .c2 {{ animation: bob 4.2s ease-in-out 0.5s infinite; }}
      .c3 {{ animation: bob 4.2s ease-in-out 1.0s infinite; }}
      .c4 {{ animation: bob 4.2s ease-in-out 1.5s infinite; }}
      .c5 {{ animation: bob 4.2s ease-in-out 2.0s infinite; }}
      @keyframes sweep {{
        0%, 62% {{ transform: translateX(-60px); opacity: 0; }}
        70% {{ opacity: 1; }}
        92% {{ transform: translateX({w + 40}px); opacity: 1; }}
        100% {{ transform: translateX({w + 40}px); opacity: 0; }}
      }}
      @keyframes draw {{
        0% {{ stroke-dashoffset: 56; opacity: 0.25; }}
        42%, 82% {{ stroke-dashoffset: 0; opacity: 1; }}
        100% {{ stroke-dashoffset: 0; opacity: 0.35; }}
      }}
      @keyframes pulse {{
        0%, 35% {{ opacity: 0.25; }}
        50%, 80% {{ opacity: 1; }}
        100% {{ opacity: 0.25; }}
      }}
      @keyframes bob {{
        0%, 100% {{ transform: translateY(0px); }}
        50% {{ transform: translateY(-1.4px); }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .sheen, .spark, .dot, .c1, .c2, .c3, .c4, .c5 {{ animation: none; stroke-dashoffset: 0; opacity: 1; }}
        .sheen {{ opacity: 0; }}
      }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="6" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1"/>
  <g clip-path="url(#clip-{kind}-{theme_name})">
    <rect class="sheen" x="0" y="0" width="44" height="{h}" fill="url(#sheen-{kind}-{theme_name})" transform="skewX(-18)"/>
  </g>
  {icon_markup}
  <text x="33" y="20" class="mono" font-size="11.5" font-weight="400" fill="{t['text_primary']}">{html.escape(label)}</text>
  {viz_markup}
</svg>
'''


def build_chip(theme_name: str, font_css: str, icon_name: str, label: str, width: int, is_primary: bool) -> str:
    t = THEMES[theme_name]
    h = 32
    icon_color = t["accent"] if is_primary else t["text_muted"]
    text_color = t["text_primary"] if is_primary else t["text_secondary"]
    border_color = t["accent_border"] if is_primary else t["hairline"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}" role="img" aria-label="{html.escape(label)}">
  <defs>
    <style>
      {font_css}
      .mono {{ font-family: 'Cascadia Mono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
    </style>
  </defs>
  <rect x="0.5" y="0.5" width="{width - 1}" height="{h - 1}" rx="6" fill="{t['surface']}" stroke="{border_color}" stroke-width="1"/>
  {icon_svg(icon_name, 11, 9, 14, icon_color, 1.5)}
  <text x="33" y="20" class="mono" font-size="11.5" font-weight="400" fill="{text_color}">{html.escape(label)}</text>
</svg>
'''


def main() -> None:
    # Remove any old v1/v2 SVG files so assets/ stays spotless
    for old in ASSETS.glob("*.svg"):
        old.unlink()

    body_400_chars = (
        "Independent engineer working across systems, real-time graphics, and AI operations since 2017. "
        "Focused on underlying runtimes, GPU pipelines, and practical engineering tooling."
        "Kỹ sư độc lập hoạt động từ 2017 trong mảng hạ tầng hệ thống, đồ họa thời gian thực và vận hành AI. "
        "Ưu tiên đi sâu vào bản chất kiến trúc, hiệu năng thực tế và tính bền vững của hệ thống."
        "/ Nghiên cứu chuyên sâu Hệ sinh thái & mã nguồn phức tạp Ngôn ngữ & hạ tầng kỹ thuật"
        + "".join(r["en"] + r["vi"] for r in RESEARCH_ITEMS)
        + "".join(p["en"] + p["vi"] for p in PROJECTS)
        + "".join(tier for tier, _ in LANG_TIERS)
    )
    body_500_chars = "".join(r["title"] for r in RESEARCH_ITEMS)
    mono_400_chars = (
        "Country Vietnam Active 2017 — Present Discord Early Era (OG) Languages 16 across 4 tiers "
        "Domain weight 40 / 35 / 25 Sys Gfx AI Ops 2026 Focus 05 Ecosystems 16 Languages"
        + "".join(r["id"] + r["tag"] + "".join(r["stages"]) for r in RESEARCH_ITEMS)
        + "".join(p["idx"] + "".join(p["tags"]) for p in PROJECTS)
        + "".join("".join(ls) for _, ls in LANG_TIERS)
        + "".join(c + v for c, v in RUNTIME_ROWS)
        + "".join(lbl for _, _, lbl, _, _ in CHIPS)
        + "BTC Nam LTC Nam Trading Nam"
    )
    mono_500_chars = "Vietnam16R-01R-02Stochastic Ray2-Bit KV Quant0102030405"

    print("Fetching subsetted Be Vietnam Pro (EN+VI) and Cascadia Mono WOFF2 fonts...")
    css_body_400 = fetch_subset_font_css("Be+Vietnam+Pro", "Be Vietnam Pro", 400, body_400_chars)
    css_body_500 = fetch_subset_font_css("Be+Vietnam+Pro", "Be Vietnam Pro", 500, body_500_chars)
    css_mono_400 = fetch_subset_font_css("Cascadia+Mono", "Cascadia Mono", 400, mono_400_chars)
    css_mono_500 = fetch_subset_font_css("Cascadia+Mono", "Cascadia Mono", 500, mono_500_chars)

    mast_css = css_body_400 + css_mono_400 + css_mono_500
    res_css = css_body_400 + css_body_500 + css_mono_400 + css_mono_500
    proj_css = css_body_400 + css_mono_400 + css_mono_500
    stack_css = css_body_400 + css_mono_400 + css_mono_500

    for theme in ("dark", "light"):
        (ASSETS / f"masthead-{theme}.svg").write_text(build_masthead(theme, mast_css), encoding="utf-8")
        (ASSETS / f"research-{theme}.svg").write_text(build_research(theme, res_css), encoding="utf-8")
        (ASSETS / f"projects-{theme}.svg").write_text(build_projects(theme, proj_css), encoding="utf-8")
        (ASSETS / f"stack-{theme}.svg").write_text(build_stack(theme, stack_css), encoding="utf-8")
        for slug, icon, label, width, is_primary in CHIPS:
            (ASSETS / f"{slug}-{theme}.svg").write_text(
                build_chip(theme, css_mono_400, icon, label, width, is_primary),
                encoding="utf-8",
            )
        for kind in ("btc", "ltc", "trading"):
            (ASSETS / f"chip-{kind}-{theme}.svg").write_text(
                build_market_chip(theme, css_mono_400, kind),
                encoding="utf-8",
            )

    total = 0
    for svg in sorted(ASSETS.glob("*.svg")):
        sz = svg.stat().st_size
        total += sz
        print(f"  wrote {svg.name:26s} {sz:6d} bytes")
    print(f"Done. {len(list(ASSETS.glob('*.svg')))} SVG assets ({total / 1024:.1f} KB total).")


if __name__ == "__main__":
    main()
