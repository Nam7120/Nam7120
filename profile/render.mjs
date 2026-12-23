import crypto from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";
import * as simpleIcons from "simple-icons";
import subsetFont from "subset-font";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "..");
const CARDS_DIR = path.join(__dirname, "cards");
const DATA_PATH = path.join(__dirname, "data", "github.json");
const CONFIG_PATH = path.join(__dirname, "config.json");

fs.mkdirSync(CARDS_DIR, { recursive: true });

const config = JSON.parse(fs.readFileSync(CONFIG_PATH, "utf8"));

// Load JetBrains Mono latin WOFF2 locally from @fontsource/jetbrains-mono
const font400Path = path.join(ROOT, "node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff2");
const font700Path = path.join(ROOT, "node_modules/@fontsource/jetbrains-mono/files/jetbrains-mono-latin-700-normal.woff2");
const font400Buf = fs.readFileSync(font400Path);
const font700Buf = fs.readFileSync(font700Path);

// Fresh high-contrast palette: Arctic Cyan-Teal <-> Crisp Lime-Emerald (zero orange/coral/brown/red/purple)
const PALETTES = {
  light: {
    card: "#F5F8FA",
    surface: "#EBF1F4",
    border: "#D1DCE3",
    text: "#0D161E",
    secondary: "#4A5C6A",
    muted: "#738695",
    // 7 shades: 0 = empty/background, 1..6 = Arctic Cyan-Teal intensity
    shades: ["#E4EDF2", "#BCE3E8", "#79CBD4", "#32A7B6", "#147E8F", "#0C5A68", "#063942"],
    // 5 contribution levels (0..4)
    levels: ["#E4EDF2", "#B2E0E5", "#5ABCC8", "#147E8F", "#074652"],
    accent: "#0D7B8B",      // Primary Arctic Teal
    comp: "#357819",        // Crisp Lime-Emerald (WCAG AA 5.2:1 on #F5F8FA)
    tagBg: "#E6EEF2",
  },
  dark: {
    card: "#0B1116",
    surface: "#101A22",
    border: "#1C2D38",
    text: "#ECF4F7",
    secondary: "#8BA3B2",
    muted: "#597180",
    // Flipped luminance progression so mosaic & pixel name pop sharply on Arctic Obsidian
    shades: ["#13202A", "#10323C", "#135260", "#197D8E", "#24AEC0", "#4ED5E2", "#96EFF4"],
    levels: ["#13202A", "#14434F", "#1A7C8C", "#33C0CF", "#84ECEF"],
    accent: "#35D2DC",      // Primary Arctic Cyan-Teal
    comp: "#9BE15D",        // Crisp Lime-Emerald (WCAG AA 12.5:1 on #0B1116)
    tagBg: "#14222C",
  },
};

// 5x7 crisp pixel bitmap font for header name (uppercase A-Z, 0-9, -, _)
const PIXEL_FONT = {
  A: ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
  B: ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
  C: ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
  D: ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
  E: ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
  F: ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
  G: ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
  H: ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
  I: ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
  J: ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
  K: ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
  L: ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
  M: ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
  N: ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
  O: ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
  P: ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
  Q: ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
  R: ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
  S: ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
  T: ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
  U: ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
  V: ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
  W: ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
  X: ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
  Y: ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
  Z: ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
  "0": ["01110", "10011", "10101", "10101", "11001", "10001", "01110"],
  "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
  "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
  "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
  "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
  "5": ["11111", "10000", "10000", "11110", "00001", "00001", "11110"],
  "6": ["01110", "10000", "10000", "11110", "10001", "10001", "01110"],
  "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
  "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
  "9": ["01110", "10001", "10001", "01111", "00001", "00001", "01110"],
  "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
  " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
};

// High-craft monochrome vector marks when simple-icons doesn't ship an exact mark
const CUSTOM_ICONS = {
  csharp:
    '<path d="M12 2.2 20.5 7.1v9.8L12 21.8 3.5 16.9V7.1Z" stroke="currentColor" stroke-width="1.7" fill="none" stroke-linejoin="round"/>' +
    '<path d="M10.7 9.2a3.3 3.3 0 1 0 0 5.6" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round"/>' +
    '<path d="M13.6 9.6v4.8M15.8 9.6v4.8M12.5 11.1h4.4M12.5 12.9h4.4" stroke="currentColor" stroke-width="1.3" fill="none" stroke-linecap="square"/>',
  shader:
    '<polygon points="12,2.2 21,7.4 21,16.6 12,21.8 3,16.6 3,7.4" stroke="currentColor" stroke-width="1.75" fill="none" stroke-linejoin="round"/>' +
    '<polygon points="12,2.2 21,7.4 12,12.6" fill="currentColor" opacity="0.32"/>' +
    '<polygon points="12,12.6 21,7.4 21,16.6 12,21.8" fill="currentColor" opacity="0.16"/>' +
    '<path d="M3 7.4 12 12.6 21 7.4M12 12.6v9.2" stroke="currentColor" stroke-width="1.35" fill="none"/>',
  hlsl:
    '<path d="M12 2.4 21.2 12 12 21.6 2.8 12Z" stroke="currentColor" stroke-width="1.75" fill="none" stroke-linejoin="round"/>' +
    '<path d="M12 2.4 12 21.6" stroke="currentColor" stroke-width="1.1" opacity="0.4"/>' +
    '<path d="M6.4 10h11.2M5.2 12.5h13.6M7.2 15h9.6" stroke="currentColor" stroke-width="1.45" stroke-linecap="round"/>' +
    '<polygon points="12,2.4 21.2,12 12,12" fill="currentColor" opacity="0.22"/>',
  shell:
    '<path d="M5.4 4.2h15.2a1.3 1.3 0 0 1 1.2 1.7l-3.4 12.6a1.4 1.4 0 0 1-1.3 1H2.8a1.3 1.3 0 0 1-1.2-1.7L5 5.2a1.4 1.4 0 0 1 1.3-1Z" stroke="currentColor" stroke-width="1.7" fill="none" stroke-linejoin="round"/>' +
    '<path d="m7.6 8.8 4.1 3.1-5.2 3.3M11.6 15.2h4" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
  sql:
    '<ellipse cx="12" cy="6" rx="7.5" ry="2.7" fill="currentColor" opacity="0.22" stroke="currentColor" stroke-width="1.7"/>' +
    '<path d="M4.5 6v12c0 1.5 3.4 2.7 7.5 2.7s7.5-1.2 7.5-2.7V6" stroke="currentColor" stroke-width="1.7" fill="none"/>' +
    '<path d="M4.5 12c0 1.5 3.4 2.7 7.5 2.7s7.5-1.2 7.5-2.7" stroke="currentColor" stroke-width="1.45" fill="none"/>' +
    '<circle cx="15.8" cy="10" r="1.1" fill="currentColor"/><circle cx="15.8" cy="15.8" r="1.1" fill="currentColor"/>',
  mail:
    '<rect x="2.5" y="4.5" width="19" height="15" rx="2" stroke="currentColor" stroke-width="1.8" fill="none"/>' +
    '<path d="m3 6 9 6.5L21 6" stroke="currentColor" stroke-width="1.8" fill="none" stroke-linecap="round"/>',
};

