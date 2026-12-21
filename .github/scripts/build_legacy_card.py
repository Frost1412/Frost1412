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
    """Render Metaphor: ReFantazio Bounty II card for Legacy In Lecce."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 310" width="100%" role="img" aria-label="Bounty II: Legacy In Lecce - Codex Regia">
  <defs>
    <linearGradient id="lcFade" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0B090C" stop-opacity="1"/>
      <stop offset="46%" stop-color="#0D0A0E" stop-opacity="0.96"/>
      <stop offset="64%" stop-color="#0D0A0E" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#0B090C" stop-opacity="0.12"/>
    </linearGradient>
    <linearGradient id="lcGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#9A6E14"/>
      <stop offset="50%" stop-color="#FFF5C8">
        <animate attributeName="offset" values="0.12;0.88;0.12" dur="5.2s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="#9A6E14"/>
    </linearGradient>
    <linearGradient id="lcSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFF4C4" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFF4C4" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="#FFF4C4" stop-opacity="0"/>
    </linearGradient>
    <filter id="lcGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.8" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="lcClip"><polygon points="16,0 1000,0 984,310 0,310"/></clipPath>
  </defs>

  <g clip-path="url(#lcClip)">
    <rect width="1000" height="310" fill="#0B090C"/>
    <!-- Legacy In Lecce Screenshot on the Right (clean UI crop with soft left fade so no mid-word cut) -->
    <image href="data:image/jpeg;base64,{b64_jpeg}" x="520" y="0" width="480" height="310" preserveAspectRatio="xMaxYMid slice"/>
    <rect x="520" y="0" width="120" height="310" fill="url(#lcFade)"/>
    <rect width="1000" height="310" fill="url(#lcFade)"/>

    <!-- Left Slanted Dark Panel + Teal/Gold Slash Divider -->
    <polygon points="0,0 592,0 508,310 0,310" fill="#0D0A0E" opacity="0.96"/>
    <polygon points="588,0 604,0 520,310 504,310" fill="#3B6EA5"/>
    <polygon points="610,0 616,0 532,310 526,310" fill="#E0AF3E"/>

    <!-- Diagonal Sheen Sweep -->
    <g transform="skewX(-24)">
      <rect x="-240" y="-10" width="130" height="330" fill="url(#lcSheen)">
        <animate attributeName="x" values="-240;1280;-240" dur="9.4s" begin="1.4s" keyTimes="0;0.58;1" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Top Bounty Ribbon -->
    <g transform="translate(36, 22)">
      <polygon points="8,0 288,0 278,28 -2,28" fill="#F2E8D5"/>
      <text x="138" y="18.5" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="11" font-weight="bold" letter-spacing="2.4" fill="#0D0A0E">BOUNTY II · MAIN QUEST</text>
    </g>

    <!-- Wax Seal Top-Right -->
    <g transform="translate(932, 52)">
      <circle r="26" fill="#264A78" stroke="#E0AF3E" stroke-width="2.2"/>
      <text x="0" y="6" text-anchor="middle" font-family="Georgia, serif" font-size="16" font-weight="bold" fill="#FFF4C4">II</text>
    </g>

    <!-- Title & Copy -->
    <text x="38" y="96" font-family="Georgia, serif" font-size="38" font-weight="bold" letter-spacing="1.4" fill="url(#lcGold)" filter="url(#lcGlow)">LEGACY IN LECCE</text>
    <text x="38" y="128" font-family="'Segoe UI', sans-serif" font-size="15.5" font-weight="bold" fill="#F2E8D5">CODEX REGIA — local-first Royal Studiolo built for</text>
    <text x="38" y="150" font-family="'Segoe UI', sans-serif" font-size="14.5" fill="#DFCFAF">Master's studies at the University of Salento (Lecce).</text>
    <text x="38" y="177" font-family="Consolas, monospace" font-size="12.5" fill="#3B6EA5">↗ github.com/Frost1412/Legacy_In_Lecce</text>

    <!-- 3 Metrics -->
    <g transform="translate(38, 218)">
      <text x="0" y="0" font-family="Georgia, serif" font-size="24" font-weight="bold" fill="#E0AF3E">Flask</text>
      <text x="0" y="17" font-family="Consolas, monospace" font-size="10.5" fill="#DFCFAF">LOCAL ENGINE</text>
      <text x="116" y="0" font-family="Georgia, serif" font-size="24" font-weight="bold" fill="#FFF4C4">LaTeX</text>
      <text x="116" y="17" font-family="Consolas, monospace" font-size="10.5" fill="#DFCFAF">MATHJAX NOTES</text>
      <text x="242" y="0" font-family="Georgia, serif" font-size="24" font-weight="bold" fill="#D63B32">Gemini</text>
      <text x="242" y="17" font-family="Consolas, monospace" font-size="10.5" fill="#DFCFAF">STUDY QUIZZES</text>
    </g>

    <!-- Skewed Runestone Tags -->
    <g transform="translate(38, 254)" font-family="Consolas, monospace" font-size="12.5" font-weight="bold">
      <polygon points="8,0 82,0 74,28 0,28" fill="#171118" stroke="#E0AF3E" stroke-width="1.2"/><text x="41" y="18" text-anchor="middle" fill="#F2E8D5">Python</text>
      <polygon points="92,0 158,0 150,28 84,28" fill="#171118" stroke="#E0AF3E" stroke-width="1.2"/><text x="121" y="18" text-anchor="middle" fill="#F2E8D5">Flask</text>
      <polygon points="168,0 264,0 256,28 160,28" fill="#171118" stroke="#3B6EA5" stroke-width="1.2"/><text x="212" y="18" text-anchor="middle" fill="#3B6EA5">JavaScript</text>
      <polygon points="274,0 354,0 346,28 266,28" fill="#171118" stroke="#3B6EA5" stroke-width="1.2"/><text x="310" y="18" text-anchor="middle" fill="#3B6EA5">MathJax</text>
      <polygon points="364,0 462,0 454,28 356,28" fill="#8B1228" stroke="#FFF4C4" stroke-width="1.2"/><text x="409" y="18" text-anchor="middle" fill="#FFF4C4">Gemini API</text>
    </g>

    <polygon points="22,6 992,6 978,304 8,304" fill="none" stroke="url(#lcGold)" stroke-width="1.8" opacity="0.58"/>
    <polygon points="22,6 992,6 978,304 8,304" fill="none" stroke="#3B6EA5" stroke-width="2.6" stroke-dasharray="140 2420">
      <animate attributeName="stroke-dashoffset" from="0" to="2560" dur="4.6s" repeatCount="indefinite"/>
    </polygon>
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
