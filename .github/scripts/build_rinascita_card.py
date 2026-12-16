"""Download Re.Rinascita's banner.jpg, resize it, and blend it seamlessly into images/project-rinascita.svg."""

from __future__ import annotations

import base64
import io
import urllib.request
from pathlib import Path

from PIL import Image

BANNER_URL = "https://raw.githubusercontent.com/Frost1412/Re.Rinascita/main/assets/readme/banner.jpg"
OUTPUT_PATH = Path(__file__).resolve().parents[2] / "images" / "project-rinascita.svg"


def fetch_and_encode_banner() -> str:
    """Fetch banner.jpg, center-crop/resize to 640x310, compress to compact base64 JPEG."""
    req = urllib.request.Request(BANNER_URL, headers={"User-Agent": "Frost1412-profile-builder"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        raw_bytes = resp.read()

    img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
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
    img.save(buf, format="JPEG", quality=84, optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def render_card(b64_jpeg: str) -> str:
    """Render seamless qxbao-style Renaissance x Metaphor Tomus I card for Re.Rinascita."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 310" width="100%" role="img" aria-label="Tomus I: Re.Rinascita - Pixel-Art God Simulator">
  <defs>
    <linearGradient id="rrLeftFade" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#090507" stop-opacity="1"/>
      <stop offset="40%" stop-color="#0c0609" stop-opacity="0.98"/>
      <stop offset="56%" stop-color="#12080d" stop-opacity="0.80"/>
      <stop offset="76%" stop-color="#12080d" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#090507" stop-opacity="0.14"/>
    </linearGradient>
    <linearGradient id="rrVig" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#090507" stop-opacity="0.38"/>
      <stop offset="18%" stop-color="#090507" stop-opacity="0"/>
      <stop offset="82%" stop-color="#090507" stop-opacity="0"/>
      <stop offset="100%" stop-color="#090507" stop-opacity="0.48"/>
    </linearGradient>
    <linearGradient id="rrGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#9a7420"/>
      <stop offset="32%" stop-color="#f5d061"/>
      <stop offset="50%" stop-color="#fff8d6">
        <animate attributeName="offset" values="0.12;0.88;0.12" dur="5.2s" repeatCount="indefinite"/>
      </stop>
      <stop offset="72%" stop-color="#d4af37"/>
      <stop offset="100%" stop-color="#7c5611"/>
    </linearGradient>
    <linearGradient id="rrSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f5d061" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fff6c7" stop-opacity="0.15"/>
      <stop offset="100%" stop-color="#f5d061" stop-opacity="0"/>
    </linearGradient>
    <filter id="rrGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.6" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="rrClip"><rect width="1000" height="310" rx="14"/></clipPath>
  </defs>

  <g clip-path="url(#rrClip)">
    <!-- Solid Dark Obsidian Base -->
    <rect width="1000" height="310" fill="#090507"/>

    <!-- Official Re.Rinascita Pixel-Art Banner Blended on the Right -->
    <image href="data:image/jpeg;base64,{b64_jpeg}" x="360" y="0" width="640" height="310" preserveAspectRatio="xMidYMid slice"/>

    <!-- Seamless qxbao-Style Horizontal Fade + Soft Top/Bottom Vignette -->
    <rect width="1000" height="310" fill="url(#rrLeftFade)"/>
    <rect width="1000" height="310" fill="url(#rrVig)"/>

    <!-- Diagonal Golden Foil Sweep -->
    <g transform="skewX(-24)">
      <rect x="-240" y="-10" width="150" height="330" fill="url(#rrSheen)">
        <animate attributeName="x" values="-240;1280;-240" dur="9.4s" keyTimes="0;0.58;1" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Ornate Double Gilded Borders & Corner Filigree -->
    <rect x="8" y="8" width="984" height="294" rx="10" fill="none" stroke="url(#rrGold)" stroke-width="2.4"/>
    <rect x="15" y="15" width="970" height="280" rx="7" fill="none" stroke="#881337" stroke-width="1.2"/>
    <g stroke="#f5d061" stroke-width="2" fill="none" filter="url(#rrGlow)">
      <path d="M 15 54 L 15 15 L 54 15"/><circle cx="23" cy="23" r="2.6" fill="#f5d061"/>
      <path d="M 946 15 L 985 15 L 985 54"/><circle cx="977" cy="23" r="2.6" fill="#f5d061"/>
      <path d="M 15 256 L 15 295 L 54 295"/><circle cx="23" cy="287" r="2.6" fill="#f5d061"/>
      <path d="M 946 295 L 985 295 L 985 256"/><circle cx="977" cy="287" r="2.6" fill="#f5d061"/>
    </g>

    <!-- Top Chapter Tag -->
    <text x="44" y="48" font-family="Georgia, serif" font-size="12.5" font-weight="bold" letter-spacing="3" fill="#f5d061">
      TOMVS I  ·  ♐ NEW FLAGSHIP
    </text>

    <!-- Main Project Title -->
    <text x="44" y="96" font-family="Georgia, serif" font-size="42" font-weight="bold" letter-spacing="1.8" fill="url(#rrGold)" filter="url(#rrGlow)">
      RE.RINASCITA
    </text>

    <!-- Subtitle / Description -->
    <text x="44" y="126" font-family="Georgia, serif" font-size="16" fill="#f4ecd8">
      Pixel-art god sandbox on the web — sculpt fbm2D worlds,
    </text>
    <text x="44" y="148" font-family="Georgia, serif" font-size="15.5" fill="#d8c398">
      guide civilizations &amp; diplomacy, or unleash Meteor &amp; Lightning.
    </text>

    <!-- Repo Link Line -->
    <text x="44" y="175" font-family="Consolas, monospace" font-size="13" fill="#c5a059">
      ↗ github.com/Frost1412/Re.Rinascita
    </text>

    <!-- qxbao-Style 3 Metric Callouts -->
    <g transform="translate(44, 214)">
      <text x="0" y="0" font-family="Georgia, serif" font-size="25" font-weight="bold" fill="#f5d061">4</text>
      <text x="0" y="18" font-family="Georgia, serif" font-size="11.5" fill="#d8c398">civilizations</text>

      <text x="128" y="0" font-family="Georgia, serif" font-size="25" font-weight="bold" fill="#fff3b0">fbm2D</text>
      <text x="128" y="18" font-family="Georgia, serif" font-size="11.5" fill="#d8c398">world engine</text>

      <text x="276" y="0" font-family="Georgia, serif" font-size="25" font-weight="bold" fill="#dc2626">LIVE</text>
      <text x="276" y="18" font-family="Georgia, serif" font-size="11.5" fill="#d8c398">GitHub Pages</text>
    </g>

    <!-- Tech Runestones -->
    <g transform="translate(44, 252)" font-family="Consolas, monospace" font-size="13" font-weight="bold">
      <rect x="0" y="0" width="98" height="30" rx="15" fill="#180c10" stroke="#d4af37" stroke-width="1.1"/>
      <text x="49" y="19.5" text-anchor="middle" fill="#f5d061">JavaScript</text>

      <rect x="108" y="0" width="116" height="30" rx="15" fill="#180c10" stroke="#d4af37" stroke-width="1.1"/>
      <text x="166" y="19.5" text-anchor="middle" fill="#f5d061">HTML5 Canvas</text>

      <rect x="234" y="0" width="88" height="30" rx="15" fill="#180c10" stroke="#d4af37" stroke-width="1.1"/>
      <text x="278" y="19.5" text-anchor="middle" fill="#f5d061">World AI</text>

      <rect x="332" y="0" width="116" height="30" rx="15" fill="#4c0810" stroke="#f5d061" stroke-width="1.2"/>
      <text x="390" y="19.5" text-anchor="middle" fill="#fff3b0">GitHub Pages</text>
    </g>
  </g>
</svg>
"""


def main() -> None:
    b64 = fetch_and_encode_banner()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(render_card(b64), encoding="utf-8")


if __name__ == "__main__":
    main()