function esc(s) {
  return String(s)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function hashShort(text) {
  return crypto.createHash("sha1").update(text).digest("hex").slice(0, 7);
}

function seededRand(seed) {
  let x = seed >>> 0;
  return () => {
    x ^= x << 13;
    x ^= x >>> 17;
    x ^= x << 5;
    return ((x >>> 0) % 10000) / 10000;
  };
}

function iconMarkup(iconSpec, x, y, size, color) {
  const scale = size / 24;
  if (iconSpec.startsWith("custom:")) {
    const key = iconSpec.slice(7);
    const body = (CUSTOM_ICONS[key] || CUSTOM_ICONS.shell).replaceAll("currentColor", color);
    return `<g transform="translate(${x},${y}) scale(${scale.toFixed(4)})">${body}</g>`;
  }
  const si = simpleIcons[iconSpec];
  if (!si) {
    const body = CUSTOM_ICONS.shell.replaceAll("currentColor", color);
    return `<g transform="translate(${x},${y}) scale(${scale.toFixed(4)})">${body}</g>`;
  }
  return `<g transform="translate(${x},${y}) scale(${scale.toFixed(4)})"><path d="${si.path}" fill="${color}"/></g>`;
}

// Subset JetBrains Mono WOFF2 strictly to the exact characters used by each card
async function fontCssFor(text, includeBold = true) {
  const chars = [...new Set(`${text}0123456789%·()-—:/.->+ `)].join("");
  const sub400 = await subsetFont(font400Buf, chars, { targetFormat: "woff2" });
  let css = `@font-face{font-family:'JBMono';font-style:normal;font-weight:400;src:url(data:font/woff2;base64,${sub400.toString("base64")}) format('woff2');}`;
  if (includeBold) {
    const sub700 = await subsetFont(font700Buf, chars, { targetFormat: "woff2" });
    css += `@font-face{font-family:'JBMono';font-style:normal;font-weight:700;src:url(data:font/woff2;base64,${sub700.toString("base64")}) format('woff2');}`;
  }
  return css;
}

// Load real GitHub data if available; otherwise freshly randomized higher veteran sample data
function fmt(n) {
  return Number(n).toLocaleString("en-US");
}

function loadData() {
  if (fs.existsSync(DATA_PATH)) {
    const parsed = JSON.parse(fs.readFileSync(DATA_PATH, "utf8"));
    return parsed;
  }
  const seed = Math.floor(Math.random() * 900000) + 100000;
  const rnd = seededRand(seed);
  const ri = (lo, hi) => lo + Math.floor(rnd() * (hi - lo + 1));

  const streakLen = ri(78, 126);
  const streakStart = ri(140, 210);
  const curStreakLen = ri(18, 44);
  const days = [];
  const start = new Date("2025-12-21T00:00:00Z");
  for (let i = 0; i < 364; i++) {
    const d = new Date(start.getTime() + i * 86400000);
    const dateStr = d.toISOString().slice(0, 10);
    const inLongest = i >= streakStart && i < streakStart + streakLen;
    const inCurrent = i >= 364 - curStreakLen;
    const r = rnd();
    const level =
      inLongest || inCurrent
        ? r > 0.60 ? 4 : r > 0.25 ? 3 : 2
        : r > 0.80 ? 4 : r > 0.58 ? 3 : r > 0.34 ? 2 : r > 0.16 ? 1 : 0;
    const counts = [0, ri(2, 4), ri(5, 9), ri(10, 16), ri(17, 29)];
    days.push({
      date: dateStr,
      contributionCount: counts[level],
      contributionLevel: ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"][level],
    });
  }
  const totalContrib = days.reduce((s, d) => s + d.contributionCount, 0);
  const rawLangs = [
    ["C++", ri(24, 30)],
    ["Python", ri(19, 24)],
    ["Rust", ri(16, 21)],
    ["TypeScript", ri(12, 16)],
    ["GLSL/HLSL", ri(9, 13)],
  ];
  const used = rawLangs.reduce((s, [, p]) => s + p, 0);
  const languages = [...rawLangs, ["Other", Math.max(4, 100 - used)]].map(([name, percent]) => ({ name, percent }));

  return {
    sample: true,
    stats: {
      commits: ri(2420, 3890),
      prs: ri(168, 294),
      issues: ri(96, 178),
      stars: ri(410, 780),
      repos: ri(32, 54),
    },
    languages,
    calendar: {
      total: totalContrib,
      days,
    },
  };
}

function levelIndex(lvl) {
  switch (lvl) {
    case "FIRST_QUARTILE":
      return 1;
    case "SECOND_QUARTILE":
      return 2;
    case "THIRD_QUARTILE":
      return 3;
    case "FOURTH_QUARTILE":
      return 4;
    default:
      return 0;
  }
}

function computeStreaks(days) {
  let longest = 0;
  let longestStart = "";
  let longestEnd = "";
  let cur = 0;
  let curStart = "";
  let curIdxStart = 0;
  let bestRange = [0, -1];

  for (let i = 0; i < days.length; i++) {
    if ((days[i].contributionCount || 0) > 0) {
      if (cur === 0) {
        curStart = days[i].date;
        curIdxStart = i;
      }
      cur++;
      if (cur > longest) {
        longest = cur;
        longestStart = curStart;
        longestEnd = days[i].date;
        bestRange = [curIdxStart, i];
      }
    } else {
      cur = 0;
    }
  }
  // Trailing current streak
  let trailing = 0;
  for (let i = days.length - 1; i >= 0; i--) {
    if ((days[i].contributionCount || 0) > 0) trailing++;
    else if (i < days.length - 1) break;
  }
  return { longest, longestStart, longestEnd, current: trailing, bestRange };
}

// Convert profile/avatar.png into 40x40 rounded-square matrix (7 shades, white background -> 0)
async function sampleAvatarGrid() {
  const avatarPath = path.join(ROOT, config.avatar);
  const { data } = await sharp(avatarPath)
    .resize(40, 40, { fit: "cover" })
    .grayscale()
    .raw()
    .toBuffer({ resolveWithObject: true });

  const grid = [];
  for (let y = 0; y < 40; y++) {
    const row = [];
    for (let x = 0; x < 40; x++) {
      const lum = data[y * 40 + x]; // 0 = black (ink), 255 = white (plain bg)
      if (lum > 235) row.push(0);
      else {
        const shade = Math.min(6, Math.max(1, Math.round(((235 - lum) / 235) * 6)));
        row.push(shade);
      }
    }
    grid.push(row);
  }
  return grid;
}

function sampleBadge(t, x, y, show) {
  if (!show) return "";
  return `<rect x="${x}" y="${y}" width="92" height="20" rx="4" fill="${t.tagBg}" stroke="${t.border}" stroke-width="1"/>
  <text x="${x + 46}" y="${y + 13.5}" class="mono" font-size="10" fill="${t.muted}" text-anchor="middle">Sample data</text>`;
}

// Shared SVG wrapper with CSS keyframes + clean resting finished state
function wrapSvg({ w, h, title, desc, fontCss, extraCss, body }) {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" aria-label="${esc(title)}">
  <title>${esc(title)}</title>
  <desc>${esc(desc)}</desc>
  <defs>
    <style>
      ${fontCss}
      .mono { font-family: 'JBMono', ui-monospace, SFMono-Regular, Menlo, monospace; font-variant-numeric: tabular-nums; }
      ${extraCss}
    </style>
  </defs>
  ${body}
</svg>
`;
}

// --- 1. HEADER CARD (1280x420) ---
async function renderHeader(mode, avatarGrid) {
  const t = PALETTES[mode];
  const w = 1280;
  const h = 420;
  const name = config.headerName.toUpperCase().slice(0, 8);
  const textContent = `${name} ${config.role} ${config.location} @${config.username} 2017—2026`;
  const fontCss = await fontCssFor(textContent, true);

  // Left: 40x40 rounded-square avatar mosaic with smooth RADIAL ripple outward from center
  const cell = 7.5;
  const step = 9;
  const ox = 40;
  const oy = 30;
  const mosaicRects = [];
  for (let y = 0; y < 40; y++) {
    for (let x = 0; x < 40; x++) {
      const s = avatarGrid[y][x];
      const fill = s >= 6 ? t.comp : t.shades[s];
      const dist = Math.hypot(x - 19.5, y - 19.5);
      const delay = (dist * 0.045).toFixed(3);
      const cls = s > 0 ? "av-on" : "av-bg";
      mosaicRects.push(
        `<rect class="${cls}" x="${(ox + x * step).toFixed(1)}" y="${(oy + y * step).toFixed(1)}" width="${cell}" height="${cell}" rx="1.6" fill="${fill}" style="animation-delay:${delay}s"/>`
      );
    }
  }

  // Right: 5x7 pixel font matrix over a background contribution grid
  const cols = name.length * 6 - 1 + 4; // 2 cols padding each side
  const rows = 11; // 2 rows padding top/bottom
  const pStep = 16;
  const pSize = 12.5;
  const matrixW = cols * pStep - (pStep - pSize);
  const px0 = 448 + Math.round((792 - matrixW) / 2);
  const py0 = 64;
  const rnd = seededRand(9617);

  const nameSet = new Set();
  for (let ci = 0; ci < name.length; ci++) {
    const ch = name[ci];
    const glyph = PIXEL_FONT[ch] || PIXEL_FONT[" "];
    for (let r = 0; r < 7; r++) {
      for (let c = 0; c < 5; c++) {
        if (glyph[r][c] === "1") nameSet.add(`${2 + ci * 6 + c},${2 + r}`);
      }
    }
  }

  const pixelRects = [];
  for (let r = 0; r < rows; r++) {
    for (let c = 0; c < cols; c++) {
      const isName = nameSet.has(`${c},${r}`);
      const x = px0 + c * pStep;
      const y = py0 + r * pStep;
      if (isName) {
        const delay = (0.18 + c * 0.022).toFixed(3);
        const shade = c % 9 === 0 ? t.shades[6] : t.shades[5];
        pixelRects.push(
          `<rect class="px-bg" x="${x}" y="${y}" width="${pSize}" height="${pSize}" rx="2.5" fill="${t.shades[rnd() > 0.55 ? 2 : 1]}"/>`,
          `<rect class="px-lit" x="${x}" y="${y}" width="${pSize}" height="${pSize}" rx="2.5" fill="${shade}" style="animation-delay:${delay}s"/>`
        );
      } else {
        const bgLevel = rnd() > 0.72 ? 2 : rnd() > 0.35 ? 1 : 0;
        pixelRects.push(
          `<rect x="${x}" y="${y}" width="${pSize}" height="${pSize}" rx="2.5" fill="${t.shades[bgLevel]}" opacity="${bgLevel === 0 ? 0.55 : 0.42}"/>`
        );
      }
    }
  }

  const sheenOpacity = mode === "dark" ? 0.16 : 0.5;
  const extraCss = `
    .av-on { transform-box: fill-box; transform-origin: center; animation: radialPulse 7.5s cubic-bezier(0.22,1,0.36,1) infinite; }
    .px-lit { transform-box: fill-box; transform-origin: center; animation: colCascade 9s cubic-bezier(0.22,1,0.36,1) infinite; }
    .sweep { opacity: 0; animation: sweep 5.6s ease-in-out infinite; }
    @keyframes radialPulse {
      0%, 100% { opacity: 0.72; transform: scale(0.86); }
      22%, 70% { opacity: 1; transform: scale(1); }
      45% { opacity: 0.92; transform: scale(1.06); }
    }
    @keyframes colCascade {
      0% { opacity: 0.12; transform: translateY(-4px) scale(0.75); }
      14%, 78% { opacity: 1; transform: translateY(0) scale(1); }
      92%, 100% { opacity: 0.12; transform: translateY(4px) scale(0.75); }
    }
    @keyframes sweep {
      0%, 20% { transform: translateX(0px); opacity: 0; }
      30% { opacity: ${sheenOpacity}; }
      52% { transform: translateX(1180px); opacity: ${sheenOpacity}; }
      58%, 100% { transform: translateX(1180px); opacity: 0; }
    }
  `;

  const body = `
  <defs>
    <clipPath id="hdr-rclip"><rect x="448" y="44" width="792" height="214" rx="10"/></clipPath>
    <linearGradient id="hdr-sheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="1"/>
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="16" fill="${t.card}" stroke="${t.border}" stroke-width="1.5"/>
  <!-- Left 40x40 mosaic frame -->
  <rect x="30" y="20" width="380" height="380" rx="12" fill="${t.surface}" stroke="${t.border}" stroke-width="1"/>
  ${mosaicRects.join("")}
  <!-- Divider -->
  <line x1="430" y1="30" x2="430" y2="390" stroke="${t.border}" stroke-width="1" stroke-dasharray="3 5"/>
  <!-- Right pixel-font matrix -->
  <rect x="448" y="44" width="792" height="214" rx="10" fill="${t.surface}" stroke="${t.border}" stroke-width="1"/>
  ${pixelRects.join("")}
  <g clip-path="url(#hdr-rclip)">
    <g class="sweep">
      <polygon points="240,44 380,44 310,258 170,258" fill="url(#hdr-sheen)"/>
    </g>
  </g>
  <!-- Role & location underneath -->
  <text x="456" y="302" class="mono" font-size="22" font-weight="700" fill="${t.text}">${esc(config.role)}</text>
  <text x="456" y="338" class="mono" font-size="15.5" font-weight="400" fill="${t.secondary}">${esc(config.location)}  ·  @${esc(config.username)}  ·  2017—2026</text>
  <rect x="456" y="360" width="64" height="5" rx="1.5" fill="${t.accent}"/>
  <rect x="526" y="360" width="24" height="5" rx="1.5" fill="${t.comp}"/>
  <rect x="556" y="360" width="10" height="5" rx="1.5" fill="${t.shades[3]}"/>
  `;

  return wrapSvg({
    w,
    h,
    title: `${config.headerName} — GitHub Profile Header`,
    desc: `${config.role} in ${config.location}`,
    fontCss,
    extraCss,
    body,
  });
}

// --- 2. ABOUT CARD (git log --graph, 1280x268) ---
async function renderAbout(mode) {
  const t = PALETTES[mode];
  const w = 1280;
  const h = 268;
  const commits = config.about.map((item, i) => ({
    ...item,
    hash: hashShort(`${item.date}:${item.message}`),
    isHead: i === 0,
  }));
  const textContent =
    "git log --graph --oneline (HEAD -> main) " +
    commits.map((c) => `${c.hash} ${c.message} ${c.date}`).join(" ");
  const fontCss = await fontCssFor(textContent, true);

  const lineH = 44;
  const startY = 88;
  const endY = startY + (commits.length - 1) * lineH;
  const rows = commits
    .map((c, i) => {
      const y = startY + i * lineH;
      const delay = (0.25 + i * 0.32).toFixed(2);
      const headTag = c.isHead
        ? `<tspan fill="${t.comp}" font-weight="700"> (HEAD -&gt; main)</tspan>`
        : "";
      return `
      <g class="commit-row" style="animation-delay:${delay}s">
        <rect x="44" y="${y - 6}" width="12" height="12" rx="3" fill="${c.isHead ? t.comp : t.accent}" stroke="${t.card}" stroke-width="2"/>
        <text x="74" y="${y + 4}" class="mono" font-size="14" font-weight="700" fill="${t.accent}">${c.hash}</text>
        <text x="156" y="${y + 4}" class="mono" font-size="14.5" font-weight="400" fill="${t.text}">${esc(c.message)}${headTag}</text>
        <text x="${w - 36}" y="${y + 4}" class="mono" font-size="13.5" font-weight="400" fill="${t.secondary}" text-anchor="end">${esc(c.date)}</text>
      </g>`;
    })
    .join("");

  const extraCss = `
    .branch { stroke-dasharray: ${endY - startY}; stroke-dashoffset: 0; animation: drawLine 9s ease-in-out infinite; }
    .commit-row { animation: slideRow 9s cubic-bezier(0.22,1,0.36,1) infinite; }
    .cursor { animation: blink 1.05s steps(1) infinite; }
    .runner { animation: runBranch 3.8s ease-in-out infinite; }
    @keyframes drawLine {
      0% { stroke-dashoffset: ${endY - startY}; }
      18%, 82% { stroke-dashoffset: 0; }
      96%, 100% { stroke-dashoffset: ${endY - startY}; }
    }
    @keyframes slideRow {
      0% { opacity: 0.12; transform: translateX(-14px); }
      14%, 82% { opacity: 1; transform: translateX(0); }
      95%, 100% { opacity: 0.12; transform: translateX(8px); }
    }
    @keyframes blink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
    @keyframes runBranch {
      0% { transform: translateY(0px); opacity: 0; }
      12%, 88% { opacity: 1; }
      100% { transform: translateY(${endY - startY}px); opacity: 0; }
    }
  `;

  const body = `
  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="16" fill="${t.card}" stroke="${t.border}" stroke-width="1.5"/>
  <text x="36" y="42" class="mono" font-size="13.5" font-weight="700" fill="${t.secondary}">$ git log --graph --oneline</text>
  <rect class="cursor" x="276" y="29" width="8" height="15" rx="1" fill="${t.comp}"/>
  <line x1="36" y1="58" x2="${w - 36}" y2="58" stroke="${t.border}" stroke-width="1"/>
  <line class="branch" x1="50" y1="${startY}" x2="50" y2="${endY}" stroke="${t.shades[3]}" stroke-width="2.5" stroke-linecap="square"/>
  <circle class="runner" cx="50" cy="${startY}" r="4.5" fill="${t.comp}"/>
  ${rows}
  `;

  return wrapSvg({ w, h, title: "About — git log", desc: "Career history formatted as git log", fontCss, extraCss, body });
}

// --- 3. STACK CARD (8x2 hardware-keybed flipping tiles, optical scaling + complementary tints, 1280x380) ---
const STACK_META = {
  C: { cat: "sys", size: 28 },
  "C++": { cat: "sys", size: 29 },
  Rust: { cat: "sys", size: 30 },
  Go: { cat: "sys", size: 35 },
  "C#": { cat: "sys", size: 30 },
  Python: { cat: "app", size: 29 },
  TypeScript: { cat: "app", size: 25 },
  JavaScript: { cat: "app", size: 25 },
  GLSL: { cat: "gpu", size: 30 },
  HLSL: { cat: "gpu", size: 30 },
  Bash: { cat: "ops", size: 29 },
  PowerShell: { cat: "ops", size: 29 },
  Lua: { cat: "ops", size: 29 },
  SQL: { cat: "ops", size: 28 },
  HTML: { cat: "web", size: 27 },
  CSS: { cat: "web", size: 25 },
};

async function renderStack(mode) {
  const t = PALETTES[mode];
  const w = 1280;
  const h = 380;
  const textContent = "STACK · 16 LANGUAGES & MARKUP sys app gpu ops web " + config.stack.map((s) => s.name).join(" ");
  const fontCss = await fontCssFor(textContent, true);

  const catColor = {
    sys: t.accent,
    app: t.text,
    gpu: t.comp,
    ops: t.shades[4],
    web: t.secondary,
  };
  const wellBg = mode === "dark" ? "#0E1519" : "#F7FAFB";

  const cols = 8;
  const tileW = 140;
  const tileH = 136;
  const gapX = 12.5;
  const gapY = 14;
  const ox = 36;
  const oy = 78;

  const tiles = config.stack
    .slice(0, 16)
    .map((item, idx) => {
      const r = Math.floor(idx / cols);
      const c = idx % cols;
      const x = ox + c * (tileW + gapX);
      const y = oy + r * (tileH + gapY);
      const delay = (idx * 0.08).toFixed(2);
      const meta = STACK_META[item.name] || { cat: "ops", size: 28 };
      const icColor = catColor[meta.cat];
      const wellSize = 58;
      const wx = x + (tileW - wellSize) / 2;
      const wy = y + 26;
      const ix = x + (tileW - meta.size) / 2;
      const iy = wy + (wellSize - meta.size) / 2;
      return `
      <g class="tile" style="animation-delay:${delay}s">
        <rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${tileW}" height="${tileH}" rx="12" fill="${t.surface}" stroke="${t.border}" stroke-width="1"/>
        <!-- Subtle category micro-label + status dot -->
        <circle cx="${(x + 16).toFixed(1)}" cy="${(y + 15).toFixed(1)}" r="2.2" fill="${icColor}" opacity="0.85"/>
        <text x="${(x + tileW - 12).toFixed(1)}" y="${(y + 18).toFixed(1)}" class="mono" font-size="9.5" fill="${t.muted}" text-anchor="end">${meta.cat}</text>
        <!-- Nested optical icon well -->
        <rect x="${wx.toFixed(1)}" y="${wy.toFixed(1)}" width="${wellSize}" height="${wellSize}" rx="12" fill="${wellBg}" stroke="${t.border}" stroke-width="1"/>
        ${iconMarkup(item.icon, ix, iy, meta.size, icColor)}
        <!-- Label -->
        <text x="${(x + tileW / 2).toFixed(1)}" y="${(y + 109).toFixed(1)}" class="mono" font-size="13.5" font-weight="400" fill="${t.text}" text-anchor="middle">${esc(item.name)}</text>
        <!-- Machined bottom keycap bar with live ripple flash -->
        <rect class="kbar" x="${(x + tileW / 2 - 16).toFixed(1)}" y="${(y + tileH - 11).toFixed(1)}" width="32" height="2.5" rx="1.25" fill="${icColor}" style="animation-delay:${delay}s"/>
      </g>`;
    })
    .join("");

  const extraCss = `
    .tile { transform-box: fill-box; transform-origin: center; animation: keyWave 6.4s cubic-bezier(0.22,1,0.36,1) infinite; }
    .kbar { transform-box: fill-box; transform-origin: center; animation: barGlow 3.6s ease-in-out infinite; }
    @keyframes keyWave {
      0%, 100% { opacity: 0.88; transform: translateY(0px); }
      16% { opacity: 1; transform: translateY(-5px); }
      32% { opacity: 1; transform: translateY(0px); }
    }
    @keyframes barGlow {
      0%, 100% { opacity: 0.35; transform: scaleX(0.6); }
      50% { opacity: 1; transform: scaleX(1.35); }
    }
  `;

  const body = `
  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="16" fill="${t.card}" stroke="${t.border}" stroke-width="1.5"/>
  <text x="36" y="42" class="mono" font-size="13.5" font-weight="700" fill="${t.secondary}">STACK</text>
  <rect x="94" y="34" width="6" height="6" rx="1.5" fill="${t.accent}"/>
  <text x="106" y="42" class="mono" font-size="11.5" fill="${t.muted}">sys</text>
  <rect x="140" y="34" width="6" height="6" rx="1.5" fill="${t.comp}"/>
  <text x="152" y="42" class="mono" font-size="11.5" fill="${t.muted}">gpu</text>
  <rect x="186" y="34" width="6" height="6" rx="1.5" fill="${t.text}"/>
  <text x="198" y="42" class="mono" font-size="11.5" fill="${t.muted}">app</text>
  <text x="${w - 36}" y="42" class="mono" font-size="13" fill="${t.muted}" text-anchor="end">16 languages &amp; markup</text>
  <line x1="36" y1="58" x2="${w - 36}" y2="58" stroke="${t.border}" stroke-width="1"/>
  ${tiles}
  `;

  return wrapSvg({ w, h, title: "Stack — 16 Languages", desc: "16 programming and shader languages", fontCss, extraCss, body });
}

// --- 4. STATS CARD (half-width 630x316, stacked block towers on log scale) ---
async function renderStats(mode, data) {
  const t = PALETTES[mode];
  const w = 630;
  const h = 316;
  const entries = [
    ["Commits", data.stats.commits],
    ["PRs", data.stats.prs],
    ["Issues", data.stats.issues],
    ["Stars", data.stats.stars],
    ["Repos", data.stats.repos],
  ];
  const textContent = "STATS Sample data , " + entries.map(([k, v]) => `${k} ${fmt(v)}`).join(" ");
  const fontCss = await fontCssFor(textContent, true);

  const maxLog = Math.max(...entries.map(([, v]) => Math.log10(v + 1)), 1);
  const maxBlocks = 10;
  const colW = 106;
  const startX = 48;
  const baseY = 260;

  const towers = entries
    .map(([label, val], ci) => {
      const blocks = Math.max(1, Math.round((Math.log10(val + 1) / maxLog) * maxBlocks));
      const x = startX + ci * colW;
      const rects = [];
      for (let b = 0; b < blocks; b++) {
        const y = baseY - (b + 1) * 14;
        const shadeIdx = Math.min(6, 2 + Math.floor((b / maxBlocks) * 4));
        const delay = (ci * 0.14 + b * 0.05).toFixed(2);
        rects.push(
          `<rect class="blk" x="${x}" y="${y}" width="64" height="10" rx="2" fill="${t.shades[shadeIdx]}" style="animation-delay:${delay}s"/>`
        );
      }
      const numY = baseY - blocks * 14 - 12;
      const capDelay = (ci * 0.35).toFixed(2);
      return `
      ${rects.join("")}
      <text class="snum mono" x="${x + 32}" y="${numY}" font-size="16" font-weight="700" fill="${t.text}" text-anchor="middle" style="animation-delay:${capDelay}s">${fmt(val)}</text>
      <text x="${x + 32}" y="${baseY + 24}" class="mono" font-size="12.5" fill="${t.secondary}" text-anchor="middle">${esc(label)}</text>
      `;
    })
    .join("");

  const extraCss = `
    .blk { transform-box: fill-box; transform-origin: center; animation: drop 7.5s cubic-bezier(0.34,1.3,0.64,1) infinite; }
    .snum { animation: popNum 7.5s ease-in-out infinite; }
    @keyframes drop {
      0% { opacity: 0; transform: translateY(-24px) scaleY(0.8); }
      18%, 78% { opacity: 1; transform: translateY(0) scaleY(1); }
      92%, 100% { opacity: 0; transform: translateY(6px); }
    }
    @keyframes popNum {
      0%, 10% { opacity: 0.25; }
      24%, 80% { opacity: 1; }
      94%, 100% { opacity: 0.25; }
    }
  `;

  const body = `
  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="16" fill="${t.card}" stroke="${t.border}" stroke-width="1.5"/>
  <text x="32" y="42" class="mono" font-size="13.5" font-weight="700" fill="${t.secondary}">STATS</text>
  ${sampleBadge(t, w - 124, 26, data.sample)}
  <line x1="32" y1="58" x2="${w - 32}" y2="58" stroke="${t.border}" stroke-width="1"/>
  <line x1="36" y1="${baseY}" x2="${w - 36}" y2="${baseY}" stroke="${t.border}" stroke-width="1"/>
  ${towers}
  `;

  return wrapSvg({ w, h, title: "GitHub Stats", desc: "Log-scaled contribution block towers", fontCss, extraCss, body });
}

// --- 5. LANGUAGES CARD (half-width 630x316, 10x10 percent square grid) ---
async function renderLanguages(mode, data) {
  const t = PALETTES[mode];
  const w = 630;
  const h = 316;
  const langs = data.languages;
  const textContent = "LANGUAGES Sample data " + langs.map((l) => `${l.name} ${l.percent}%`).join(" ");
  const fontCss = await fontCssFor(textContent, true);

  const langColors = [t.shades[6], t.shades[5], t.shades[4], t.shades[3], t.comp, t.muted];
  const expanded = [];
  langs.forEach((l, li) => {
    for (let k = 0; k < l.percent && expanded.length < 100; k++) expanded.push(langColors[li] || t.muted);
  });
  while (expanded.length < 100) expanded.push(t.shades[0]);

  const cells = [];
  for (let i = 0; i < 100; i++) {
    const r = Math.floor(i / 10);
    const c = i % 10;
    const x = 36 + c * 21;
    const y = 84 + r * 21;
    // Snake/zigzag scan order across 10x10 grid
    const order = r % 2 === 0 ? r * 10 + c : r * 10 + (9 - c);
    const delay = (order * 0.028).toFixed(3);
    cells.push(
      `<rect class="sq" x="${x}" y="${y}" width="17" height="17" rx="3" fill="${expanded[i]}" style="animation-delay:${delay}s"/>`
    );
  }

  const legend = langs
    .map((l, i) => {
      const y = 104 + i * 32;
      return `
      <rect x="278" y="${y - 11}" width="13" height="13" rx="3" fill="${langColors[i] || t.muted}"/>
      <text x="302" y="${y}" class="mono" font-size="14" fill="${t.text}">${esc(l.name)}</text>
      <text x="${w - 36}" y="${y}" class="mono" font-size="14" font-weight="700" fill="${t.secondary}" text-anchor="end">${l.percent}%</text>
      `;
    })
    .join("");

  const extraCss = `
    .sq { transform-box: fill-box; transform-origin: center; animation: zigWave 6.8s ease-in-out infinite; }
    @keyframes zigWave {
      0%, 100% { opacity: 0.35; transform: scale(0.72); }
      20%, 72% { opacity: 1; transform: scale(1); }
      45% { opacity: 1; transform: scale(1.07); }
    }
  `;

  const body = `
  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="16" fill="${t.card}" stroke="${t.border}" stroke-width="1.5"/>
  <text x="32" y="42" class="mono" font-size="13.5" font-weight="700" fill="${t.secondary}">LANGUAGES</text>
  ${sampleBadge(t, w - 124, 26, data.sample)}
  <line x1="32" y1="58" x2="${w - 32}" y2="58" stroke="${t.border}" stroke-width="1"/>
  ${cells.join("")}
  ${legend}
  `;

  return wrapSvg({ w, h, title: "Languages Breakdown", desc: "10x10 square language percentage grid", fontCss, extraCss, body });
}

// --- 6. STREAK CARD (1280x236, full year contribution graph + longest streak highlight) ---
async function renderStreak(mode, data) {
  const t = PALETTES[mode];
  const w = 1280;
  const h = 236;
  const days = data.calendar.days.slice(-364);
  const st = computeStreaks(days);
  const textContent = `STREAK Sample data , Total ${fmt(data.calendar.total)} Current ${st.current}d Longest ${st.longest}d ${st.longestStart} ${st.longestEnd}`;
  const fontCss = await fontCssFor(textContent, true);

  const squares = [];
  const ox = 36;
  const oy = 84;
  for (let i = 0; i < days.length; i++) {
    const col = Math.floor(i / 7);
    const row = i % 7;
    const x = ox + col * 16.5;
    const y = oy + row * 16.5;
    const lv = levelIndex(days[i].contributionLevel);
    const isLongest = i >= st.bestRange[0] && i <= st.bestRange[1];
    if (isLongest) {
      const delay = ((i - st.bestRange[0]) * 0.045).toFixed(2);
      squares.push(
        `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="13" height="13" rx="2.5" fill="${t.levels[lv]}"/>`,
        `<rect class="st-lit" x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="13" height="13" rx="2.5" fill="${t.comp}" style="animation-delay:${delay}s"/>`
      );
    } else {
      squares.push(
        `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="13" height="13" rx="2.5" fill="${t.levels[lv]}"/>`
      );
    }
  }

  const extraCss = `
    .st-lit { animation: litStreak 5.4s ease-in-out infinite; }
    .radar { animation: radarSweep 6.4s linear infinite; }
    @keyframes litStreak {
      0%, 100% { opacity: 0.25; }
      30%, 70% { opacity: 1; }
    }
    @keyframes radarSweep {
      0% { transform: translateX(0px); opacity: 0; }
      10%, 88% { opacity: 0.5; }
      100% { transform: translateX(856px); opacity: 0; }
    }
  `;

  const sx = 924;
  const body = `
  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="16" fill="${t.card}" stroke="${t.border}" stroke-width="1.5"/>
  <text x="36" y="42" class="mono" font-size="13.5" font-weight="700" fill="${t.secondary}">STREAK</text>
  ${sampleBadge(t, w - 128, 26, data.sample)}
  <line x1="36" y1="58" x2="${w - 36}" y2="58" stroke="${t.border}" stroke-width="1"/>
  ${squares.join("")}
  <rect class="radar" x="36" y="80" width="3" height="122" rx="1.5" fill="${t.comp}"/>
  <line x1="900" y1="78" x2="900" y2="206" stroke="${t.border}" stroke-width="1"/>
  <text x="${sx}" y="102" class="mono" font-size="12" fill="${t.muted}">Total</text>
  <text x="${sx}" y="128" class="mono" font-size="24" font-weight="700" fill="${t.text}">${fmt(data.calendar.total)}</text>
  <text x="${sx + 150}" y="102" class="mono" font-size="12" fill="${t.muted}">Current</text>
  <text x="${sx + 150}" y="128" class="mono" font-size="24" font-weight="700" fill="${t.text}">${st.current}d</text>
  <text x="${sx}" y="168" class="mono" font-size="12" fill="${t.comp}">Longest streak</text>
  <text x="${sx}" y="196" class="mono" font-size="24" font-weight="700" fill="${t.comp}">${st.longest}d</text>
  <text x="${sx + 92}" y="194" class="mono" font-size="11.5" fill="${t.secondary}">${st.longestStart} → ${st.longestEnd}</text>
  `;

  return wrapSvg({ w, h, title: "Contribution Streak", desc: "Year graph highlighting longest streak", fontCss, extraCss, body });
}

// --- 7. PROJECTS HEADING & 4 HALF-WIDTH CARDS ---
async function renderProjectsHeading(mode) {
  const t = PALETTES[mode];
  const w = 1280;
  const h = 60;
  const fontCss = await fontCssFor("ECOSYSTEMS & ENGINE FOCUS 04", true);
  const body = `
  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="12" fill="${t.card}" stroke="${t.border}" stroke-width="1.5"/>
  <rect x="24" y="23" width="14" height="14" rx="3" fill="${t.accent}"/>
  <text x="50" y="35" class="mono" font-size="14" font-weight="700" fill="${t.text}">ECOSYSTEMS &amp; ENGINE FOCUS</text>
  <text x="${w - 28}" y="35" class="mono" font-size="12.5" fill="${t.muted}" text-anchor="end">04</text>
  `;
  return wrapSvg({ w, h, title: "Projects heading", desc: "Ecosystems and engine focus heading", fontCss, extraCss: "", body });
}

async function renderProjectCard(mode, proj, idx) {
  const t = PALETTES[mode];
  const w = 630;
  const h = 156;
  const textContent = `${proj.name} ${proj.description} ${proj.language} ${proj.tags.join(" ")}`;
  const fontCss = await fontCssFor(textContent, true);

  let tx = 32;
  const tags = proj.tags
    .map((tg) => {
      const tw = tg.length * 7.6 + 18;
      const out = `<rect x="${tx}" y="106" width="${tw}" height="24" rx="5" fill="${t.tagBg}" stroke="${t.border}" stroke-width="1"/>
      <text x="${tx + tw / 2}" y="122" class="mono" font-size="11.5" fill="${t.secondary}" text-anchor="middle">${esc(tg)}</text>`;
      tx += tw + 8;
      return out;
    })
    .join("");

  const delay = (idx * 0.25).toFixed(2);
  const extraCss = `
    .pdot { animation: pulseDot 4.2s ease-in-out ${delay}s infinite; }
    @keyframes pulseDot { 0%, 100% { opacity: 0.45; } 50% { opacity: 1; } }
  `;

  const body = `
  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="14" fill="${t.card}" stroke="${t.border}" stroke-width="1.5"/>
  <rect x="0.75" y="20" width="4" height="36" rx="1.5" fill="${t.accent}"/>
  <text x="32" y="46" class="mono" font-size="19" font-weight="700" fill="${t.text}">${esc(proj.name)}</text>
  <rect class="pdot" x="${w - 122}" y="33" width="10" height="10" rx="2" fill="${t.accent}"/>
  <text x="${w - 104}" y="43" class="mono" font-size="13" fill="${t.secondary}">${esc(proj.language)}</text>
  <text x="32" y="80" class="mono" font-size="13.5" fill="${t.secondary}">${esc(proj.description)}</text>
  ${tags}
  `;

  return wrapSvg({ w, h, title: proj.name, desc: proj.description, fontCss, extraCss, body });
}

// --- 8. LINK CARDS (4 small buttons, 305x84) ---
async function renderLinkCard(mode, link, idx) {
  const t = PALETTES[mode];
  const w = 305;
  const h = 84;
  const linkColor = idx === 0 ? t.accent : idx === 1 ? t.secondary : idx === 2 ? t.comp : t.text;
  const fontCss = await fontCssFor(`${link.label} ${link.sub}`, true);
  const delay = (idx * 0.35).toFixed(2);
  const extraCss = `
    .lk-bar { transform-box: fill-box; transform-origin: left; animation: barSweep 4.8s cubic-bezier(0.22,1,0.36,1) ${delay}s infinite; }
    @keyframes barSweep { 0%, 100% { transform: scaleX(0.18); opacity: 0.4; } 40%, 65% { transform: scaleX(1); opacity: 1; } }
  `;
  const body = `
  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="12" fill="${t.card}" stroke="${t.border}" stroke-width="1.5"/>
  <rect x="20" y="18" width="48" height="48" rx="9" fill="${t.surface}" stroke="${t.border}" stroke-width="1"/>
  ${iconMarkup(link.icon, 32, 30, 24, linkColor)}
  <text x="84" y="39" class="mono" font-size="16" font-weight="700" fill="${t.text}">${esc(link.label)}</text>
  <text x="84" y="59" class="mono" font-size="12" fill="${t.muted}">${esc(link.sub)}</text>
  <rect class="lk-bar" x="84" y="68" width="192" height="2.5" rx="1" fill="${linkColor}"/>
  `;
  return wrapSvg({ w, h, title: link.label, desc: link.sub, fontCss, extraCss, body });
}

// --- 9. FOOTER CARD (git push origin main, 1280x88) ---
async function renderFooter(mode) {
  const t = PALETTES[mode];
  const w = 1280;
  const h = 88;
  const fontCss = await fontCssFor("git push origin main Everything up-to-date $", true);

  const sqs = [];
  for (let i = 0; i < 26; i++) {
    const x = 310 + i * 16;
    const delay = (i * 0.065).toFixed(2);
    sqs.push(
      `<rect x="${x}" y="35" width="11" height="16" rx="2" fill="${t.shades[0]}"/>`,
      `<rect class="fp" x="${x}" y="35" width="11" height="16" rx="2" fill="${i > 20 ? t.comp : t.shades[4]}" style="animation-delay:${delay}s"/>`
    );
  }

  const extraCss = `
    .fp { animation: fillBar 6.5s ease-in-out infinite; }
    .packet { animation: glide 3.25s cubic-bezier(0.45,0,0.55,1) infinite; }
    .done-txt { animation: showDone 6.5s ease-in-out infinite; }
    @keyframes fillBar {
      0% { opacity: 0.1; }
      22%, 78% { opacity: 1; }
      95%, 100% { opacity: 0.1; }
    }
    @keyframes glide {
      0% { transform: translateX(0px); opacity: 0; }
      10%, 90% { opacity: 1; }
      100% { transform: translateX(406px); opacity: 0; }
    }
    @keyframes showDone {
      0%, 22% { opacity: 0.25; }
      38%, 82% { opacity: 1; }
      96%, 100% { opacity: 0.25; }
    }
  `;

  const body = `
  <rect x="0.75" y="0.75" width="${w - 1.5}" height="${h - 1.5}" rx="14" fill="${t.card}" stroke="${t.border}" stroke-width="1.5"/>
  <text x="36" y="49" class="mono" font-size="14.5" font-weight="700" fill="${t.text}">$ git push origin main</text>
  ${sqs.join("")}
  <rect class="packet" x="308" y="32" width="15" height="22" rx="3" fill="${t.comp}" opacity="0.85"/>
  <text class="done-txt mono" x="${w - 36}" y="49" font-size="14.5" font-weight="700" fill="${t.comp}" text-anchor="end">Everything up-to-date</text>
  `;

  return wrapSvg({ w, h, title: "Footer — git push origin main", desc: "Animated square progress footer", fontCss, extraCss, body });
}

function pic(name, alt, widthAttr) {
  return `<picture><source media="(prefers-color-scheme: dark)" srcset="./profile/cards/${name}-dark.svg"><source media="(prefers-color-scheme: light)" srcset="./profile/cards/${name}-light.svg"><img alt="${esc(alt)}" src="./profile/cards/${name}-dark.svg" width="${widthAttr}"></picture>`;
}

async function main() {
  const data = loadData();
  const avatarGrid = await sampleAvatarGrid();

  for (const mode of ["light", "dark"]) {
    fs.writeFileSync(path.join(CARDS_DIR, `header-${mode}.svg`), await renderHeader(mode, avatarGrid));
    fs.writeFileSync(path.join(CARDS_DIR, `about-${mode}.svg`), await renderAbout(mode));
    fs.writeFileSync(path.join(CARDS_DIR, `stack-${mode}.svg`), await renderStack(mode));
    fs.writeFileSync(path.join(CARDS_DIR, `stats-${mode}.svg`), await renderStats(mode, data));
    fs.writeFileSync(path.join(CARDS_DIR, `languages-${mode}.svg`), await renderLanguages(mode, data));
    fs.writeFileSync(path.join(CARDS_DIR, `streak-${mode}.svg`), await renderStreak(mode, data));
    fs.writeFileSync(path.join(CARDS_DIR, `projects-heading-${mode}.svg`), await renderProjectsHeading(mode));
    for (let i = 0; i < 4; i++) {
      fs.writeFileSync(
        path.join(CARDS_DIR, `project-${i + 1}-${mode}.svg`),
        await renderProjectCard(mode, config.projects[i], i)
      );
      fs.writeFileSync(
        path.join(CARDS_DIR, `link-${i + 1}-${mode}.svg`),
        await renderLinkCard(mode, config.links[i], i)
      );
    }
    fs.writeFileSync(path.join(CARDS_DIR, `footer-${mode}.svg`), await renderFooter(mode));
  }

  // Write README.md using exact responsive <picture> layout
  const readme = `<p align="center">
  <a href="${config.locationUrl}">
    ${pic("header", `${config.headerName} — ${config.role}`, "100%")}
  </a>
</p>

<p align="center">
  ${pic("about", "About — git log", "100%")}
</p>

<p align="center">
  ${pic("stack", "Stack — 16 Languages & Tools", "100%")}
</p>

<p align="center">
  ${pic("stats", "GitHub Stats", "49%")}
  ${pic("languages", "Languages Breakdown", "49%")}
</p>

<p align="center">
  ${pic("streak", "Contribution Streak", "100%")}
</p>

<p align="center">
  ${pic("projects-heading", "Ecosystems & Engine Focus", "100%")}
</p>

<p align="center">
  <a href="${config.projects[0].link}">${pic("project-1", config.projects[0].name, "49%")}</a>
  <a href="${config.projects[1].link}">${pic("project-2", config.projects[1].name, "49%")}</a>
</p>

<p align="center">
  <a href="${config.projects[2].link}">${pic("project-3", config.projects[2].name, "49%")}</a>
  <a href="${config.projects[3].link}">${pic("project-4", config.projects[3].name, "49%")}</a>
</p>

<p align="center">
  <a href="${config.links[0].url}">${pic("link-1", config.links[0].label, "23%")}</a>
  <a href="${config.links[1].url}">${pic("link-2", config.links[1].label, "23%")}</a>
  <a href="${config.links[2].url}">${pic("link-3", config.links[2].label, "23%")}</a>
  <a href="${config.links[3].url}">${pic("link-4", config.links[3].label, "23%")}</a>
</p>

<p align="center">
  ${pic("footer", "git push origin main — Everything up-to-date", "100%")}
</p>
`;
  fs.writeFileSync(path.join(ROOT, "README.md"), readme);

  // Build local side-by-side preview page (light & dark at GitHub README width)
  const cardOrder = [
    ["header", "100%"],
    ["about", "100%"],
    ["stack", "100%"],
    ["stats", "49%"],
    ["languages", "49%"],
    ["streak", "100%"],
    ["projects-heading", "100%"],
    ["project-1", "49%"],
    ["project-2", "49%"],
    ["project-3", "49%"],
    ["project-4", "49%"],
    ["link-1", "23.5%"],
    ["link-2", "23.5%"],
    ["link-3", "23.5%"],
    ["link-4", "23.5%"],
    ["footer", "100%"],
  ];
  const pane = (m) =>
    cardOrder.map(([n, wd]) => `<img src="./profile/cards/${n}-${m}.svg" style="width:${wd};display:block;" alt="${n}">`).join("\n");

  const previewHtml = `<!doctype html>
<html>
<head>
<meta charset="utf-8">
<title>Nam7120 Profile Preview</title>
<style>
  body { margin:0; font-family: ui-monospace, monospace; display:flex; }
  .col { width:50%; padding:28px; box-sizing:border-box; }
  .light { background:#ffffff; color:#111; }
  .dark { background:#0d1117; color:#eee; }
  .stack { max-width:896px; margin:0 auto; display:flex; flex-wrap:wrap; gap:12px; justify-content:space-between; }
  .stack img { border-radius:0; }
</style>
</head>
<body>
  <div class="col light"><div class="stack">${pane("light")}</div></div>
  <div class="col dark"><div class="stack">${pane("dark")}</div></div>
</body>
</html>`;
  fs.writeFileSync(path.join(ROOT, "preview.html"), previewHtml);

  // Quick validation
  const files = fs.readdirSync(CARDS_DIR).filter((f) => f.endsWith(".svg"));
  let bytes = 0;
  for (const f of files) {
    const raw = fs.readFileSync(path.join(CARDS_DIR, f), "utf8");
    if (!raw.trim().startsWith("<svg") || !raw.trim().endsWith("</svg>")) {
      throw new Error(`Invalid SVG: ${f}`);
    }
    bytes += Buffer.byteLength(raw);
  }
  console.log(`[render] Generated ${files.length} valid SVGs (${(bytes / 1024).toFixed(1)} KB total) + README.md + preview.html`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
