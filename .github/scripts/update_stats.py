"""Fetch live GitHub statistics for Frost1412 and render Metaphor: ReFantazio Illuminated Punk SVGs."""

from __future__ import annotations

import calendar as pycal
import json
import math
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "Frost1412")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
IMAGES_DIR = Path(__file__).resolve().parents[2] / "images"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        stargazerCount
        languages(first: 5, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""


def fetch_github_stats() -> dict:
    """Query GitHub GraphQL API using GITHUB_TOKEN."""
    if not GITHUB_TOKEN:
        raise RuntimeError("GITHUB_TOKEN is required to fetch live GraphQL stats.")

    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {GITHUB_TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": f"{USERNAME}-profile-updater",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]["user"]


def compute_streaks(weeks: list[dict]) -> tuple[int, int]:
    """Return (current_streak, longest_streak) from contribution calendar weeks."""
    days = [day for week in weeks for day in week["contributionDays"]]
    days.sort(key=lambda d: d["date"])

    longest = 0
    running = 0
    for day in days:
        if day["contributionCount"] > 0:
            running += 1
            longest = max(longest, running)
        else:
            running = 0

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    current = 0
    for day in reversed(days):
        if day["date"] > today:
            continue
        if day["contributionCount"] > 0:
            current += 1
        elif day["date"] == today:
            continue
        else:
            break

    return current, longest


def render_stats_svg(
    repos_count: int,
    stars_count: int,
    contributions: int,
    followers: int,
    top_langs: list[tuple[str, float]],
) -> str:
    """Render images/stats.svg as a Metaphor Royal Election Ranking Manifesto."""
    bar_colors = ["#B3262B", "#264A78", "#C4912A", "#1A1413"]
    lang_rows = []
    for idx, (lang, pct) in enumerate(top_langs[:4]):
        y_text = 14 + idx * 38
        y_bar = 22 + idx * 38
        width = max(18, int(392 * (pct / 100.0)))
        color = bar_colors[idx % len(bar_colors)]
        safe_lang = lang.replace("&", "&amp;")
        lang_rows.append(
            f'      <text x="0" y="{y_text}" fill="#1A1413">{safe_lang}</text>\n'
            f'      <text x="392" y="{y_text}" text-anchor="end" fill="#8C191D">{pct:.1f}%</text>\n'
            f'      <polygon points="4,{y_bar} 396,{y_bar} 390,{y_bar + 12} -2,{y_bar + 12}" fill="#DCCBA8" stroke="#1A1413" stroke-width="0.9"/>\n'
            f'      <polygon points="4,{y_bar} {4 + width},{y_bar} {width - 2},{y_bar + 12} -2,{y_bar + 12}" fill="{color}">\n'
            f'        <animate attributeName="opacity" values="0.82;1;0.82" dur="{2.4 + idx * 0.35:.2f}s" repeatCount="indefinite"/>\n'
            f'      </polygon>'
        )
    langs_block = "\n".join(lang_rows)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 280" width="100%" role="img" aria-label="Royal Election Ranking Manifesto">
  <defs>
    <linearGradient id="lgInk" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1E1716"/><stop offset="100%" stop-color="#130E0E"/>
    </linearGradient>
    <linearGradient id="lgParch" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F7F0E0"/><stop offset="100%" stop-color="#E2D1B1"/>
    </linearGradient>
    <linearGradient id="lgGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8C6214"/><stop offset="50%" stop-color="#FBF0C4"/><stop offset="100%" stop-color="#8C6214"/>
    </linearGradient>
    <pattern id="lgCross" width="9" height="9" patternUnits="userSpaceOnUse">
      <path d="M 0 9 L 9 0" stroke="#1A1413" stroke-width="0.6" opacity="0.11"/>
    </pattern>
    <clipPath id="lgClip"><polygon points="14,0 1000,0 986,280 0,280"/></clipPath>
  </defs>

  <g clip-path="url(#lgClip)">
    <!-- Split Ink Left × Sunlit Parchment Right -->
    <rect width="1000" height="280" fill="url(#lgInk)"/>
    <polygon points="502,0 1000,0 1000,280 468,280" fill="url(#lgParch)"/>
    <polygon points="502,0 1000,0 1000,280 468,280" fill="url(#lgCross)"/>
    <!-- Torn Carmine Seam -->
    <polygon points="498,0 516,0 500,66 510,140 486,214 494,280 474,280 466,214 490,140 480,66" fill="#B3262B"/>

    <!-- LEFT: ROYAL ELECTION RANKING -->
    <g transform="translate(36, 22)">
      <polygon points="8,0 412,0 400,34 -4,34" fill="#B3262B"/>
      <text x="204" y="22.5" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="13.5" font-weight="bold" letter-spacing="2.8" fill="#FBF0C4">
        ELECTION RANKING · {USERNAME.upper()}
      </text>
    </g>
    <!-- Giant Rank #1 Badge -->
    <g transform="translate(420, 88)">
      <circle r="24" fill="#E0AF3E" stroke="#1A1413" stroke-width="2"/>
      <text x="0" y="6" text-anchor="middle" font-family="Georgia, serif" font-size="14" font-weight="bold" fill="#1A1413">#1</text>
    </g>

    <g transform="translate(44, 102)" font-family="'Segoe UI', sans-serif" font-size="16" font-weight="bold">
      <text x="0" y="0" fill="#EFE4CA">Public Chronicles</text>
      <text x="342" y="0" text-anchor="end" font-family="Georgia, serif" font-size="22" fill="#E0AF3E">{repos_count}</text>
      <line x1="0" y1="12" x2="342" y2="12" stroke="#E0AF3E" stroke-width="0.8" opacity="0.35"/>

      <text x="0" y="42" fill="#EFE4CA">Total Stars Earned</text>
      <text x="342" y="42" text-anchor="end" font-family="Georgia, serif" font-size="22" fill="#E0AF3E">{stars_count}</text>
      <line x1="0" y1="54" x2="342" y2="54" stroke="#E0AF3E" stroke-width="0.8" opacity="0.35"/>

      <text x="0" y="84" fill="#EFE4CA">Contributions (Year)</text>
      <text x="342" y="84" text-anchor="end" font-family="Georgia, serif" font-size="22" fill="#D63B32">{contributions}</text>
      <line x1="0" y1="96" x2="342" y2="96" stroke="#B3262B" stroke-width="0.8" opacity="0.45"/>

      <text x="0" y="126" fill="#EFE4CA">Guild Allies (Followers)</text>
      <text x="342" y="126" text-anchor="end" font-family="Georgia, serif" font-size="22" fill="#8DB6E6">{followers}</text>
    </g>

    <!-- RIGHT: DOMINANT TONGUES (BRUSH STROKES ON PARCHMENT) -->
    <g transform="translate(544, 22)">
      <polygon points="8,0 402,0 390,34 -4,34" fill="#1A1413"/>
      <polygon points="8,0 24,0 12,34 -4,34" fill="#264A78"/>
      <text x="200" y="22.5" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="13.5" font-weight="bold" letter-spacing="2.8" fill="#F5D98B">
        DOMINANT TONGUES
      </text>
    </g>

    <g transform="translate(544, 90)" font-family="Consolas, monospace" font-size="14.5" font-weight="bold">
{langs_block}
    </g>

    <polygon points="20,6 992,6 980,274 8,274" fill="none" stroke="url(#lgGold)" stroke-width="2.2"/>
  </g>
</svg>
"""


def render_streak_svg(contributions: int, current_streak: int, longest_streak: int) -> str:
    """Render images/streak.svg as Metaphor's iconic tilted Date Scroll + Wax Streak Seal."""
    now = datetime.now(timezone.utc)
    month_abbr = now.strftime("%b").upper()
    day_num = now.strftime("%d")
    dow_abbr = now.strftime("%a").upper()

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 192" width="100%" role="img" aria-label="Royal Date Scroll and Streak Chronicle">
  <defs>
    <linearGradient id="skBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1A1413"/><stop offset="50%" stop-color="#241618"/><stop offset="100%" stop-color="#141923"/>
    </linearGradient>
    <linearGradient id="skGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8C6214"/><stop offset="50%" stop-color="#FBF0C4"/><stop offset="100%" stop-color="#8C6214"/>
    </linearGradient>
    <clipPath id="skClip"><polygon points="14,0 1000,0 986,192 0,192"/></clipPath>
  </defs>

  <g clip-path="url(#skClip)">
    <rect width="1000" height="192" fill="url(#skBg)"/>

    <!-- Left Giant Tilted Calendar Date Scroll (Iconic Metaphor Top-Left HUD!) -->
    <g transform="translate(26, 18) rotate(-2)">
      <polygon points="10,6 226,6 212,152 -4,152" fill="#8C191D"/>
      <polygon points="6,0 222,0 208,146 -8,146" fill="#EFE4CA" stroke="#1A1413" stroke-width="2.4"/>
      <rect x="6" y="0" width="214" height="32" fill="#1A1413"/>
      <text x="112" y="21" text-anchor="middle" font-family="Consolas, monospace" font-size="11.5" font-weight="bold" letter-spacing="2.4" fill="#E0AF3E">{month_abbr} · {dow_abbr}</text>
      <text x="108" y="106" text-anchor="middle" font-family="Georgia, serif" font-size="76" font-weight="bold" fill="#1A1413">{day_num}</text>
      <polygon points="12,118 202,118 198,138 8,138" fill="#B3262B"/>
      <text x="105" y="132" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="10.5" font-weight="bold" letter-spacing="2" fill="#FBF0C4">ACTIVE CAMPAIGN</text>
    </g>

    <!-- Diagonal Dividers -->
    <polygon points="274,0 286,0 258,192 246,192" fill="#B3262B"/>
    <polygon points="712,0 724,0 696,192 684,192" fill="#264A78"/>

    <!-- Total Contributions -->
    <text x="394" y="84" text-anchor="middle" font-family="Georgia, serif" font-size="48" font-weight="bold" fill="#E0AF3E">{contributions}</text>
    <polygon points="292,102 496,102 488,130 284,130" fill="#EFE4CA"/>
    <text x="390" y="121" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="11.5" font-weight="bold" letter-spacing="1.8" fill="#1A1413">TOTAL CONTRIBUTIONS</text>
    <text x="390" y="156" text-anchor="middle" font-family="Consolas, monospace" font-size="11" fill="#DCCBA8">LAST 365 DAYS</text>

    <!-- Center Current Streak Wax Seal -->
    <g transform="translate(596, 74)">
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="28s" repeatCount="indefinite"/>
        <circle r="48" fill="none" stroke="#E0AF3E" stroke-width="1.8" stroke-dasharray="14 6"/>
      </g>
      <circle r="38" fill="#8C191D" stroke="#FBF0C4" stroke-width="2.4"/>
      <text x="0" y="12" text-anchor="middle" font-family="Georgia, serif" font-size="32" font-weight="bold" fill="#FBF0C4">{current_streak}</text>
    </g>
    <text x="596" y="146" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="12.5" font-weight="bold" letter-spacing="2.2" fill="#E0AF3E">CURRENT STREAK</text>
    <!-- Press Turn Diamonds -->
    <g transform="translate(596, 166)">
      <polygon points="-24,0 -19,-5 -14,0 -19,5" fill="#E0AF3E"/>
      <polygon points="-8,0 -3,-5 2,0 -3,5" fill="#E0AF3E"/>
      <polygon points="8,0 13,-5 18,0 13,5" fill="#B3262B"/>
      <polygon points="24,0 29,-5 34,0 29,5" fill="#3B6EA5"/>
    </g>

    <!-- Longest Streak -->
    <text x="854" y="84" text-anchor="middle" font-family="Georgia, serif" font-size="48" font-weight="bold" fill="#8DB6E6">{longest_streak}</text>
    <polygon points="752,102 956,102 948,130 744,130" fill="#EFE4CA"/>
    <text x="850" y="121" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="11.5" font-weight="bold" letter-spacing="1.8" fill="#1A1413">LONGEST STREAK</text>
    <text x="850" y="156" text-anchor="middle" font-family="Consolas, monospace" font-size="11" fill="#DCCBA8">DAYS RECORD</text>

    <polygon points="20,6 992,6 980,186 8,186" fill="none" stroke="url(#skGold)" stroke-width="2"/>
  </g>
</svg>
"""


def render_heatmap_svg(weeks: list[dict], total_contributions: int) -> str:
    """Render images/heatmap.svg as Chiaroscuro Parchment Calendar + Torn Seam + Ink Log-Scale Bars."""
    month_names = ["", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    days = [day for week in weeks for day in week["contributionDays"]]
    days.sort(key=lambda d: d["date"])

    monthly: dict[str, int] = {}
    daily_map: dict[str, int] = {}
    active_days = 0
    peak_day_count = 0
    peak_day_date = "—"

    for day in days:
        count = day["contributionCount"]
        dt = day["date"]
        ym = dt[:7]
        daily_map[dt] = count
        monthly[ym] = monthly.get(ym, 0) + count
        if count > 0:
            active_days += 1
        if count > peak_day_count:
            peak_day_count = count
            peak_day_date = dt

    keys = sorted(monthly.keys())[-12:]
    if not keys:
        keys = ["2026-01"]
        monthly["2026-01"] = 0

    values = [monthly[k] for k in keys]
    peak_m_idx = values.index(max(values))
    focus_ym = keys[peak_m_idx]
    focus_year = int(focus_ym[:4])
    focus_month = int(focus_ym[5:7])
    focus_label = f"{month_names[focus_month]} {focus_year}"
    peak_month_name = month_names[focus_month]
    peak_month_val = max(values)

    # LEFT PANEL: SUNLIT PARCHMENT CALENDAR
    cal = pycal.Calendar(firstweekday=0)
    month_weeks = cal.monthdayscalendar(focus_year, focus_month)
    dow_labels = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]

    cal_x0 = 46
    cal_y0 = 104
    cell_w = 50
    cell_h = 35
    gap = 6

    dow_svg = []
    for c, label in enumerate(dow_labels):
        cx = cal_x0 + c * (cell_w + gap) + cell_w / 2
        fill = "#B3262B" if c >= 5 else "#264A78"
        dow_svg.append(
            f'      <text x="{cx:.1f}" y="{cal_y0 - 9}" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" font-weight="bold" letter-spacing="1.2" fill="{fill}">{label}</text>'
        )

    day_cells = []
    for r, wk in enumerate(month_weeks[:6]):
        for c, dnum in enumerate(wk):
            if dnum == 0:
                continue
            dt_str = f"{focus_year:04d}-{focus_month:02d}-{dnum:02d}"
            cnt = daily_map.get(dt_str, 0)
            x = cal_x0 + c * (cell_w + gap)
            y = cal_y0 + r * (cell_h + gap)
            is_peak = (dt_str == peak_day_date and cnt > 0)

            if is_peak:
                fill, stroke, sw, num_col, cnt_col = "#B3262B", "#1A1413", "2.4", "#FBF0C4", "#F5D98B"
            elif cnt >= 20:
                fill, stroke, sw, num_col, cnt_col = "#1A1413", "#B3262B", "1.8", "#EFE4CA", "#E0AF3E"
            elif cnt >= 10:
                fill, stroke, sw, num_col, cnt_col = "#264A78", "#1A1413", "1.6", "#FBF0C4", "#F5D98B"
            elif cnt > 0:
                fill, stroke, sw, num_col, cnt_col = "#E0AF3E", "#1A1413", "1.4", "#1A1413", "#8C191D"
            else:
                fill, stroke, sw, num_col, cnt_col = "#EAE0C8", "#C8B898", "0.9", "#786A56", "#786A56"

            pts_str = f"{x + 3},{y} {x + cell_w},{y} {x + cell_w - 3},{y + cell_h} {x},{y + cell_h}"
            extra = ""
            if is_peak:
                cx_p = x + cell_w / 2
                cy_p = y + cell_h / 2
                extra = (
                    f'\n      <circle cx="{cx_p:.1f}" cy="{cy_p:.1f}" r="18" fill="none" stroke="#B3262B" stroke-width="2">'
                    f'<animate attributeName="r" values="14;32" dur="2.1s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0.85;0" dur="2.1s" repeatCount="indefinite"/></circle>'
                )
            badge = (
                f'\n      <text x="{x + cell_w - 6:.1f}" y="{y + cell_h - 6:.1f}" text-anchor="end" font-family="Consolas, monospace" font-size="9.5" font-weight="bold" fill="{cnt_col}">{cnt}</text>'
                if cnt > 0
                else ""
            )
            day_cells.append(
                f'      <polygon points="{pts_str}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>\n'
                f'      <text x="{x + 8:.1f}" y="{y + 14:.1f}" font-family="Georgia, serif" font-size="11.5" font-weight="bold" fill="{num_col}">{dnum:02d}</text>{badge}{extra}'
            )

    dow_block = "\n".join(dow_svg)
    cal_block = "\n".join(day_cells)

    # RIGHT PANEL: 12-MONTH LOG-SCALE SPRINT BARS ON DARK WOODCUT INK
    bar_x0 = 498
    bar_bottom = 248
    bar_max_h = 114
    bar_w = 26
    bar_gap = 12
    max_log = math.log1p(max(peak_month_val, 1))

    bars_svg = []
    for i, (k, val) in enumerate(zip(keys, values)):
        m_lbl = month_names[int(k[5:7])]
        bx = bar_x0 + i * (bar_w + bar_gap)
        if val > 0:
            bh = max(20.0, (math.log1p(val) / max_log) * bar_max_h)
            by = bar_bottom - bh
            if i == peak_m_idx:
                bfill, bstroke, label_col = "url(#hmPeakBar)", "#FBF0C4", "#E0AF3E"
            else:
                bfill, bstroke, label_col = "url(#hmCobaltBar)", "#8DB6E6", "#8DB6E6"
            bars_svg.append(
                f'      <polygon points="{bx + 3},{by:.1f} {bx + bar_w + 3},{by:.1f} {bx + bar_w},{bar_bottom} {bx},{bar_bottom}" fill="{bfill}" stroke="{bstroke}" stroke-width="1.3"/>\n'
                f'      <text x="{bx + bar_w / 2 + 3:.1f}" y="{by - 7:.1f}" text-anchor="middle" font-family="Consolas, monospace" font-size="11" font-weight="bold" fill="{label_col}">{val}</text>'
            )
            if i == peak_m_idx:
                bars_svg.append(
                    f'      <polygon points="{bx + bar_w / 2 + 3:.1f},{by - 32:.1f} {bx + bar_w / 2 + 10:.1f},{by - 22:.1f} {bx + bar_w / 2 + 3:.1f},{by - 25:.1f} {bx + bar_w / 2 - 4:.1f},{by - 22:.1f}" fill="#E0AF3E"/>'
                )
        else:
            bars_svg.append(
                f'      <polygon points="{bx + 2},{bar_bottom - 5} {bx + bar_w + 2},{bar_bottom - 5} {bx + bar_w},{bar_bottom} {bx},{bar_bottom}" fill="#2B2220" stroke="#423430" stroke-width="0.7"/>'
            )
        bars_svg.append(
            f'      <text x="{bx + bar_w / 2:.1f}" y="{bar_bottom + 18}" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" font-weight="{"bold" if val > 0 else "normal"}" fill="{"#E0AF3E" if i == peak_m_idx else ("#EFE4CA" if val > 0 else "#7B6E68")}">{m_lbl}</text>'
        )
    bars_block = "\n".join(bars_svg)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 362" width="100%" role="img" aria-label="Royal Deadline Calendar and 12-Month Log-Scale Campaign">
  <defs>
    <linearGradient id="hmParch" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F7F0E0"/><stop offset="100%" stop-color="#E2D1B1"/>
    </linearGradient>
    <linearGradient id="hmInk" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#1E1716"/><stop offset="100%" stop-color="#141923"/>
    </linearGradient>
    <linearGradient id="hmGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8C6214"/><stop offset="50%" stop-color="#FBF0C4"/><stop offset="100%" stop-color="#8C6214"/>
    </linearGradient>
    <linearGradient id="hmPeakBar" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FBF0C4"/><stop offset="38%" stop-color="#E0AF3E"/><stop offset="100%" stop-color="#B3262B"/>
    </linearGradient>
    <linearGradient id="hmCobaltBar" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#8DB6E6"/><stop offset="100%" stop-color="#264A78"/>
    </linearGradient>
    <pattern id="hmCross" width="9" height="9" patternUnits="userSpaceOnUse">
      <path d="M 0 9 L 9 0" stroke="#1A1413" stroke-width="0.6" opacity="0.11"/>
    </pattern>
    <clipPath id="hmClip"><polygon points="14,0 1000,0 986,362 0,362"/></clipPath>
  </defs>

  <g clip-path="url(#hmClip)">
    <!-- Split Sunlit Parchment Calendar × Dark Woodcut Ink Log-Scale Bars -->
    <rect width="1000" height="362" fill="url(#hmInk)"/>
    <polygon points="0,0 472,0 456,64 468,136 446,208 460,282 436,362 0,362" fill="url(#hmParch)"/>
    <polygon points="0,0 472,0 456,64 468,136 446,208 460,282 436,362 0,362" fill="url(#hmCross)"/>

    <!-- Torn Carmine Paper Seam -->
    <polygon points="468,0 486,0 470,64 482,136 460,208 474,282 450,362 432,362 456,282 442,208 464,136 452,64" fill="#B3262B"/>
    <polyline points="490,0 474,64 486,136 464,208 478,282 454,362" fill="none" stroke="#E0AF3E" stroke-width="2.4"/>

    <!-- LEFT HEADER -->
    <g transform="translate(42, 22)">
      <polygon points="8,0 282,0 274,30 0,30" fill="#1A1413"/>
      <polygon points="8,0 22,0 14,30 0,30" fill="#B3262B"/>
      <text x="148" y="20" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="12" font-weight="bold" letter-spacing="2.2" fill="#F5D98B">
        ROYAL CALENDAR · {focus_label}
      </text>
    </g>
    <text x="340" y="42" font-family="Consolas, monospace" font-size="10.5" font-weight="bold" fill="#B3262B">● PEAK</text>

    <!-- CALENDAR GRID -->
    <g>
{dow_block}
{cal_block}
    </g>

    <!-- RIGHT HEADER -->
    <g transform="translate(500, 22)">
      <polygon points="8,0 328,0 320,30 0,30" fill="#B3262B" stroke="#E0AF3E" stroke-width="1.2"/>
      <text x="164" y="20" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="12" font-weight="bold" letter-spacing="2.4" fill="#FBF0C4">
        12-MONTH MOMENTUM (LOG SCALE)
      </text>
    </g>
    <text x="844" y="42" font-family="Consolas, monospace" font-size="10" fill="#E0AF3E">ACTIVE: {active_days}d</text>

    <line x1="490" y1="136" x2="964" y2="136" stroke="#E0AF3E" stroke-width="0.6" stroke-dasharray="4 6" opacity="0.28"/>
    <line x1="490" y1="192" x2="964" y2="192" stroke="#3B6EA5" stroke-width="0.6" stroke-dasharray="4 6" opacity="0.28"/>
    <line x1="490" y1="{bar_bottom}" x2="964" y2="{bar_bottom}" stroke="#E0AF3E" stroke-width="1.8"/>

    <!-- LOG-SCALE BARS -->
    <g>
{bars_block}
    </g>

    <!-- BOTTOM SUMMARY PLAQUE -->
    <g transform="translate(490, 290)">
      <polygon points="6,0 478,0 470,48 -2,48" fill="#EFE4CA" stroke="#1A1413" stroke-width="2"/>
      <line x1="158" y1="8" x2="158" y2="40" stroke="#B3262B" stroke-width="1.4"/>
      <line x1="316" y1="8" x2="316" y2="40" stroke="#264A78" stroke-width="1.4"/>
      <text x="79" y="20" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" font-weight="bold" fill="#264A78">TOTAL YEAR</text>
      <text x="79" y="39" text-anchor="middle" font-family="Georgia, serif" font-size="17.5" font-weight="bold" fill="#1A1413">{total_contributions}</text>
      <text x="237" y="20" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" font-weight="bold" fill="#8C191D">PEAK MONTH</text>
      <text x="237" y="39" text-anchor="middle" font-family="Georgia, serif" font-size="16" font-weight="bold" fill="#8C191D">{peak_month_name} · {peak_month_val}</text>
      <text x="394" y="20" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" font-weight="bold" fill="#264A78">BEST DAY</text>
      <text x="394" y="39" text-anchor="middle" font-family="Georgia, serif" font-size="16" font-weight="bold" fill="#1A1413">{peak_day_count} ({peak_day_date[5:]})</text>
    </g>

    <polygon points="20,6 992,6 980,356 8,356" fill="none" stroke="url(#hmGold)" stroke-width="2.2"/>
  </g>
</svg>
"""


def main() -> None:
    user = fetch_github_stats()
    repos = user["repositories"]
    repos_count = repos["totalCount"]
    stars_count = sum(node["stargazerCount"] for node in repos["nodes"])
    followers = user["followers"]["totalCount"]

    lang_totals: dict[str, int] = {}
    for node in repos["nodes"]:
        for edge in node["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_totals[name] = lang_totals.get(name, 0) + edge["size"]

    total_bytes = sum(lang_totals.values()) or 1
    top_langs = [
        (name, size * 100.0 / total_bytes)
        for name, size in sorted(lang_totals.items(), key=lambda kv: kv[1], reverse=True)
    ]

    calendar = user["contributionsCollection"]["contributionCalendar"]
    contributions = calendar["totalContributions"]
    current_streak, longest_streak = compute_streaks(calendar["weeks"])

    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    (IMAGES_DIR / "stats.svg").write_text(
        render_stats_svg(repos_count, stars_count, contributions, followers, top_langs),
        encoding="utf-8",
    )
    (IMAGES_DIR / "streak.svg").write_text(
        render_streak_svg(contributions, current_streak, longest_streak),
        encoding="utf-8",
    )
    (IMAGES_DIR / "heatmap.svg").write_text(
        render_heatmap_svg(calendar["weeks"], contributions),
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
