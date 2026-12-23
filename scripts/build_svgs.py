#!/usr/bin/env python3
"""
Reproducible builder for Nam7120 GitHub Profile SVGs (v4 — Optical Instrument Monograph).

Original architecture (1280px master width for HiDPI sharpness):
- Zero pixel-art grids, zero generic card walls, zero copied templates.
- Native SVG SMIL animations (<animate>, <animateMotion>, <animateTransform>)
  so motion runs reliably inside GitHub README <img> tags even when OS
  prefers-reduced-motion freezes CSS @keyframes.
- Typography:
  * Display wordmark, monogram & headings: Apple SF Pro Display (Semibold/Medium)
    exported from local OTF to exact SVG <path> outlines (scripts/sf_pro_paths.json).
  * Bilingual prose (EN / VI): Be Vietnam Pro (400 / 500), subsetted WOFF2 Base64.
  * Specs, pipelines & keycaps: Cascadia Mono (400 / 500, tabular-nums), subsetted WOFF2.
"""

from __future__ import annotations

import base64
import html
import json
import math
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

# Crisp open-stroke monochrome icons (24x24 viewBox)
ICONS = {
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
    "bitcoin": (
        '<path d="M11.767 19.089c4.924.868 6.14-6.025 1.216-6.894m-1.216 6.894L5.86 18.047'
        'm5.908 1.042-.347 1.97m1.563-8.864c4.924.869 6.14-6.025 1.215-6.893m-1.215 6.893'
        '-3.94-.694m5.155-6.2L8.29 4.26m5.908 1.042.348-1.97M7.48 20.364l3.126-17.727"/>'
    ),
    "litecoin": (
        '<path d="M11.5 4.5 7.5 19.5h10"/>'
        '<path d="M6 13.5 15 10.5"/>'
    ),
}

THEMES = {
    "dark": {
        "surface": "#0f131b",
        "surface_inset": "#0a0d13",
        "surface_keycap": "#151a24",
        "hairline": "#222938",
        "hairline_subtle": "#181d28",
        "top_highlight": "rgba(238, 240, 245, 0.08)",
        "dot_grid": "#6d7184",
        "dot_opacity": "0.14",
        "text_primary": "#f0f2f7",
        "text_bio_en": "#cbd2e0",
        "text_secondary": "#a4acbd",
        "text_vi": "#80899d",
        "text_muted": "#6d7184",
        "accent": "#c89b6e",         # Complementary Burnished Brass
        "accent_soft": "rgba(200, 155, 110, 0.11)",
        "accent_border": "rgba(200, 155, 110, 0.44)",
        "signal_sage": "#5ea98b",    # Secondary calm instrument tint
        "signal_sage_soft": "rgba(94, 169, 139, 0.12)",
        "mkt_btc": "#c89b6e",
        "mkt_ltc": "#94a3be",
        "mkt_trade": "#5ea98b",
        "bar_sys": "#d2d8e4",
        "bar_gfx": "#6d7184",
        "bar_ai": "#c89b6e",
        "sheen": "rgba(240, 242, 247, 0.07)",
    },
    "light": {
        "surface": "#f8f9fb",
        "surface_inset": "#ffffff",
        "surface_keycap": "#f1f3f7",
        "hairline": "#dce1eb",
        "hairline_subtle": "#e9edf4",
        "top_highlight": "rgba(255, 255, 255, 0.95)",
        "dot_grid": "#6d7184",
        "dot_opacity": "0.18",
        "text_primary": "#0f172a",
        "text_bio_en": "#2b3342",
        "text_secondary": "#434c5e",
        "text_vi": "#5c6578",
        "text_muted": "#6d7184",
        "accent": "#8f6236",         # Deep Burnished Ochre (5.0:1 on #fff)
        "accent_soft": "rgba(143, 98, 54, 0.08)",
        "accent_border": "rgba(143, 98, 54, 0.42)",
        "signal_sage": "#2f7a5c",
        "signal_sage_soft": "rgba(47, 122, 92, 0.09)",
        "mkt_btc": "#8f6236",
        "mkt_ltc": "#4f5d78",
        "mkt_trade": "#2f7a5c",
        "bar_sys": "#334155",
        "bar_gfx": "#6d7184",
        "bar_ai": "#8f6236",
        "sheen": "rgba(15, 23, 42, 0.045)",
    },
}

