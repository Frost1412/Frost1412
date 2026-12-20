"""Fetch live GitHub statistics for Frost1412 and render Renaissance-themed SVGs."""

from __future__ import annotations

import json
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
            # Today hasn't ended yet; don't break streak if 0 today.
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
    """Render images/stats.svg in Metaphor: ReFantazio Royal Ranking style."""
    bar_colors = ["#F2C14E", "#C41E3A", "#2AA8A4", "#E5D5B7"]
    lang_rows = []
    for idx, (lang, pct) in enumerate(top_langs[:4]):
        y_text = 14 + idx * 36
        y_bar = 22 + idx * 36
        width = max(14, int(406 * (pct / 100.0)))
        dur = 1.2 + idx * 0.2
        color = bar_colors[idx % len(bar_colors)]
        safe_lang = lang.replace("&", "&amp;")
        lang_rows.append(
            f'      <text x="0" y="{y_text}" fill="#F2E8D5">{safe_lang}</text>\n'
            f'      <text x="406" y="{y_text}" text-anchor="end" fill="#F2C14E">{pct:.1f}%</text>\n'
            f'      <polygon points="4,{y_bar} 410,{y_bar} 404,{y_bar + 10} -2,{y_bar + 10}" fill="#1E1822"/>\n'
            f'      <polygon points="4,{y_bar} {4 + width},{y_bar} {width - 2},{y_bar + 10} -2,{y_bar + 10}" fill="{color}">\n'
            f'        <animate attributeName="opacity" values="0.72;1;0.72" dur="{2.2 + idx * 0.35:.2f}s" repeatCount="indefinite"/>\n'
            f'      </polygon>'
        )
    langs_block = "\n".join(lang_rows)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 268" width="100%" role="img" aria-label="Royal Ranking Ledger - GitHub Statistics">
  <defs>
    <linearGradient id="lgBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0B090C"/>
      <stop offset="52%" stop-color="#19121A"/>
      <stop offset="100%" stop-color="#0D0A0E"/>
    </linearGradient>
    <linearGradient id="lgGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#9A6E14"/>
      <stop offset="50%" stop-color="#FFF5C8">
        <animate attributeName="offset" values="0.12;0.88;0.12" dur="5.4s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="#9A6E14"/>
    </linearGradient>
    <linearGradient id="lgSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFF4C4" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFF4C4" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#FFF4C4" stop-opacity="0"/>
    </linearGradient>
    <pattern id="lgDots" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(-18)">
      <circle cx="3" cy="3" r="1.25" fill="#F2E8D5" opacity="0.12"/>
    </pattern>
    <clipPath id="lgClip"><polygon points="16,0 1000,0 984,268 0,268"/></clipPath>
  </defs>

  <g clip-path="url(#lgClip)">
    <rect width="1000" height="268" fill="url(#lgBg)"/>
    <polygon points="500,0 1000,0 1000,268 446,268" fill="url(#lgDots)"/>

    <!-- Center Diagonal Crimson/Gold Slash Divider -->
    <polygon points="496,0 512,0 462,268 446,268" fill="#C41E3A">
      <animate attributeName="opacity" values="0.72;1;0.72" dur="2.4s" repeatCount="indefinite"/>
    </polygon>
    <line x1="518" y1="0" x2="468" y2="268" stroke="#F2C14E" stroke-width="1.6" stroke-dasharray="14 8">
      <animate attributeName="stroke-dashoffset" from="0" to="44" dur="2.8s" repeatCount="indefinite"/>
    </line>
    <!-- Sweeping Foil Sheen -->
    <g transform="skewX(-24)">
      <rect x="-140" y="0" width="110" height="268" fill="url(#lgSheen)">
        <animate attributeName="x" values="-140;1180;-140" dur="6.8s" keyTimes="0;0.48;1" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Left Header Ribbon -->
    <polygon points="44,24 446,24 434,54 32,54" fill="#F2E8D5"/>
    <polygon points="44,24 60,24 48,54 32,54" fill="#C41E3A"/>
    <text x="242" y="44" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="13.5" font-weight="bold" letter-spacing="2.6" fill="#0D0A0E">
      ROYAL RANKING · {USERNAME.upper()}
    </text>

    <g transform="translate(46, 98)" font-family="'Segoe UI', sans-serif" font-size="16" font-weight="bold">
      <text x="0" y="0" fill="#DFCFAF">Public Chronicles</text>
      <text x="392" y="0" text-anchor="end" font-family="Consolas, monospace" font-size="20" fill="#F2C14E">{repos_count}</text>
      <line x1="0" y1="10" x2="392" y2="10" stroke="#F2C14E" stroke-width="0.7" opacity="0.28"/>

      <text x="0" y="38" fill="#DFCFAF">Total Stars Earned</text>
      <text x="392" y="38" text-anchor="end" font-family="Consolas, monospace" font-size="20" fill="#F2C14E">{stars_count}</text>
      <line x1="0" y1="48" x2="392" y2="48" stroke="#F2C14E" stroke-width="0.7" opacity="0.28"/>

      <text x="0" y="76" fill="#DFCFAF">Contributions (Year)</text>
      <text x="392" y="76" text-anchor="end" font-family="Consolas, monospace" font-size="20" fill="#2AA8A4">{contributions}</text>
      <line x1="0" y1="86" x2="392" y2="86" stroke="#2AA8A4" stroke-width="0.7" opacity="0.28"/>

      <text x="0" y="114" fill="#DFCFAF">Guild Allies (Followers)</text>
      <text x="392" y="114" text-anchor="end" font-family="Consolas, monospace" font-size="20" fill="#FF3B5C">{followers}</text>
    </g>

    <!-- Right Header Ribbon -->
    <polygon points="546,24 950,24 938,54 534,54" fill="#1D6F72"/>
    <text x="742" y="44" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="13.5" font-weight="bold" letter-spacing="2.6" fill="#FFF4C4">
      DOMINANT TONGUES
    </text>

    <g transform="translate(534, 86)" font-family="Consolas, monospace" font-size="14.5" font-weight="bold">
{langs_block}
    </g>

    <polygon points="22,6 992,6 978,262 8,262" fill="none" stroke="url(#lgGold)" stroke-width="1.8" opacity="0.58"/>
    <polygon points="22,6 992,6 978,262 8,262" fill="none" stroke="#FFF4C4" stroke-width="2.6" stroke-dasharray="140 2360">
      <animate attributeName="stroke-dashoffset" from="0" to="-2500" dur="4.6s" repeatCount="indefinite"/>
    </polygon>
  </g>
