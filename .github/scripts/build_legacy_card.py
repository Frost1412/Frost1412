"""Crop images/legacy-preview.jpg and blend it seamlessly into images/project-lecce.svg."""

from __future__ import annotations

import base64
import io
from pathlib import Path

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCE_PATH = REPO_ROOT / "images" / "legacy-preview.jpg"
OUTPUT_PATH = REPO_ROOT / "images" / "project-lecce.svg"


def encode_preview_image(path: Path) -> str:
    """Center-crop and resize the uploaded Legacy In Lecce screenshot to 640x310 base64 JPEG."""
    img = Image.open(path).convert("RGB")
    target_w, target_h = 640, 310
    target_ratio = target_w / target_h
    src_w, src_h = img.size
    src_ratio = src_w / src_h

    if src_ratio > target_ratio:
        new_w = int(src_h * target_ratio)
        left = (src_w - new_w) // 2
        img = img.crop((left, 0, left + new_w, src_h))
    else:
        new_h = int(src_w / target_ratio)
        top = (src_h - new_h) // 2
        img = img.crop((0, top, src_w, top + new_h))

    img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85, optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def render_card(b64_jpeg: str) -> str:
    """Render seamless qxbao-style Renaissance x Metaphor Tomus II card for Legacy In Lecce."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 310" width="100%" role="img" aria-label="Tomus II: Legacy In Lecce - Codex Regia">
  <defs>
    <linearGradient id="lcLeftFade" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#090507" stop-opacity="1"/>
      <stop offset="40%" stop-color="#0c0609" stop-opacity="0.98"/>
      <stop offset="56%" stop-color="#12080d" stop-opacity="0.78"/>
      <stop offset="76%" stop-color="#12080d" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#090507" stop-opacity="0.14"/>
    </linearGradient>
    <linearGradient id="lcVig" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#090507" stop-opacity="0.38"/>
      <stop offset="18%" stop-color="#090507" stop-opacity="0"/>
      <stop offset="82%" stop-color="#090507" stop-opacity="0"/>
      <stop offset="100%" stop-color="#090507" stop-opacity="0.48"/>
    </linearGradient>
    <linearGradient id="lcGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#9a7420"/>
      <stop offset="32%" stop-color="#f5d061"/>
      <stop offset="50%" stop-color="#fff8d6">
        <animate attributeName="offset" values="0.12;0.88;0.12" dur="5.5s" repeatCount="indefinite"/>
      </stop>
      <stop offset="72%" stop-color="#d4af37"/>
      <stop offset="100%" stop-color="#7c5611"/>
    </linearGradient>
    <linearGradient id="lcSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f5d061" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fff6c7" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#f5d061" stop-opacity="0"/>
    </linearGradient>
    <filter id="lcGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.6" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="lcClip"><rect width="1000" height="310" rx="14"/></clipPath>
  </defs>

  <g clip-path="url(#lcClip)">
    <!-- Solid Dark Obsidian Base -->
    <rect width="1000" height="310" fill="#090507"/>

    <!-- Legacy In Lecce Official Screenshot Blended on the Right -->
    <image href="data:image/jpeg;base64,{b64_jpeg}" x="360" y="0" width="640" height="310" preserveAspectRatio="xMidYMid slice"/>

    <!-- Seamless Horizontal Fade + Top/Bottom Vignette -->
    <rect width="1000" height="310" fill="url(#lcLeftFade)"/>
    <rect width="1000" height="310" fill="url(#lcVig)"/>

    <!-- Diagonal Golden Foil Sweep -->
    <g transform="skewX(-24)">
      <rect x="-240" y="-10" width="150" height="330" fill="url(#lcSheen)">
        <animate attributeName="x" values="-240;1280;-240" dur="9.8s" begin="1.4s" keyTimes="0;0.58;1" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Ornate Double Gilded Borders & Corner Filigree -->
    <rect x="8" y="8" width="984" height="294" rx="10" fill="none" stroke="url(#lcGold)" stroke-width="2.4"/>
    <rect x="15" y="15" width="970" height="280" rx="7" fill="none" stroke="#881337" stroke-width="1.2"/>
    <g stroke="#f5d061" stroke-width="2" fill="none" filter="url(#lcGlow)">
      <path d="M 15 54 L 15 15 L 54 15"/><circle cx="23" cy="23" r="2.6" fill="#f5d061"/>
      <path d="M 946 15 L 985 15 L 985 54"/><circle cx="977" cy="23" r="2.6" fill="#f5d061"/>
      <path d="M 15 256 L 15 295 L 54 295"/><circle cx="23" cy="287" r="2.6" fill="#f5d061"/>
      <path d="M 946 295 L 985 295 L 985 256"/><circle cx="977" cy="287" r="2.6" fill="#f5d061"/>
    </g>

    <!-- Top Chapter Tag -->
    <text x="44" y="48" font-family="Georgia, serif" font-size="12.5" font-weight="bold" letter-spacing="3" fill="#f5d061">
      TOMVS II  ·  ↗ ACTIVE TARGET
    </text>

    <!-- Main Project Title -->
    <text x="44" y="96" font-family="Georgia, serif" font-size="38" font-weight="bold" letter-spacing="1.6" fill="url(#lcGold)" filter="url(#lcGlow)">
      LEGACY IN LECCE
    </text>

    <!-- Subtitle / Description -->
    <text x="44" y="126" font-family="Georgia, serif" font-size="16" fill="#f4ecd8">
      CODEX REGIA — local-first Royal Studiolo built for
    </text>
    <text x="44" y="148" font-family="Georgia, serif" font-size="15.5" fill="#d8c398">
      Master's studies at the University of Salento (Lecce).
    </text>

    <!-- Repo Link Line -->
    <text x="44" y="175" font-family="Consolas, monospace" font-size="13" fill="#c5a059">
      ↗ github.com/Frost1412/Legacy_In_Lecce
    </text>

    <!-- qxbao-Style 3 Metric Callouts -->
    <g transform="translate(44, 214)">
      <text x="0" y="0" font-family="Georgia, serif" font-size="24" font-weight="bold" fill="#f5d061">Flask</text>
      <text x="0" y="18" font-family="Georgia, serif" font-size="11.5" fill="#d8c398">local engine</text>

      <text x="116" y="0" font-family="Georgia, serif" font-size="24" font-weight="bold" fill="#fff3b0">LaTeX</text>
      <text x="116" y="18" font-family="Georgia, serif" font-size="11.5" fill="#d8c398">MathJax notes</text>

      <text x="242" y="0" font-family="Georgia, serif" font-size="24" font-weight="bold" fill="#dc2626">Gemini</text>
      <text x="242" y="18" font-family="Georgia, serif" font-size="11.5" fill="#d8c398">study quizzes</text>
    </g>

    <!-- Tech Runestones -->
    <g transform="translate(44, 252)" font-family="Consolas, monospace" font-size="13" font-weight="bold">
      <rect x="0" y="0" width="76" height="30" rx="15" fill="#180c10" stroke="#d4af37" stroke-width="1.1"/>
      <text x="38" y="19.5" text-anchor="middle" fill="#f5d061">Python</text>

      <rect x="86" y="0" width="68" height="30" rx="15" fill="#180c10" stroke="#d4af37" stroke-width="1.1"/>
      <text x="120" y="19.5" text-anchor="middle" fill="#f5d061">Flask</text>

      <rect x="164" y="0" width="102" height="30" rx="15" fill="#180c10" stroke="#d4af37" stroke-width="1.1"/>
      <text x="215" y="19.5" text-anchor="middle" fill="#f5d061">JavaScript</text>

      <rect x="276" y="0" width="84" height="30" rx="15" fill="#180c10" stroke="#d4af37" stroke-width="1.1"/>
      <text x="318" y="19.5" text-anchor="middle" fill="#f5d061">MathJax</text>

      <rect x="370" y="0" width="104" height="30" rx="15" fill="#4c0810" stroke="#f5d061" stroke-width="1.2"/>
      <text x="422" y="19.5" text-anchor="middle" fill="#fff3b0">Gemini API</text>
    </g>
  </g>
</svg>
"""


def main() -> None:
    if not SOURCE_PATH.exists():
        print(f"Skipping Legacy card: {SOURCE_PATH} not found.")
        return
    b64 = encode_preview_image(SOURCE_PATH)
    OUTPUT_PATH.write_text(render_card(b64), encoding="utf-8")


if __name__ == "__main__":
    main()