PROJECTS = [
    {
        "idx": "01",
        "sf_key": "p1",
        "tags": ["C++20", "HLSL", "DX12"],
        "weights": (0.45, 0.50, 0.05),
        "en": "Profiling Render Dependency Graph (RDG) passes, PSO pre-caching, and GPU-driven culling on dynamic lighting scenes.",
        "vi": "Phân tích hiệu năng Render Dependency Graph (RDG), tối ưu biên dịch PSO và cắt tỉa GPU-driven trên cảnh ánh sáng động.",
    },
    {
        "idx": "02",
        "sf_key": "p2",
        "tags": ["C++", "GLSL", "Vulkan"],
        "weights": (0.35, 0.55, 0.10),
        "en": "Working with Vulkan RenderingDevice compute shaders, Forward+ light clustering, and native C++/Rust GDExtension bindings.",
        "vi": "Làm việc với compute shader trên RenderingDevice, phân cụm ánh sáng Forward+ và tích hợp native C++/Rust qua GDExtension.",
    },
    {
        "idx": "03",
        "sf_key": "p3",
        "tags": ["C++", "Python", "GLSL"],
        "weights": (0.25, 0.65, 0.10),
        "en": "Writing custom OSL/GLSL shading nodes, BVH profiling scripts, and headless Python batch pipelines for asset validation.",
        "vi": "Viết node đổ bóng OSL/GLSL, kịch bản kiểm tra BVH và đường ống Python headless tự động hóa kiểm duyệt tài nguyên đồ họa.",
    },
    {
        "idx": "04",
        "sf_key": "p4",
        "tags": ["C++", "CUDA", "Python"],
        "weights": (0.35, 0.05, 0.60),
        "en": "Evaluating PagedAttention block allocation, GGUF/AWQ quantization trade-offs, and local multi-model routing workloads.",
        "vi": "Đánh giá cơ chế bộ nhớ PagedAttention, cân bằng chất lượng lượng tử hóa GGUF/AWQ và điều phối đa mô hình cục bộ.",
    },
    {
        "idx": "05",
        "sf_key": "p5",
        "tags": ["Rust", "WGSL", "SPIR-V"],
        "weights": (0.45, 0.45, 0.10),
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

STATIC_CHIPS = [
    ("chip-email", "mail", "nam7120.dev@gmail.com", 232, True),
    ("chip-discord", "radio", "Discord · Early Era", 210, False),
    ("chip-country", "map-pin", "District 1, HCMC · Vietnam", 268, False),
]


def fetch_bytes(url: str) -> bytes:
    last_err: Exception | None = None
    for _ in range(3):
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
    m = SF_PATHS[key]
    return round(m["x2"] - m["x1"], 2)


def sf_path(key: str, x: float, y: float, fill: str) -> str:
    m = SF_PATHS[key]
    tx = round(x - m["x1"], 2)
    return f'<path d="{m["d"]}" transform="translate({tx},{y})" fill="{fill}"/>'


def sf_path_centered(key: str, cx: float, cy: float, fill: str) -> str:
    m = SF_PATHS[key]
    tx = round(cx - (m["x1"] + m["x2"]) / 2, 2)
    ty = round(cy - (m["y1"] + m["y2"]) / 2, 2)
    return f'<path d="{m["d"]}" transform="translate({tx},{ty})" fill="{fill}"/>'


def icon_svg(name: str, x: float, y: float, size: float, stroke: str, stroke_width: float = 1.65) -> str:
    scale = size / 24.0
    sw = round(stroke_width / scale, 2)
    return (
        f'<g transform="translate({x},{y}) scale({scale:.4f})" '
        f'fill="none" stroke="{stroke}" stroke-width="{sw}" '
        f'stroke-linecap="round" stroke-linejoin="round">'
        f"{ICONS[name]}</g>"
    )


def keycap_pill(
    x: float,
    y: float,
    text: str,
    t: dict,
    height: int = 28,
    font_size: float = 13.0,
    pad_x: int = 10,
) -> tuple[str, float]:
    cw = font_size * 0.605
    w = round(len(text) * cw + pad_x * 2)
    ty = round(y + height * 0.67, 1)
    svg = (
        f'<rect x="{x}" y="{y}" width="{w}" height="{height}" rx="5" '
        f'fill="{t["surface_keycap"]}" stroke="{t["hairline"]}" stroke-width="1"/>'
        f'<text x="{x + pad_x}" y="{ty}" class="mono" font-size="{font_size}" '
        f'font-weight="400" fill="{t["text_primary"]}">{html.escape(text)}</text>'
    )
    return svg, w


def build_optical_dial(cx: float, cy: float, t: dict) -> str:
    """Signature left-side precision aperture & calibration dial (replaces generic pixel face)."""
    ticks = []
    # 36 radial ticks around r=112..120; 16 subtle accented ticks for 16 languages
    for i in range(36):
        ang = math.radians(i * 10 - 90)
        is_cardinal = i % 9 == 0
        is_major = i < 32 and i % 2 == 0
        r_in = 108 if is_cardinal else (112 if is_major else 115)
        r_out = 122 if is_cardinal else 120
        x1 = round(cx + r_in * math.cos(ang), 2)
        y1 = round(cy + r_in * math.sin(ang), 2)
        x2 = round(cx + r_out * math.cos(ang), 2)
        y2 = round(cy + r_out * math.sin(ang), 2)
        stroke = t["accent"] if is_cardinal else (t["text_secondary"] if is_major else t["text_muted"])
        op = "0.9" if is_cardinal else ("0.5" if is_major else "0.28")
        sw = "1.6" if is_cardinal else "1"
        ticks.append(
            f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>'
        )

    # 6 minimalist shutter iris arcs curving gently inside r=48..80
    blades = []
    for k in range(6):
        a0 = math.radians(k * 60)
        a1 = math.radians(k * 60 + 52)
        x1 = round(cx + 50 * math.cos(a0), 2)
        y1 = round(cy + 50 * math.sin(a0), 2)
        x2 = round(cx + 78 * math.cos(a1), 2)
        y2 = round(cy + 78 * math.sin(a1), 2)
        blades.append(
            f'<path d="M{x1} {y1} Q{round(cx + 74 * math.cos(a0 + 0.35), 2)} '
            f'{round(cy + 74 * math.sin(a0 + 0.35), 2)} {x2} {y2}" '
            f'fill="none" stroke="{t["text_muted"]}" stroke-width="1.1" opacity="0.34"/>'
        )

    return f'''
  <g>
    <!-- Outer recessed housing -->
    <circle cx="{cx}" cy="{cy}" r="132" fill="{t['surface_inset']}" stroke="{t['hairline']}" stroke-width="1"/>
    <circle cx="{cx}" cy="{cy}" r="122" fill="none" stroke="{t['hairline_subtle']}" stroke-width="1"/>
    {"".join(ticks)}

    <!-- Slow rotating outer calibration arc (SMIL) -->
    <g>
      <circle cx="{cx}" cy="{cy}" r="102" fill="none" stroke="{t['hairline']}" stroke-width="1"/>
      <path d="M{cx} {cy - 102} A102 102 0 0 1 {cx + 88.3} {cy - 51}" fill="none" stroke="{t['accent']}" stroke-width="1.75" stroke-linecap="round"/>
      <circle cx="{cx + 88.3}" cy="{cy - 51}" r="2.8" fill="{t['accent']}"/>
      <animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" to="360 {cx} {cy}" dur="26s" repeatCount="indefinite"/>
    </g>

    <!-- Counter-rotating dashed reticle ring -->
    <g>
      <circle cx="{cx}" cy="{cy}" r="84" fill="none" stroke="{t['text_muted']}" stroke-width="1" stroke-dasharray="2 6" opacity="0.55"/>
      <animateTransform attributeName="transform" type="rotate" from="360 {cx} {cy}" to="0 {cx} {cy}" dur="42s" repeatCount="indefinite"/>
    </g>

    <!-- Breathing subtle aperture blades -->
    <g>
      {"".join(blades)}
      <animateTransform attributeName="transform" type="rotate" values="0 {cx} {cy};18 {cx} {cy};0 {cx} {cy}" dur="12s" repeatCount="indefinite"/>
    </g>

    <!-- Inner lens bezel & SF Pro Display N7 monogram -->
    <circle cx="{cx}" cy="{cy}" r="48" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1.2"/>
    <circle cx="{cx}" cy="{cy}" r="41" fill="none" stroke="{t['accent_border']}" stroke-width="1"/>
    {sf_path_centered("monogram", cx, cy, t["text_primary"])}

    <!-- Subtle optical axis hairlines & index readout -->
    <text x="{cx}" y="{cy + 158}" class="mono" font-size="11" font-weight="400" fill="{t['text_muted']}" text-anchor="middle" letter-spacing="0.08em">10.77°N · 106.70°E</text>
  </g>'''


def build_masthead(theme_name: str, font_css: str) -> str:
    t = THEMES[theme_name]
    w, h = 1280, 356
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="mh-title mh-desc">
  <title id="mh-title">Nam7120 — Independent Systems, Graphics, and AI Operations Engineer</title>
  <desc id="mh-desc">1280px optical instrument masthead for Nam7120 based in District 1, Ho Chi Minh City, Vietnam.</desc>
  <defs>
    <clipPath id="mh-clip-{theme_name}">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15"/>
    </clipPath>
    <linearGradient id="mh-sheen-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['sheen']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['sheen']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['sheen']}" stop-opacity="0"/>
    </linearGradient>
    <pattern id="dotgrid-{theme_name}" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="1.2" cy="1.2" r="0.95" fill="{t['dot_grid']}" opacity="{t['dot_opacity']}"/>
    </pattern>
    <style>
      {font_css}
      .body {{ font-family: 'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
      .mono {{ font-family: 'Cascadia Mono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
    </style>
  </defs>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="16" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1.25"/>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="15" fill="url(#dotgrid-{theme_name})"/>
  <line x1="16" y1="1.5" x2="{w - 16}" y2="1.5" stroke="{t['top_highlight']}" stroke-width="1"/>

  <!-- Subtle optical glass sweep (SMIL) -->
  <g clip-path="url(#mh-clip-{theme_name})">
    <g>
      <rect x="0" y="0" width="180" height="{h}" fill="url(#mh-sheen-{theme_name})" transform="skewX(-20)"/>
      <animateTransform attributeName="transform" type="translate" values="-260 0;{w + 180} 0;{w + 180} 0" keyTimes="0;0.28;1" dur="9s" repeatCount="indefinite"/>
    </g>
  </g>

  <!-- Left: Live animated optical aperture & N7 monogram -->
  {build_optical_dial(176, 166, t)}

  <line x1="348" y1="32" x2="348" y2="{h - 32}" stroke="{t['hairline']}" stroke-width="1" stroke-dasharray="2 5"/>

  <!-- Center: SF Pro Display Semibold wordmark + bilingual understated bio -->
  <rect x="388" y="42" width="44" height="2.5" rx="1.25" fill="{t['accent']}"/>
  <text x="444" y="47" class="mono" font-size="12" font-weight="400" fill="{t['text_muted']}" letter-spacing="0.06em">MONOGRAPH / 00</text>
  <circle cx="806" cy="43" r="3" fill="{t['signal_sage']}">
    <animate attributeName="opacity" values="0.35;1;0.35" dur="2.8s" repeatCount="indefinite"/>
  </circle>
  <text x="884" y="47" class="mono" font-size="12" font-weight="400" fill="{t['text_muted']}" text-anchor="end">est. 2017</text>

  {sf_path("wordmark", 388, 120, t["text_primary"])}

  <text x="388" y="164" class="body" font-size="17" font-weight="400" fill="{t['text_bio_en']}">Independent engineer working across systems, real-time</text>
  <text x="388" y="190" class="body" font-size="17" font-weight="400" fill="{t['text_bio_en']}">graphics, and AI operations since 2017. Focused on</text>
  <text x="388" y="216" class="body" font-size="17" font-weight="400" fill="{t['text_bio_en']}">underlying runtimes, GPU pipelines, and quiet tooling.</text>

  <line x1="388" y1="240" x2="884" y2="240" stroke="{t['hairline_subtle']}" stroke-width="1"/>

  <text x="388" y="268" class="body" font-size="15.5" font-weight="400" fill="{t['text_vi']}">Kỹ sư độc lập hoạt động từ 2017 trong mảng hạ tầng hệ thống,</text>
  <text x="388" y="294" class="body" font-size="15.5" font-weight="400" fill="{t['text_vi']}">đồ họa thời gian thực và vận hành AI. Ưu tiên đi sâu vào bản</text>
  <text x="388" y="320" class="body" font-size="15.5" font-weight="400" fill="{t['text_vi']}">chất kiến trúc, hiệu năng thực tế và tính bền vững dài hạn.</text>

  <!-- Right: Machined Telemetry Spec Module -->
  <g transform="translate(928, 36)">
    <rect x="0.5" y="0.5" width="315" height="283" rx="12" fill="{t['surface_inset']}" stroke="{t['hairline']}" stroke-width="1"/>

    <text x="22" y="42" class="mono" font-size="13.5" font-weight="400" fill="{t['text_muted']}">Country</text>
    <text x="294" y="42" class="mono" font-size="13.5" font-weight="500" fill="{t['text_primary']}" text-anchor="end">Vietnam · Q1</text>
    <line x1="22" y1="58" x2="294" y2="58" stroke="{t['hairline_subtle']}" stroke-width="1"/>

    <text x="22" y="88" class="mono" font-size="13.5" font-weight="400" fill="{t['text_muted']}">Active</text>
    <text x="294" y="88" class="mono" font-size="13.5" font-weight="400" fill="{t['text_secondary']}" text-anchor="end">2017 — Present</text>
    <line x1="22" y1="104" x2="294" y2="104" stroke="{t['hairline_subtle']}" stroke-width="1"/>

    <text x="22" y="134" class="mono" font-size="13.5" font-weight="400" fill="{t['text_muted']}">Discord</text>
    <text x="294" y="134" class="mono" font-size="13.5" font-weight="400" fill="{t['text_secondary']}" text-anchor="end">Early Era (OG)</text>
    <line x1="22" y1="150" x2="294" y2="150" stroke="{t['hairline_subtle']}" stroke-width="1"/>

    <text x="22" y="180" class="mono" font-size="13.5" font-weight="400" fill="{t['text_muted']}">Languages</text>
    <text x="294" y="180" class="mono" font-size="13.5" font-weight="400" fill="{t['text_secondary']}" text-anchor="end"><tspan fill="{t['accent']}" font-weight="500">16</tspan> across 4 tiers</text>
    <line x1="22" y1="196" x2="294" y2="196" stroke="{t['hairline_subtle']}" stroke-width="1"/>

    <text x="22" y="226" class="mono" font-size="12" font-weight="400" fill="{t['text_muted']}">Domain weight</text>
    <text x="294" y="226" class="mono" font-size="12" font-weight="400" fill="{t['text_muted']}" text-anchor="end">40 / 35 / 25</text>

    <!-- Total width = 272px (x=22..294), 4px gaps -->
    <rect x="22" y="238" width="106" height="5.5" rx="2" fill="{t['bar_sys']}"/>
    <rect x="132" y="238" width="92" height="5.5" rx="2" fill="{t['bar_gfx']}"/>
    <rect x="228" y="238" width="66" height="5.5" rx="2" fill="{t['bar_ai']}"/>
    <!-- Subtle traveling vernier tick -->
    <rect x="22" y="236" width="3" height="9.5" rx="1" fill="{t['text_primary']}" opacity="0.65">
      <animate attributeName="x" values="22;291;22" dur="7.5s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.2;0.85;0.2" dur="7.5s" repeatCount="indefinite"/>
    </rect>

    <rect x="22" y="258" width="7" height="7" rx="1.5" fill="{t['bar_sys']}"/>
    <text x="35" y="266" class="mono" font-size="12" font-weight="400" fill="{t['text_muted']}">Sys</text>

    <rect x="116" y="258" width="7" height="7" rx="1.5" fill="{t['bar_gfx']}"/>
    <text x="129" y="266" class="mono" font-size="12" font-weight="400" fill="{t['text_muted']}">Gfx</text>

    <rect x="210" y="258" width="7" height="7" rx="1.5" fill="{t['bar_ai']}"/>
    <text x="223" y="266" class="mono" font-size="12" font-weight="400" fill="{t['text_muted']}">AI Ops</text>
  </g>
</svg>
'''


def build_research(theme_name: str, font_css: str) -> str:
    """Two-column side-by-side 2026 research monograph with live SMIL ray-tracing & token-bus diagrams."""
    t = THEMES[theme_name]
    w, h = 1280, 412
    cw = 628
    top_y = 52
    ch = 356

    # --- R-01: Live Stochastic Ray-Traced 3DGS Optics Viewport ---
    ray_paths = [
        ("M72 64 L506 28", "0s", "2.9s", t["accent"]),
        ("M72 64 L506 64", "-1.1s", "3.2s", t["text_primary"]),
        ("M72 64 L506 100", "-2.0s", "2.7s", t["signal_sage"]),
    ]
    ray_svg = []
    for d, beg, dur, col in ray_paths:
        ray_svg.append(
            f'<path d="{d}" fill="none" stroke="{col}" stroke-width="1.2" opacity="0.48" stroke-dasharray="4 4"/>'
            f'<circle r="3" fill="{col}">'
            f'<animateMotion path="{d}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.1;0.9;1" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f'</circle>'
        )

    r1_viz = f'''
      <g transform="translate(24, 92)">
        <rect x="0.5" y="0.5" width="579" height="127" rx="8" fill="{t['surface_inset']}" stroke="{t['hairline']}" stroke-width="1"/>
        <!-- Subtle axis guides -->
        <line x1="72" y1="16" x2="72" y2="112" stroke="{t['hairline_subtle']}" stroke-width="1"/>
        <line x1="506" y1="16" x2="506" y2="112" stroke="{t['accent_border']}" stroke-width="1.4"/>
        <!-- Anisotropic 3D Gaussian splat ellipses -->
        <ellipse cx="212" cy="54" rx="44" ry="18" transform="rotate(-22 212 54)" fill="{t['text_muted']}" fill-opacity="0.14" stroke="{t['text_muted']}" stroke-width="1" opacity="0.7"/>
        <ellipse cx="294" cy="68" rx="52" ry="20" transform="rotate(14 294 68)" fill="{t['accent_soft']}" stroke="{t['accent_border']}" stroke-width="1.2"/>
        <ellipse cx="384" cy="52" rx="38" ry="16" transform="rotate(-12 384 52)" fill="{t['signal_sage_soft']}" stroke="{t['signal_sage']}" stroke-width="1" stroke-opacity="0.55"/>
        <ellipse cx="322" cy="84" rx="28" ry="10" transform="rotate(8 322 84)" fill="{t['text_muted']}" fill-opacity="0.10" stroke="{t['text_muted']}" stroke-width="1" opacity="0.55"/>
        <!-- Rays & moving Monte Carlo photon samples -->
        {"".join(ray_svg)}
        <!-- Camera origin node -->
        <circle cx="72" cy="64" r="5" fill="{t['surface']}" stroke="{t['accent']}" stroke-width="1.5"/>
        <!-- Labels -->
        <text x="16" y="68" class="mono" font-size="10.5" fill="{t['text_muted']}">RAY</text>
        <text x="294" y="116" class="mono" font-size="10.5" fill="{t['text_muted']}" text-anchor="middle">unsorted 3D gaussians · monte carlo sampling</text>
        <text x="518" y="68" class="mono" font-size="10.5" fill="{t['accent']}">RELIT</text>
      </g>'''

    # --- R-02: Live Disaggregated Prefill-Decode Token Bus ---
    nodes = [
        (24, 38, 108, 52, "Prefill", "PP/TP", False),
        (168, 38, 118, 52, "2-Bit KV", "quant", True),
        (322, 38, 112, 52, "Draft", "sparse", False),
        (470, 38, 86, 52, "Decode", "SLO", False),
    ]
    bus_nodes_svg = []
    for nx, ny, nw, nh, lbl, sub, foc in nodes:
        fl = t["accent_soft"] if foc else t["surface"]
        st = t["accent_border"] if foc else t["hairline"]
        tc = t["accent"] if foc else t["text_primary"]
        bus_nodes_svg.append(
            f'<rect x="{nx}" y="{ny}" width="{nw}" height="{nh}" rx="6" fill="{fl}" stroke="{st}" stroke-width="1.1"/>'
            f'<text x="{nx + nw/2}" y="{ny + 24}" class="mono" font-size="12" font-weight="500" fill="{tc}" text-anchor="middle">{lbl}</text>'
            f'<text x="{nx + nw/2}" y="{ny + 41}" class="mono" font-size="10.5" fill="{t["text_muted"]}" text-anchor="middle">{sub}</text>'
        )
    bus_links = [
        ("M132 56 L168 56", "0s", "1.4s", t["text_secondary"]),
        ("M132 72 L168 72", "-0.6s", "1.6s", t["accent"]),
        ("M286 64 L322 64", "-0.3s", "1.3s", t["accent"]),
        ("M434 64 L470 64", "-0.8s", "1.2s", t["signal_sage"]),
    ]
    bus_links_svg = []
    for d, beg, dur, col in bus_links:
        bus_links_svg.append(
            f'<path d="{d}" fill="none" stroke="{t["hairline"]}" stroke-width="1.5"/>'
            f'<circle r="2.7" fill="{col}">'
            f'<animateMotion path="{d}" dur="{dur}" begin="{beg}" repeatCount="indefinite"/>'
            f'</circle>'
        )

    r2_viz = f'''
      <g transform="translate(24, 92)">
        <rect x="0.5" y="0.5" width="579" height="127" rx="8" fill="{t['surface_inset']}" stroke="{t['hairline']}" stroke-width="1"/>
        {"".join(bus_links_svg)}
        {"".join(bus_nodes_svg)}
        <!-- Feedback verification arc (sparse draft check) -->
        <path id="fb-arc-{theme_name}" d="M378 90 C378 112 227 112 227 90" fill="none" stroke="{t['text_muted']}" stroke-width="1" stroke-dasharray="3 4" opacity="0.55"/>
        <circle r="2.2" fill="{t['text_muted']}">
          <animateMotion path="M378 90 C378 112 227 112 227 90" dur="2.8s" repeatCount="indefinite"/>
        </circle>
        <text x="302" y="118" class="mono" font-size="10" fill="{t['text_muted']}" text-anchor="middle">kv-cache verify &amp; spec accept loop</text>
      </g>'''

    def card_shell(x: float, idx_lbl: str, tag: str, sf_k: str, viz: str, en1: str, en2: str, vi1: str, vi2: str, bar_col: str) -> str:
        return f'''
  <g transform="translate({x}, {top_y})">
    <rect x="0.5" y="0.5" width="{cw - 1}" height="{ch - 1}" rx="12" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1.15"/>
    <rect x="1.5" y="20" width="2.5" height="44" rx="1.25" fill="{bar_col}"/>
    <text x="24" y="34" class="mono" font-size="12.5" font-weight="500" fill="{bar_col}">{idx_lbl}</text>
    <text x="{cw - 24}" y="34" class="mono" font-size="12" font-weight="400" fill="{t['text_muted']}" text-anchor="end">{tag}</text>
    {sf_path(sf_k, 24, 68, t["text_primary"])}
    {viz}
    <text x="24" y="254" class="body" font-size="14" font-weight="400" fill="{t['text_secondary']}">{html.escape(en1)}</text>
    <text x="24" y="274" class="body" font-size="14" font-weight="400" fill="{t['text_secondary']}">{html.escape(en2)}</text>
    <text x="24" y="304" class="body" font-size="13.5" font-weight="400" fill="{t['text_vi']}">{html.escape(vi1)}</text>
    <text x="24" y="324" class="body" font-size="13.5" font-weight="400" fill="{t['text_vi']}">{html.escape(vi2)}</text>
  </g>'''

    c1 = card_shell(
        0, "R-01", "Vulkan · 3DGS", "r1_short", r1_viz,
        "Studying unbiased Monte Carlo ray sampling for relightable 3DGS",
        "to bypass per-frame global radix-sort bottlenecks on modern GPUs.",
        "Nghiên cứu lấy mẫu tia Monte Carlo không cần sắp xếp cho 3DGS tái",
        "chiếu sáng động, giảm nút thắt radix-sort trên Vulkan / DX12.",
        t["accent"],
    )
    c2 = card_shell(
        cw + 24, "R-02", "MLSys · Inference", "r2_short", r2_viz,
        "Benchmarking heterogeneous KV-cache quantization and activation-",
        "sparse drafting to keep multi-agent tail latency predictable.",
        "Thử nghiệm tách pha prefill–decode, lượng tử hóa KV-Cache 2-bit và",
        "suy đoán thưa nhằm giữ độ trễ ổn định cho hệ thống đa tác tử.",
        t["signal_sage"],
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="res-title res-desc">
  <title id="res-title">Frontier Research — Real-Time Graphics and AI Inference</title>
  <desc id="res-desc">Live animated schematics for 2026 research in stochastic ray-traced 3DGS and disaggregated LLM serving.</desc>
  <defs>
    <style>
      {font_css}
      .body {{ font-family: 'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
      .mono {{ font-family: 'Cascadia Mono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
    </style>
  </defs>

  {icon_svg("flask-conical", 0, 10, 20, t["text_muted"], 1.65)}
  {sf_path("sec_research", 30, 26, t["text_primary"])}
  <text x="{round(30 + sf_width('sec_research') + 16, 1)}" y="26" class="body" font-size="14.5" font-weight="400" fill="{t['text_muted']}">/  Nghiên cứu chuyên sâu</text>
  <text x="{w}" y="26" class="mono" font-size="12.5" font-weight="400" fill="{t['text_muted']}" text-anchor="end">2026 Focus</text>

  {c1}
  {c2}
</svg>
'''


def build_projects(theme_name: str, font_css: str) -> str:
    t = THEMES[theme_name]
    w = 1280
    top_y = 52
    row_h = 98
    box_h = row_h * len(PROJECTS)
    h = top_y + box_h + 4

    rows_svg = []
    for i, proj in enumerate(PROJECTS):
        ry = i * row_h
        idx_color = t["accent"] if i == 0 else t["text_muted"]
        ws, wg, wa = proj["weights"]
        # Mini horizontal allocation bar (96px wide) showing Sys/Gfx/AI ratio for each ecosystem
        bw = 96
        w1 = round(bw * ws)
        w2 = round(bw * wg)
        w3 = max(0, bw - w1 - w2)

        row_parts = [f'<g transform="translate(0, {ry})">']
        if i > 0:
            row_parts.append(
                f'  <line x1="28" y1="0.5" x2="{w - 28}" y2="0.5" stroke="{t["hairline_subtle"]}" stroke-width="1"/>'
            )
        row_parts.append(
            f'  <text x="28" y="34" class="mono" font-size="13.5" font-weight="500" fill="{idx_color}">{proj["idx"]}</text>'
        )
        row_parts.append(f'  {sf_path(proj["sf_key"], 70, 34, t["text_primary"])}')

        # Scope ratio bar right before tags
        bar_x = 886
        row_parts.append(
            f'  <rect x="{bar_x}" y="26" width="{w1}" height="4" rx="1" fill="{t["bar_sys"]}"/>'
            f'  <rect x="{bar_x + w1 + 2}" y="26" width="{w2}" height="4" rx="1" fill="{t["bar_gfx"]}"/>'
            f'  <rect x="{bar_x + w1 + w2 + 4}" y="26" width="{w3}" height="4" rx="1" fill="{t["bar_ai"]}"/>'
        )

        # Right-aligned keycap tags
        rx_cursor = w - 28
        for tag in reversed(proj["tags"]):
            cw = 12.5 * 0.605
            pw = round(len(tag) * cw + 18)
            rx_cursor -= pw
            pill_svg, _ = keycap_pill(rx_cursor, 16, tag, t, height=26, font_size=12.5, pad_x=9)
            row_parts.append(f"  {pill_svg}")
            rx_cursor -= 8

        row_parts.append(
            f'  <text x="70" y="60" class="body" font-size="14.5" font-weight="400" fill="{t["text_secondary"]}">{html.escape(proj["en"])}</text>'
        )
        row_parts.append(
            f'  <text x="70" y="83" class="body" font-size="13.5" font-weight="400" fill="{t["text_vi"]}">{html.escape(proj["vi"])}</text>'
        )
        row_parts.append("</g>")
        rows_svg.append("\n".join(row_parts))

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="prj-title prj-desc">
  <title id="prj-title">Complex Systems and Engine Work</title>
  <desc id="prj-desc">Five complex game and compute ecosystems: Unreal Engine 5, Godot Engine, Blender, vLLM and llama.cpp, and Bevy and wgpu.</desc>
  <defs>
    <style>
      {font_css}
      .body {{ font-family: 'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
      .mono {{ font-family: 'Cascadia Mono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
    </style>
  </defs>

  {icon_svg("boxes", 0, 10, 20, t["text_muted"], 1.65)}
  {sf_path("sec_projects", 30, 26, t["text_primary"])}
  <text x="{round(30 + sf_width('sec_projects') + 16, 1)}" y="26" class="body" font-size="14.5" font-weight="400" fill="{t['text_muted']}">/  Hệ sinh thái &amp; mã nguồn phức tạp</text>
  <rect x="886" y="19" width="6" height="6" rx="1" fill="{t['bar_sys']}"/>
  <text x="896" y="26" class="mono" font-size="10.5" font-weight="400" fill="{t['text_muted']}">sys</text>
  <rect x="926" y="19" width="6" height="6" rx="1" fill="{t['bar_gfx']}"/>
  <text x="936" y="26" class="mono" font-size="10.5" font-weight="400" fill="{t['text_muted']}">gfx</text>
  <rect x="966" y="19" width="6" height="6" rx="1" fill="{t['bar_ai']}"/>
  <text x="976" y="26" class="mono" font-size="10.5" font-weight="400" fill="{t['text_muted']}">ai</text>
  <text x="{w}" y="26" class="mono" font-size="12.5" font-weight="400" fill="{t['text_muted']}" text-anchor="end">05 Ecosystems</text>

  <g transform="translate(0, {top_y})">
    <rect x="0.5" y="0.5" width="{w - 1}" height="{box_h - 1}" rx="12" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1.15"/>
    <!-- Animated precision margin rail marker stepping smoothly across 01..05 -->
    <rect x="1.5" y="18" width="2.5" height="62" rx="1.25" fill="{t['accent']}">
      <animate attributeName="y" values="18;116;214;312;410;18" keyTimes="0;0.2;0.4;0.6;0.8;1" calcMode="discrete" dur="12.5s" repeatCount="indefinite"/>
    </rect>
    {"".join(rows_svg)}
  </g>
</svg>
'''


def build_stack(theme_name: str, font_css: str) -> str:
    t = THEMES[theme_name]
    w = 1280
    top_y = 52
    panel_h = 236
    h = top_y + panel_h + 4
    p1_w = 576
    p2_x, p2_w = 600, 320
    p3_x, p3_w = 944, 336

    # Left panel: 16 languages as machined keycaps
    lang_svg = []
    for i, (tier, langs) in enumerate(LANG_TIERS):
        ry = 28 + i * 52
        if i > 0:
            lang_svg.append(
                f'<line x1="24" y1="{ry - 12.5}" x2="{p1_w - 24}" y2="{ry - 12.5}" stroke="{t["hairline_subtle"]}" stroke-width="1"/>'
            )
        lang_svg.append(
            f'<text x="24" y="{ry + 19}" class="body" font-size="13.5" font-weight="400" fill="{t["text_muted"]}">{html.escape(tier)}</text>'
        )
        px = 188
        for lang in langs:
            pill, pw = keycap_pill(px, ry, lang, t, height=28, font_size=12.5, pad_x=10)
            lang_svg.append(pill)
            px += pw + 7

    # Middle panel: Graduated precision allocation gauges (NOT chunky block towers)
    gauges = [
        ("IT & Systems", 40, t["bar_sys"], "0s"),
        ("Graphics & Visual", 35, t["bar_gfx"], "-1.2s"),
        ("AI Operations", 25, t["bar_ai"], "-2.4s"),
    ]
    gauge_svg = [
        f'<text x="24" y="34" class="mono" font-size="11.5" font-weight="400" fill="{t["text_muted"]}">ALLOCATION PROFILE</text>',
        f'<line x1="24" y1="46" x2="{p2_w - 24}" y2="46" stroke="{t["hairline_subtle"]}" stroke-width="1"/>',
    ]
    max_bar_w = p2_w - 48
    for i, (name, pct, col, beg) in enumerate(gauges):
        gy = 78 + i * 54
        bw = round(max_bar_w * (pct / 100.0) * 1.9)  # scale 50% -> near full track for legibility
        bw = min(max_bar_w, bw)
        gauge_svg.append(
            f'<text x="24" y="{gy}" class="body" font-size="13.5" font-weight="400" fill="{t["text_primary"]}">{html.escape(name)}</text>'
            f'<text x="{p2_w - 24}" y="{gy}" class="mono" font-size="13" font-weight="500" fill="{col}" text-anchor="end">{pct}%</text>'
            f'<rect x="24" y="{gy + 12}" width="{max_bar_w}" height="6" rx="3" fill="{t["surface_keycap"]}" stroke="{t["hairline"]}" stroke-width="0.75"/>'
            f'<rect x="24" y="{gy + 12}" width="{bw}" height="6" rx="3" fill="{col}">'
            f'<animate attributeName="width" values="{round(bw*0.86)};{bw};{round(bw*0.86)}" dur="5.6s" begin="{beg}" repeatCount="indefinite"/>'
            f'</rect>'
        )

    # Right panel: Core Runtimes & Interfaces
    rt_svg = []
    for i, (cat, vals) in enumerate(RUNTIME_ROWS):
        ry = 28 + i * 52
        if i > 0:
            rt_svg.append(
                f'<line x1="24" y1="{ry - 12.5}" x2="{p3_w - 24}" y2="{ry - 12.5}" stroke="{t["hairline_subtle"]}" stroke-width="1"/>'
            )
        rt_svg.append(
            f'<text x="24" y="{ry + 6}" class="mono" font-size="11.5" font-weight="400" fill="{t["text_muted"]}">{html.escape(cat)}</text>'
        )
        toks = [v.strip() for v in vals.split("·")]
        sep = f'<tspan fill="{t["text_muted"]}"> · </tspan>'
        markup = sep.join(html.escape(tok) for tok in toks)
        rt_svg.append(
            f'<text x="24" y="{ry + 28}" class="mono" font-size="13" font-weight="400" fill="{t["text_primary"]}">{markup}</text>'
        )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="stk-title stk-desc">
  <title id="stk-title">Language and Runtime Architecture</title>
  <desc id="stk-desc">16 programming languages across 4 tiers, domain allocation gauges, and core runtime APIs.</desc>
  <defs>
    <style>
      {font_css}
      .body {{ font-family: 'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; }}
      .mono {{ font-family: 'Cascadia Mono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
    </style>
  </defs>

  {icon_svg("code-xml", 0, 10, 20, t["text_muted"], 1.65)}
  {sf_path("sec_stack", 30, 26, t["text_primary"])}
  <text x="{round(30 + sf_width('sec_stack') + 16, 1)}" y="26" class="body" font-size="14.5" font-weight="400" fill="{t['text_muted']}">/  Ngôn ngữ &amp; hạ tầng kỹ thuật</text>
  <text x="{w}" y="26" class="mono" font-size="12.5" font-weight="400" fill="{t['text_muted']}" text-anchor="end"><tspan fill="{t['accent']}" font-weight="500">16</tspan> Languages</text>

  <g transform="translate(0, {top_y})">
    <rect x="0.5" y="0.5" width="{p1_w - 1}" height="{panel_h - 1}" rx="12" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1.15"/>
    {"".join(lang_svg)}
  </g>
  <g transform="translate({p2_x}, {top_y})">
    <rect x="0.5" y="0.5" width="{p2_w - 1}" height="{panel_h - 1}" rx="12" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1.15"/>
    {"".join(gauge_svg)}
  </g>
  <g transform="translate({p3_x}, {top_y})">
    <rect x="0.5" y="0.5" width="{p3_w - 1}" height="{panel_h - 1}" rx="12" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1.15"/>
    {"".join(rt_svg)}
  </g>
</svg>
'''


def build_footer(theme_name: str, font_css: str) -> str:
    """Clean oscilloscope pulse footer (replaces generic progress-bar footer)."""
    t = THEMES[theme_name]
    w, h = 1280, 56
    wave_d = (
        "M0 28 L420 28 L438 28 L448 16 L458 40 L468 10 L478 44 L488 20 L498 32 "
        "L508 28 L860 28 L878 28 L888 20 L898 36 L908 14 L918 39 L928 24 L938 28 L1280 28"
    )
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Nam7120 oscilloscope colophon">
  <defs>
    <style>
      {font_css}
      .mono {{ font-family: 'Cascadia Mono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
    </style>
  </defs>
  <line x1="0" y1="0.5" x2="{w}" y2="0.5" stroke="{t['hairline']}" stroke-width="1"/>
  <path d="{wave_d}" fill="none" stroke="{t['hairline']}" stroke-width="1.1"/>
  <path d="{wave_d}" fill="none" stroke="{t['accent']}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="140 1200" stroke-dashoffset="140">
    <animate attributeName="stroke-dashoffset" from="140" to="-1200" dur="6.8s" repeatCount="indefinite"/>
  </path>
  <rect x="0" y="38" width="5" height="5" rx="1" fill="{t['accent']}"/>
  <text x="14" y="45" class="mono" font-size="12" font-weight="400" fill="{t['text_muted']}">nam7120 · district 1, ho chi minh city · 2017—present</text>
  <text x="{w}" y="45" class="mono" font-size="12" font-weight="400" fill="{t['text_muted']}" text-anchor="end">en / vi</text>
</svg>
'''


def build_market_chip(theme_name: str, font_css: str, kind: str) -> str:
    t = THEMES[theme_name]
    h = 40
    if kind == "btc":
        w, label, color, begin = 200, "BTC Nam", t["mkt_btc"], "0s"
        icon_markup = icon_svg("bitcoin", 13, 10, 20, color, 1.85)
        spark_d = "M124 27 L134 23 L144 27 L154 16 L164 20 L174 12 L184 14"
        end_x, end_y = 184, 14
        viz_markup = f'''
  <path d="{spark_d}" fill="none" stroke="{t['hairline']}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="{spark_d}" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="88" stroke-dashoffset="88">
    <animate attributeName="stroke-dashoffset" values="88;0;0;88" keyTimes="0;0.52;0.84;1" dur="3.4s" begin="{begin}" repeatCount="indefinite"/>
  </path>
  <circle r="2.6" fill="{color}">
    <animateMotion path="{spark_d}" dur="3.4s" begin="{begin}" keyPoints="0;1;1" keyTimes="0;0.52;1" calcMode="linear" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.08;0.82;1" dur="3.4s" begin="{begin}" repeatCount="indefinite"/>
  </circle>
  <circle cx="{end_x}" cy="{end_y}" r="2.4" fill="none" stroke="{color}" stroke-width="1.2">
    <animate attributeName="r" values="2.4;7.5;2.4" keyTimes="0;0.45;1" dur="3.4s" begin="{begin}" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;0.75;0" keyTimes="0;0.55;1" dur="3.4s" begin="{begin}" repeatCount="indefinite"/>
  </circle>'''
    elif kind == "ltc":
        w, label, color, begin = 200, "LTC Nam", t["mkt_ltc"], "-1.1s"
        icon_markup = icon_svg("litecoin", 13, 10, 20, color, 1.85)
        spark_d = "M124 26 L134 20 L144 22 L154 19 L164 14 L174 17 L184 12"
        end_x, end_y = 184, 12
        viz_markup = f'''
  <path d="{spark_d}" fill="none" stroke="{t['hairline']}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="{spark_d}" fill="none" stroke="{color}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="88" stroke-dashoffset="88">
    <animate attributeName="stroke-dashoffset" values="88;0;0;88" keyTimes="0;0.52;0.84;1" dur="3.4s" begin="{begin}" repeatCount="indefinite"/>
  </path>
  <circle r="2.6" fill="{color}">
    <animateMotion path="{spark_d}" dur="3.4s" begin="{begin}" keyPoints="0;1;1" keyTimes="0;0.52;1" calcMode="linear" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.08;0.82;1" dur="3.4s" begin="{begin}" repeatCount="indefinite"/>
  </circle>
  <circle cx="{end_x}" cy="{end_y}" r="2.4" fill="none" stroke="{color}" stroke-width="1.2">
    <animate attributeName="r" values="2.4;7.5;2.4" keyTimes="0;0.45;1" dur="3.4s" begin="{begin}" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;0.75;0" keyTimes="0;0.55;1" dur="3.4s" begin="{begin}" repeatCount="indefinite"/>
  </circle>'''
    else:
        w, label, color, begin = 236, "Trading Nam", t["mkt_trade"], "-0.6s"
        icon_markup = icon_svg("chart-candlestick", 13, 10, 20, color, 1.85)
        candles = [
            (160, 14, 28, "18;15;18", "6;9;6", t["text_muted"], "2.6s", "0s"),
            (172, 11, 27, "15;12;15", "8;11;8", color, "2.8s", "-0.5s"),
            (184, 15, 29, "19;16;19", "6;9;6", t["text_muted"], "2.5s", "-1.0s"),
            (196, 10, 26, "14;11;14", "8;11;8", color, "3.0s", "-1.5s"),
            (208, 9, 24, "13;10;13", "7;10;7", color, "2.7s", "-2.0s"),
        ]
        c_parts = [f'<line x1="152" y1="20" x2="218" y2="20" stroke="{color}" stroke-width="0.9" stroke-dasharray="2 3" opacity="0.45">'
                   f'<animate attributeName="y1" values="22;14;22" dur="5.2s" repeatCount="indefinite"/>'
                   f'<animate attributeName="y2" values="22;14;22" dur="5.2s" repeatCount="indefinite"/></line>']
        for cx, wy1, wy2, y_vals, h_vals, c_fill, dur, c_beg in candles:
            c_parts.append(
                f'<line x1="{cx}" y1="{wy1}" x2="{cx}" y2="{wy2}" stroke="{c_fill}" stroke-width="1.3" opacity="0.65"/>'
                f'<rect x="{cx - 2.5}" y="15" width="5" height="7" rx="1" fill="{c_fill}">'
                f'<animate attributeName="y" values="{y_vals}" dur="{dur}" begin="{c_beg}" repeatCount="indefinite"/>'
                f'<animate attributeName="height" values="{h_vals}" dur="{dur}" begin="{c_beg}" repeatCount="indefinite"/>'
                f'</rect>'
            )
        viz_markup = f'  <g>{"".join(c_parts)}</g>'

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{html.escape(label)}">
  <defs>
    <clipPath id="clip-{kind}-{theme_name}">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="7"/>
    </clipPath>
    <linearGradient id="sheen-{kind}-{theme_name}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{t['sheen']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['sheen']}" stop-opacity="1"/>
      <stop offset="100%" stop-color="{t['sheen']}" stop-opacity="0"/>
    </linearGradient>
    <style>
      {font_css}
      .mono {{ font-family: 'Cascadia Mono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }}
    </style>
  </defs>
  <rect x="0.6" y="0.6" width="{w - 1.2}" height="{h - 1.2}" rx="8" fill="{t['surface']}" stroke="{t['hairline']}" stroke-width="1.15"/>
  <g clip-path="url(#clip-{kind}-{theme_name})">
    <g>
      <rect x="0" y="0" width="56" height="{h}" fill="url(#sheen-{kind}-{theme_name})" transform="skewX(-18)"/>
      <animateTransform attributeName="transform" type="translate" values="-80 0;{w + 50} 0;{w + 50} 0" keyTimes="0;0.34;1" dur="5.2s" begin="{begin}" repeatCount="indefinite"/>
    </g>
  </g>
  {icon_markup}
  <text x="41" y="25" class="mono" font-size="13.5" font-weight="400" fill="{t['text_primary']}">{html.escape(label)}</text>
  {viz_markup}
</svg>
'''


def build_static_chip(theme_name: str, font_css: str, icon_name: str, label: str, width: int, is_primary: bool) -> str:
    t = THEMES[theme_name]
    h = 40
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
  <rect x="0.6" y="0.6" width="{width - 1.2}" height="{h - 1.2}" rx="8" fill="{t['surface']}" stroke="{border_color}" stroke-width="1.15"/>
  {icon_svg(icon_name, 13, 11, 18, icon_color, 1.75)}
  <text x="40" y="25" class="mono" font-size="13" font-weight="400" fill="{text_color}">{html.escape(label)}</text>
</svg>
'''


def main() -> None:
    for old in ASSETS.glob("*.svg"):
        old.unlink()

    body_400_chars = (
        "Independent engineer working across systems, real-time graphics, and AI operations since 2017. "
        "Focused on underlying runtimes, GPU pipelines, and quiet tooling."
        "Kỹ sư độc lập hoạt động từ 2017 trong mảng hạ tầng hệ thống, đồ họa thời gian thực và vận hành AI. "
        "Ưu tiên đi sâu vào bản chất kiến trúc, hiệu năng thực tế và tính bền vững dài hạn."
        "/ Nghiên cứu chuyên sâu Hệ sinh thái & mã nguồn phức tạp Ngôn ngữ & hạ tầng kỹ thuật"
        "Studying unbiased Monte Carlo ray sampling for relightable 3DGS to bypass per-frame global radix-sort bottlenecks on modern GPUs."
        "Nghiên cứu lấy mẫu tia Monte Carlo không cần sắp xếp cho 3DGS tái chiếu sáng động, giảm nút thắt radix-sort trên Vulkan / DX12."
        "Benchmarking heterogeneous KV-cache quantization and activation-sparse drafting to keep multi-agent tail latency predictable."
        "Thử nghiệm tách pha prefill–decode, lượng tử hóa KV-Cache 2-bit và suy đoán thưa nhằm giữ độ trễ ổn định cho hệ thống đa tác tử."
        "IT & Systems Graphics & Visual AI Operations"
        + "".join(p["en"] + p["vi"] for p in PROJECTS)
        + "".join(tier for tier, _ in LANG_TIERS)
    )
    mono_400_chars = (
        "MONOGRAPH / 00 est. 2017 Country Vietnam · Q1 Active 2017 — Present Discord Early Era (OG) "
        "Languages 16 across 4 tiers Domain weight 40 / 35 / 25 Sys Gfx AI Ops 10.77°N · 106.70°E "
        "2026 Focus Vulkan · 3DGS MLSys · Inference RAY unsorted 3D gaussians · monte carlo sampling RELIT "
        "Prefill PP/TP 2-Bit KV quant Draft sparse Decode SLO kv-cache verify & spec accept loop "
        "05 Ecosystems 16 Languages ALLOCATION PROFILE 40% 35% 25% sys gfx ai "
        "nam7120 · district 1, ho chi minh city · 2017—present en / vi BTC Nam LTC Nam Trading Nam"
        + "".join(p["idx"] + "".join(p["tags"]) for p in PROJECTS)
        + "".join("".join(ls) for _, ls in LANG_TIERS)
        + "".join(c + v for c, v in RUNTIME_ROWS)
        + "".join(lbl for _, _, lbl, _, _ in STATIC_CHIPS)
    )
    mono_500_chars = "Vietnam · Q1 16 R-01 R-02 Prefill 2-Bit KV Draft Decode 01 02 03 04 05 40% 35% 25%"

    print("Fetching subsetted Be Vietnam Pro (EN+VI) and Cascadia Mono WOFF2 fonts...")
    css_body_400 = fetch_subset_font_css("Be+Vietnam+Pro", "Be Vietnam Pro", 400, body_400_chars)
    css_mono_400 = fetch_subset_font_css("Cascadia+Mono", "Cascadia Mono", 400, mono_400_chars)
    css_mono_500 = fetch_subset_font_css("Cascadia+Mono", "Cascadia Mono", 500, mono_500_chars)

    full_css = css_body_400 + css_mono_400 + css_mono_500

    for theme in ("dark", "light"):
        (ASSETS / f"masthead-{theme}.svg").write_text(build_masthead(theme, full_css), encoding="utf-8")
        (ASSETS / f"research-{theme}.svg").write_text(build_research(theme, full_css), encoding="utf-8")
        (ASSETS / f"projects-{theme}.svg").write_text(build_projects(theme, full_css), encoding="utf-8")
        (ASSETS / f"stack-{theme}.svg").write_text(build_stack(theme, full_css), encoding="utf-8")
        (ASSETS / f"footer-{theme}.svg").write_text(build_footer(theme, css_mono_400), encoding="utf-8")
        for slug, icon, label, width, is_primary in STATIC_CHIPS:
            (ASSETS / f"{slug}-{theme}.svg").write_text(
                build_static_chip(theme, css_mono_400, icon, label, width, is_primary),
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