</svg>
"""


def render_streak_svg(contributions: int, current_streak: int, longest_streak: int) -> str:
    """Render images/streak.svg in Metaphor: ReFantazio Election Tally style."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 184" width="100%" role="img" aria-label="Royal Streak Chronicle">
  <defs>
    <linearGradient id="skBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0B090C"/>
      <stop offset="50%" stop-color="#1E1018"/>
      <stop offset="100%" stop-color="#0B090C"/>
    </linearGradient>
    <linearGradient id="skGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#9A6E14"/>
      <stop offset="50%" stop-color="#FFF5C8">
        <animate attributeName="offset" values="0.12;0.88;0.12" dur="5.2s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="#9A6E14"/>
    </linearGradient>
    <filter id="skGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.6" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="skClip"><polygon points="16,0 1000,0 984,184 0,184"/></clipPath>
  </defs>

  <g clip-path="url(#skClip)">
    <rect width="1000" height="184" fill="url(#skBg)"/>

    <!-- Slanted Column Dividers -->
    <polygon points="340,0 350,0 322,184 312,184" fill="#C41E3A" opacity="0.85"/>
    <polygon points="676,0 686,0 658,184 648,184" fill="#2AA8A4" opacity="0.85"/>

    <!-- Left Stat -->
    <text x="172" y="80" text-anchor="middle" font-family="Georgia, serif" font-size="46" font-weight="bold" fill="#F2C14E" filter="url(#skGlow)">{contributions}</text>
    <polygon points="56,98 288,98 280,124 48,124" fill="#F2E8D5"/>
    <text x="168" y="116" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="12" font-weight="bold" letter-spacing="2" fill="#0D0A0E">TOTAL CONTRIBUTIONS</text>
    <text x="168" y="148" text-anchor="middle" font-family="Consolas, monospace" font-size="12" fill="#DFCFAF">LAST 365 DAYS</text>

    <!-- Center Rotating Archetype Seal for Current Streak -->
    <g transform="translate(500, 72)">
      <circle r="38" fill="none" stroke="#F2C14E" stroke-width="1.6">
        <animate attributeName="r" values="38;64" dur="2.4s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.72;0" dur="2.4s" repeatCount="indefinite"/>
      </circle>
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="20s" repeatCount="indefinite"/>
        <circle r="48" fill="none" stroke="#F2C14E" stroke-width="1.8" stroke-dasharray="14 6"/>
      </g>
      <g>
        <animateTransform attributeName="transform" type="rotate" from="360" to="0" dur="14s" repeatCount="indefinite"/>
        <circle r="42" fill="none" stroke="#2AA8A4" stroke-width="1.2" stroke-dasharray="6 8"/>
      </g>
      <circle r="37" fill="#8B1228" stroke="#FFF4C4" stroke-width="2.2" filter="url(#skGlow)"/>
      <text x="0" y="11" text-anchor="middle" font-family="Georgia, serif" font-size="30" font-weight="bold" fill="#FFF4C4">{current_streak}</text>
    </g>
    <text x="500" y="140" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="13" font-weight="bold" letter-spacing="2.4" fill="#F2C14E">CURRENT STREAK</text>
    <text x="500" y="159" text-anchor="middle" font-family="Consolas, monospace" font-size="11.5" fill="#2AA8A4">DAYS UNBROKEN</text>

    <!-- Right Stat -->
    <text x="828" y="80" text-anchor="middle" font-family="Georgia, serif" font-size="46" font-weight="bold" fill="#2AA8A4" filter="url(#skGlow)">{longest_streak}</text>
    <polygon points="716,98 940,98 932,124 708,124" fill="#F2E8D5"/>
    <text x="824" y="116" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="12" font-weight="bold" letter-spacing="2" fill="#0D0A0E">LONGEST STREAK</text>
    <text x="824" y="148" text-anchor="middle" font-family="Consolas, monospace" font-size="12" fill="#DFCFAF">DAYS RECORD</text>

    <polygon points="22,6 992,6 978,178 8,178" fill="none" stroke="url(#skGold)" stroke-width="1.8" opacity="0.58"/>
    <polygon points="22,6 992,6 978,178 8,178" fill="none" stroke="#2AA8A4" stroke-width="2.6" stroke-dasharray="130 2200">
      <animate attributeName="stroke-dashoffset" from="0" to="2330" dur="4.2s" repeatCount="indefinite"/>
    </polygon>
  </g>
