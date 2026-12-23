import path from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";

const __dirname = path.dirname(fileURLToPath(import.meta.url));

function emblemSvg(bg, fg, mid, accent) {
  return `<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 512 512">
  <rect width="512" height="512" fill="${bg}"/>
  <path d="M56 128V56H128 M384 56H456V128 M456 384V456H384 M128 456H56V384"
        fill="none" stroke="${mid}" stroke-width="24" stroke-linecap="square"/>
  <polygon points="172,84 340,84 428,172 428,340 340,428 172,428 84,340 84,172"
           fill="none" stroke="${fg}" stroke-width="28" stroke-linejoin="miter"/>
  <path d="M134 334V178H178L244 282V178H284V334H240L174 230V334Z" fill="${fg}"/>
  <polygon points="304,178 386,178 386,214 342,334 302,334 346,214 304,214" fill="${accent}"/>
  <rect x="134" y="362" width="252" height="14" fill="${mid}"/>
</svg>`;
}

// High-contrast master on pure white (plain white -> empty squares in 40x40 mosaic)
await sharp(Buffer.from(emblemSvg("#FFFFFF", "#0A0A0A", "#686868", "#242424")))
  .png()
  .toFile(path.join(__dirname, "avatar.png"));

// Matching upload-ready dark GitHub avatar (Arctic Obsidian + Ice White + Cyan-Teal + Lime notch)
await sharp(Buffer.from(emblemSvg("#0B1116", "#ECF4F7", "#233945", "#35D2DC")))
  .png()
  .toFile(path.join(__dirname, "github-avatar.png"));

console.log("[avatar] Generated profile/avatar.png and profile/github-avatar.png (512x512)");
