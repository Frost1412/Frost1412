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
    """Render Metaphor: ReFantazio Bounty I card for Re.Rinascita."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 310" width="100%" role="img" aria-label="Bounty I: Re.Rinascita - Pixel-Art God Simulator">
  <style>
    @media (prefers-reduced-motion: no-preference) {{
      .card-title {{ animation: card-title-in 730ms cubic-bezier(.15,.75,.22,1) 200ms both; }}
      .card-sweep {{ animation: sweep 6.8s ease-in-out infinite; }}
      @keyframes card-title-in {{ from {{ opacity: .25; transform: translateX(-24px); }} to {{ opacity: 1; transform: none; }} }}
      @keyframes sweep {{ 0%,12% {{ transform: none; }} 33%,100% {{ transform: translateX(1510px); }} }}
      .quest-frame {{ animation: frame-breathe 5.4s ease-in-out infinite; }}
      @keyframes frame-breathe {{ 0%,100% {{ opacity: .43; }} 50% {{ opacity: .86; }} }}
      .quest-edge {{ stroke-dasharray: 45 270; animation: quest-edge 3.2s linear infinite; }}
      @keyframes quest-edge {{ to {{ stroke-dashoffset: -315; }} }}
    }}
  </style>
  <defs>
    <linearGradient id="rrFade" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0B1722" stop-opacity="1"/>
      <stop offset="46%" stop-color="#101D2A" stop-opacity="0.96"/>
      <stop offset="64%" stop-color="#101D2A" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#0B1722" stop-opacity="0.12"/>
    </linearGradient>
    <linearGradient id="rrGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#71BDC0"/>
      <stop offset="50%" stop-color="#FBEDD4">
      </stop>
      <stop offset="100%" stop-color="#71BDC0"/>
    </linearGradient>
    <linearGradient id="rrSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FBEDD4" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FBEDD4" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#FBEDD4" stop-opacity="0"/>
    </linearGradient>
    <filter id="rrGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.8" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="rrClip"><polygon points="16,0 1000,0 984,310 0,310"/></clipPath>
    <clipPath id="rrLeftClip"><polygon points="0,0 592,0 508,310 0,310"/></clipPath>
  </defs>

  <g clip-path="url(#rrClip)">
    <rect width="1000" height="310" fill="#0B1722"/>
    <!-- Official Re.Rinascita Pixel-Art Banner (focused on vibrant pixel world, avoiding dark title overlap) -->
    <image href="data:image/jpeg;base64,{b64_jpeg}" x="460" y="0" width="540" height="310" preserveAspectRatio="xMaxYMid slice" opacity="0.92"/>
    <rect x="460" y="0" width="540" height="310" fill="#0B1722" opacity="0.16"/>
    <rect width="1000" height="310" fill="url(#rrFade)"/>

    <!-- Left Slanted Dark Panel + Crimson/Gold Slash Divider -->
    <polygon points="0,0 592,0 508,310 0,310" fill="#101D2A" opacity="0.96"/>
    <polygon points="588,0 604,0 520,310 504,310" fill="#CE392F"/>
    <polygon points="610,0 616,0 532,310 526,310" fill="#86D0CB"/>

    <!-- Diagonal Sheen Sweep -->
    <g transform="skewX(-24)">
      <rect class="card-sweep" x="-240" y="-10" width="130" height="330" fill="url(#rrSheen)">
      </rect>
    </g>

    <!-- Top Bounty Ribbon -->
    <g transform="translate(36, 22)">
      <polygon points="8,0 288,0 278,28 -2,28" fill="#F8EFDC"/>
      <text x="138" y="18.5" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="11" font-weight="bold" letter-spacing="2.4" fill="#101D2A">BOUNTY I · NEW FLAGSHIP ♐</text>
    </g>

    <!-- Wax Seal Top-Right -->
    <g transform="translate(932, 52)">
      <circle r="26" fill="#9D2F32" stroke="#86D0CB" stroke-width="2.2"/>
      <text x="0" y="6" text-anchor="middle" font-family="Georgia, serif" font-size="18" font-weight="bold" fill="#FBEDD4">I</text>
    </g>

    <!-- Title & Copy -->
    <text class="card-title" x="38" y="96" font-family="Georgia, serif" font-size="40" font-weight="bold" font-style="italic" letter-spacing="1.6" fill="url(#rrGold)" filter="url(#rrGlow)">RE.RINASCITA</text>
    <text x="38" y="128" font-family="'Segoe UI', sans-serif" font-size="15.5" font-weight="bold" fill="#F8EFDC">Pixel-art god sandbox on the web — sculpt fbm2D worlds,</text>
    <text x="38" y="150" font-family="'Segoe UI', sans-serif" font-size="14.5" fill="#DFCFAF">guide civilizations &amp; diplomacy, or unleash Meteor &amp; Lightning.</text>
    <text x="38" y="177" font-family="Consolas, monospace" font-size="12.5" fill="#7FCBD1">↗ github.com/Frost1412/Re.Rinascita</text>

    <!-- 3 Metrics -->
    <g transform="translate(38, 218)">
      <text x="0" y="0" font-family="Georgia, serif" font-size="25" font-weight="bold" fill="#86D0CB">4</text>
      <text x="0" y="17" font-family="Consolas, monospace" font-size="10.5" fill="#DFCFAF">CIVILIZATIONS</text>
      <text x="128" y="0" font-family="Georgia, serif" font-size="24" font-weight="bold" fill="#FBEDD4">fbm2D</text>
      <text x="128" y="17" font-family="Consolas, monospace" font-size="10.5" fill="#DFCFAF">WORLD ENGINE</text>
      <text x="276" y="0" font-family="Georgia, serif" font-size="24" font-weight="bold" fill="#FF6D5A">LIVE</text>
      <text x="276" y="17" font-family="Consolas, monospace" font-size="10.5" fill="#DFCFAF">GITHUB PAGES</text>
    </g>

    <!-- Skewed Runestone Tags -->
    <g transform="translate(38, 254)" font-family="Consolas, monospace" font-size="12.5" font-weight="bold">
      <polygon points="8,0 106,0 98,28 0,28" fill="#1C2B39" stroke="#86D0CB" stroke-width="1.2"/><text x="53" y="18" text-anchor="middle" fill="#F8EFDC">JavaScript</text>
      <polygon points="118,0 232,0 224,28 110,28" fill="#1C2B39" stroke="#86D0CB" stroke-width="1.2"/><text x="171" y="18" text-anchor="middle" fill="#F8EFDC">HTML5 Canvas</text>
      <polygon points="244,0 330,0 322,28 236,28" fill="#1C2B39" stroke="#7FCBD1" stroke-width="1.2"/><text x="283" y="18" text-anchor="middle" fill="#7FCBD1">World AI</text>
      <polygon points="342,0 452,0 444,28 334,28" fill="#9D2F32" stroke="#FBEDD4" stroke-width="1.2"/><text x="393" y="18" text-anchor="middle" fill="#FBEDD4">GitHub Pages</text>
    </g>

    <path class="quest-edge" d="M602 9L522 300" fill="none" stroke="#f9e3ac" stroke-width="3" opacity=".8"/>
    <polygon class="quest-frame" points="22,6 992,6 978,304 8,304" fill="none" stroke="url(#rrGold)" stroke-width="1.8" opacity="0.58"/>
  </g>
</svg>
"""


def main() -> None:
    b64 = fetch_and_encode_banner()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(render_card(b64), encoding="utf-8")


if __name__ == "__main__":
    main()