</svg>
"""


def render_heatmap_svg(weeks: list[dict], total_contributions: int) -> str:
    """Render images/heatmap.svg as Metaphor: ReFantazio Royal Deadline Calendar + Log-Scale Sprint Bars."""
    import calendar as pycal
    import math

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

    # --- LEFT PANEL: ROYAL DEADLINE CALENDAR GRID ---
    cal = pycal.Calendar(firstweekday=0)  # Monday first
    month_weeks = cal.monthdayscalendar(focus_year, focus_month)
    dow_labels = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]

    cal_x0 = 50
    cal_y0 = 104
    cell_w = 50
    cell_h = 34
    gap = 6

    dow_svg = []
    for c, label in enumerate(dow_labels):
        cx = cal_x0 + c * (cell_w + gap) + cell_w / 2
        fill = "#C41E3A" if c >= 5 else "#D4A024"
        dow_svg.append(
            f'      <text x="{cx:.1f}" y="{cal_y0 - 8}" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" font-weight="bold" letter-spacing="1.2" fill="{fill}">{label}</text>'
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
                fill, stroke, sw, num_col, cnt_col = "#8B1228", "#FFF4C4", "2.2", "#FFF4C4", "#F2C14E"
            elif cnt >= 20:
                fill, stroke, sw, num_col, cnt_col = "#4E1220", "#F2C14E", "1.6", "#FFF4C4", "#F2C14E"
            elif cnt >= 10:
                fill, stroke, sw, num_col, cnt_col = "#153D40", "#2AA8A4", "1.5", "#F2E8D5", "#7AF5F0"
            elif cnt > 0:
                fill, stroke, sw, num_col, cnt_col = "#241826", "#D4A024", "1.2", "#F2E8D5", "#F2C14E"
            else:
                fill, stroke, sw, num_col, cnt_col = "#130F16", "#2E2533", "0.9", "#6F6475", "#6F6475"

            pts_str = f"{x + 4},{y} {x + cell_w},{y} {x + cell_w - 4},{y + cell_h} {x},{y + cell_h}"
            pulse = ""
            if is_peak:
                pulse = (
                    f'\n        <animate attributeName="stroke-opacity" values="0.6;1;0.6" dur="1.4s" repeatCount="indefinite"/>'
                )
            extra = ""
            if is_peak:
                cx_p = x + cell_w / 2
                cy_p = y + cell_h / 2
                extra = (
                    f'\n      <circle cx="{cx_p:.1f}" cy="{cy_p:.1f}" r="18" fill="none" stroke="#F2C14E" stroke-width="1.6">'
                    f'<animate attributeName="r" values="14;32" dur="2s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="0.85;0" dur="2s" repeatCount="indefinite"/></circle>'
                )
            badge = (
                f'\n      <text x="{x + cell_w - 6:.1f}" y="{y + cell_h - 6:.1f}" text-anchor="end" font-family="Consolas, monospace" font-size="9.5" font-weight="bold" fill="{cnt_col}">{cnt}</text>'
                if cnt > 0
                else ""
            )
            day_cells.append(
                f'      <polygon points="{pts_str}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}">{pulse}</polygon>\n'
                f'      <text x="{x + 9:.1f}" y="{y + 13:.1f}" font-family="Georgia, serif" font-size="11" font-weight="bold" fill="{num_col}">{dnum:02d}</text>{badge}{extra}'
            )

    dow_block = "\n".join(dow_svg)
    cal_block = "\n".join(day_cells)

    # --- RIGHT PANEL: 12-MONTH LOG-SCALE SPRINT BARS ---
    bar_x0 = 492
    bar_bottom = 248
    bar_max_h = 112
    bar_w = 27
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
                bfill, bstroke, label_col = "url(#hmPeakBar)", "#FFF4C4", "#F2C14E"
            else:
                bfill, bstroke, label_col = "url(#hmActiveBar)", "#2AA8A4", "#7AF5F0"
            dur = 2.0 + (i % 4) * 0.35
            bars_svg.append(
                f'      <polygon points="{bx + 4},{by:.1f} {bx + bar_w + 4},{by:.1f} {bx + bar_w},{bar_bottom} {bx},{bar_bottom}" fill="{bfill}" stroke="{bstroke}" stroke-width="1.3">\n'
                f'        <animate attributeName="opacity" values="0.78;1;0.78" dur="{dur:.2f}s" repeatCount="indefinite"/>\n'
                f'      </polygon>\n'
                f'      <text x="{bx + bar_w / 2 + 4:.1f}" y="{by - 7:.1f}" text-anchor="middle" font-family="Consolas, monospace" font-size="11" font-weight="bold" fill="{label_col}">{val}</text>'
            )
            if i == peak_m_idx:
                bars_svg.append(
                    f'      <polygon points="{bx + bar_w / 2 + 4:.1f},{by - 32:.1f} {bx + bar_w / 2 + 10:.1f},{by - 22:.1f} {bx + bar_w / 2 + 4:.1f},{by - 25:.1f} {bx + bar_w / 2 - 2:.1f},{by - 22:.1f}" fill="#F2C14E" filter="url(#hmGlow)"/>'
                )
        else:
            # Subtle base notch for quiet months
            bars_svg.append(
                f'      <polygon points="{bx + 2},{bar_bottom - 5} {bx + bar_w + 2},{bar_bottom - 5} {bx + bar_w},{bar_bottom} {bx},{bar_bottom}" fill="#231B29" stroke="#3B2E42" stroke-width="0.7"/>'
            )
        bars_svg.append(
            f'      <text x="{bx + bar_w / 2:.1f}" y="{bar_bottom + 18}" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" font-weight="{"bold" if val > 0 else "normal"}" fill="{"#F2C14E" if i == peak_m_idx else ("#F2E8D5" if val > 0 else "#75687C")}">{m_lbl}</text>'
        )
    bars_block = "\n".join(bars_svg)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 356" width="100%" role="img" aria-label="Royal Deadline Calendar and 12-Month Log-Scale Momentum">
  <defs>
    <linearGradient id="hmBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#09070B"/>
      <stop offset="48%" stop-color="#1A101B"/>
      <stop offset="100%" stop-color="#0C171B"/>
    </linearGradient>
    <radialGradient id="hmPeakGlow" cx="26%" cy="54%" r="36%">
      <stop offset="0%" stop-color="#C41E3A" stop-opacity="0.34">
        <animate attributeName="stop-opacity" values="0.22;0.48;0.22" dur="3.4s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="#09070B" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="hmTealGlow" cx="80%" cy="48%" r="36%">
      <stop offset="0%" stop-color="#2AA8A4" stop-opacity="0.26">
        <animate attributeName="stop-opacity" values="0.14;0.34;0.14" dur="4s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="#09070B" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="hmGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#9A6E14"/>
      <stop offset="35%" stop-color="#FFF5C8">
        <animate attributeName="offset" values="0.08;0.92;0.08" dur="4.2s" repeatCount="indefinite"/>
      </stop>
      <stop offset="70%" stop-color="#2AA8A4"/>
      <stop offset="100%" stop-color="#9A6E14"/>
    </linearGradient>
    <linearGradient id="hmPeakBar" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FFF4C4"/>
      <stop offset="35%" stop-color="#F2C14E"/>
      <stop offset="100%" stop-color="#C41E3A"/>
    </linearGradient>
    <linearGradient id="hmActiveBar" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#7AF5F0"/>
      <stop offset="100%" stop-color="#1D6F72"/>
    </linearGradient>
    <linearGradient id="hmSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FFF4C4" stop-opacity="0"/>
      <stop offset="50%" stop-color="#FFF4C4" stop-opacity="0.2"/>
      <stop offset="100%" stop-color="#FFF4C4" stop-opacity="0"/>
    </linearGradient>
    <pattern id="hmDots" width="10" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate(-18)">
      <circle cx="3" cy="3" r="1.2" fill="#F2E8D5" opacity="0.12"/>
    </pattern>
    <filter id="hmGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.8" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="hmClip"><polygon points="16,0 1000,0 984,356 0,356"/></clipPath>
  </defs>

  <g clip-path="url(#hmClip)">
    <rect width="1000" height="356" fill="url(#hmBg)"/>
    <rect width="1000" height="356" fill="url(#hmPeakGlow)"/>
    <rect width="1000" height="356" fill="url(#hmTealGlow)"/>
    <rect width="1000" height="356" fill="url(#hmDots)"/>

    <!-- All-Out Attack Radial Burst Lines behind Calendar Peak -->
    <g transform="translate(230, 185)" stroke="#F2C14E" stroke-width="1" opacity="0.09">
      <line x1="-220" y1="0" x2="220" y2="0"/>
      <line x1="0" y1="-200" x2="0" y2="200"/>
      <line x1="-180" y1="-120" x2="180" y2="120"/>
      <line x1="-180" y1="120" x2="180" y2="-120"/>
    </g>

    <!-- Diagonal Crimson/Gold Slash Divider -->
    <polygon points="462,0 478,0 442,356 426,356" fill="#C41E3A">
      <animate attributeName="opacity" values="0.72;1;0.72" dur="2.2s" repeatCount="indefinite"/>
    </polygon>
    <line x1="484" y1="0" x2="448" y2="356" stroke="#F2C14E" stroke-width="1.6" stroke-dasharray="16 8">
      <animate attributeName="stroke-dashoffset" from="0" to="48" dur="2.4s" repeatCount="indefinite"/>
    </line>
    <circle r="4.5" fill="#FFF4C4" filter="url(#hmGlow)">
      <animateMotion path="M 484 0 L 448 356" dur="2.8s" repeatCount="indefinite"/>
    </circle>

    <!-- Floating Magla Diamond Shards -->
    <polygon points="0,-6 4,0 0,6 -4,0" fill="#F2C14E" opacity="0.75">
      <animateMotion path="M 120 340 L 160 20" dur="6.2s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;0.9;0" dur="6.2s" repeatCount="indefinite"/>
    </polygon>
    <polygon points="0,-7 4,0 0,7 -4,0" fill="#2AA8A4" opacity="0.8">
      <animateMotion path="M 880 340 L 820 18" dur="5.6s" begin="1.4s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0;1;0" dur="5.6s" begin="1.4s" repeatCount="indefinite"/>
    </polygon>

    <!-- Sweeping Sheen -->
    <g transform="skewX(-24)">
      <rect x="-180" y="0" width="120" height="356" fill="url(#hmSheen)">
        <animate attributeName="x" values="-180;1240;-180" dur="6.6s" keyTimes="0;0.48;1" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- LEFT HEADER: ROYAL DEADLINE CALENDAR -->
    <g transform="translate(46, 22)">
      <polygon points="8,0 282,0 274,30 0,30" fill="#F2E8D5" stroke="#09070B" stroke-width="1.8"/>
      <polygon points="8,0 22,0 14,30 0,30" fill="#C41E3A"/>
      <text x="148" y="20" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="12" font-weight="bold" letter-spacing="2.2" fill="#09070B">
        ROYAL CALENDAR · {focus_label}
      </text>
    </g>
    <text x="342" y="42" font-family="Consolas, monospace" font-size="10.5" font-weight="bold" fill="#2AA8A4">● PEAK MONTH</text>

    <!-- CALENDAR GRID -->
    <g>
{dow_block}
{cal_block}
    </g>

    <!-- RIGHT HEADER: 12-MONTH LOG-SCALE MOMENTUM -->
    <g transform="translate(498, 22)">
      <polygon points="8,0 328,0 320,30 0,30" fill="#C41E3A" stroke="#FFF4C4" stroke-width="1.4"/>
      <text x="164" y="20" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="12" font-weight="bold" letter-spacing="2.4" fill="#FFF4C4">
        12-MONTH MOMENTUM (LOG SCALE)
      </text>
    </g>
    <text x="842" y="42" font-family="Consolas, monospace" font-size="10" fill="#F2C14E">ACTIVE: {active_days}d</text>

    <!-- Baseline & Subtle Grid -->
    <line x1="484" y1="136" x2="962" y2="136" stroke="#F2C14E" stroke-width="0.6" stroke-dasharray="4 6" opacity="0.24"/>
    <line x1="484" y1="192" x2="962" y2="192" stroke="#2AA8A4" stroke-width="0.6" stroke-dasharray="4 6" opacity="0.24"/>
    <line x1="484" y1="{bar_bottom}" x2="962" y2="{bar_bottom}" stroke="#F2C14E" stroke-width="1.6"/>

    <!-- LOG-SCALE BARS -->
    <g>
{bars_block}
    </g>

    <!-- BOTTOM HUD SUMMARY STRIP WITH TARGET BRACKETS -->
    <g transform="translate(486, 286)">
      <polygon points="6,0 478,0 470,46 -2,46" fill="#130E16" stroke="#F2C14E" stroke-width="1.3"/>
      <!-- Corner HUD Brackets -->
      <polyline points="4,10 4,3 14,3" fill="none" stroke="#2AA8A4" stroke-width="1.6"/>
      <polyline points="462,43 470,43 470,34" fill="none" stroke="#C41E3A" stroke-width="1.6"/>
      <line x1="158" y1="8" x2="158" y2="38" stroke="#C41E3A" stroke-width="1.2"/>
      <line x1="316" y1="8" x2="316" y2="38" stroke="#2AA8A4" stroke-width="1.2"/>
      <text x="79" y="20" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" fill="#DFCFAF">TOTAL YEAR</text>
      <text x="79" y="37" text-anchor="middle" font-family="Georgia, serif" font-size="17" font-weight="bold" fill="#F2C14E">{total_contributions}</text>
      <text x="237" y="20" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" fill="#DFCFAF">PEAK MONTH</text>
      <text x="237" y="37" text-anchor="middle" font-family="Georgia, serif" font-size="16" font-weight="bold" fill="#FFF4C4">{peak_month_name} · {peak_month_val}</text>
      <text x="394" y="20" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" fill="#DFCFAF">BEST DAY</text>
      <text x="394" y="37" text-anchor="middle" font-family="Georgia, serif" font-size="15.5" font-weight="bold" fill="#FF3B5C">{peak_day_count} ({peak_day_date[5:]})</text>
    </g>

    <!-- Laser Border Tracer Chasing Perimeter -->
    <polygon points="22,6 992,6 978,350 8,350" fill="none" stroke="url(#hmGold)" stroke-width="1.6" opacity="0.55"/>
    <polygon points="22,6 992,6 978,350 8,350" fill="none" stroke="#FFF4C4" stroke-width="2.6" stroke-dasharray="140 2480">
      <animate attributeName="stroke-dashoffset" from="0" to="-2620" dur="5.2s" repeatCount="indefinite"/>
    </polygon>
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
