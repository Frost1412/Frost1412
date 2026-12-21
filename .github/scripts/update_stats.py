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
    bar_colors = ["#CE392F", "#216770", "#B45B4D", "#101D2A"]
    lang_rows = []
    for idx, (lang, pct) in enumerate(top_langs[:4]):
        y_text = 14 + idx * 38
        y_bar = 22 + idx * 38
        width = max(18, int(392 * (pct / 100.0)))
        color = bar_colors[idx % len(bar_colors)]
        safe_lang = lang.replace("&", "&amp;")
        lang_rows.append(
            f'      <text x="0" y="{y_text}" fill="#101D2A">{safe_lang}</text>\n'
            f'      <text x="392" y="{y_text}" text-anchor="end" fill="#8C191D">{pct:.1f}%</text>\n'
            f'      <polygon points="4,{y_bar} 396,{y_bar} 390,{y_bar + 12} -2,{y_bar + 12}" fill="#DCCBA8" stroke="#101D2A" stroke-width="0.9"/>\n'
            f'      <polygon class="language-bar" points="4,{y_bar} {4 + width},{y_bar} {width - 2},{y_bar + 12} -2,{y_bar + 12}" fill="{color}">\n'
            f'      </polygon>\n'
            f'      <path class="language-current" d="M3 {y_bar + 6}H{width + 1}" pathLength="100" stroke="#fff1d2" stroke-width="3" opacity=".72" style="animation-delay: {-idx * .55:.2f}s"/>'
        )
    langs_block = "\n".join(lang_rows)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 280" width="100%" role="img" aria-label="Royal Election Ranking Manifesto">
  <style>
    @media (prefers-reduced-motion: no-preference) {{
      .language-bar {{ transform-box: fill-box; transform-origin: left center; animation: bar-fill 1.25s cubic-bezier(.16,.72,.24,1) 240ms both; }}
      @keyframes bar-fill {{ from {{ transform: scaleX(.04); }} to {{ transform: scaleX(1); }} }}
      .ledger-mark {{ animation: ledger-glow 4.2s ease-in-out infinite; }}
      @keyframes ledger-glow {{ 0%,100% {{ opacity: .23; }} 50% {{ opacity: .78; }} }}
      .ledger-selector {{ animation: ledger-select 4.8s cubic-bezier(.33,.04,.22,1) .8s infinite; }}
      .ledger-compass {{ animation: ledger-turn 5.2s linear infinite; }}
      .language-current {{ stroke-dasharray: 24 110; animation: language-current 2.8s linear infinite; }}
      .ledger-intro {{ animation: ledger-intro .8s ease-out both; }}
      @keyframes ledger-intro {{ from {{ opacity: .2; transform: translateX(-22px); }} to {{ opacity: 1; transform: none; }} }}
      @keyframes ledger-select {{
        0%,8%,100% {{ transform: translateY(0); }}
        27%,34% {{ transform: translateY(42px); }}
        49%,56% {{ transform: translateY(84px); }}
        71%,78% {{ transform: translateY(126px); }}
      }}
      @keyframes ledger-turn {{ to {{ transform: rotate(360deg); }} }}
      @keyframes language-current {{ to {{ stroke-dashoffset: -134; }} }}
      .ledger-ink {{ animation: ledger-ink 2.8s ease-in-out infinite alternate; }}
      @keyframes ledger-ink {{ from {{ transform: translate(-100px, 42px); opacity: .44; }} to {{ transform: translate(95px, -38px); opacity: .83; }} }}
    }}
  </style>
  <defs>
    <linearGradient id="lgInk" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#162636"/><stop offset="100%" stop-color="#0B1722"/>
    </linearGradient>
    <linearGradient id="lgParch" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F8EDD8"/><stop offset="100%" stop-color="#E5D3B7"/>
    </linearGradient>
    <linearGradient id="lgGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#216770"/><stop offset="50%" stop-color="#FBEDD4"/><stop offset="100%" stop-color="#216770"/>
    </linearGradient>
    <pattern id="lgCross" width="9" height="9" patternUnits="userSpaceOnUse">
      <path d="M 0 9 L 9 0" stroke="#101D2A" stroke-width="0.6" opacity="0.11"/>
    </pattern>
    <clipPath id="lgInkClip"><path d="M0 0H502L468 280H0Z"/></clipPath>
    <clipPath id="lgClip"><polygon points="14,0 1000,0 986,280 0,280"/></clipPath>
  </defs>

  <g clip-path="url(#lgClip)">
    <!-- Split Ink Left × Sunlit Parchment Right -->
    <rect width="1000" height="280" fill="url(#lgInk)"/>
    <polygon points="502,0 1000,0 1000,280 468,280" fill="url(#lgParch)"/>
    <polygon points="502,0 1000,0 1000,280 468,280" fill="url(#lgCross)"/>
    <g clip-path="url(#lgInkClip)">
      <path class="ledger-ink" d="M-104 203L468 39L441 54L465 49L421 78L-106 234ZM-92 255L474 96L446 112L490 104L428 132L-92 278Z" fill="#225361" opacity=".66"/>
    </g>
    <!-- Torn Carmine Seam -->
    <polygon points="498,0 516,0 500,66 510,140 486,214 494,280 474,280 466,214 490,140 480,66" fill="#CE392F"/>
    <path class="ledger-mark" d="M504 0L494 49M487 235L480 279" stroke="#fbe8ca" stroke-width="2" opacity=".45"/>

    <!-- LEFT: ROYAL ELECTION RANKING -->
    <g transform="translate(36, 22)">
      <polygon points="8,0 412,0 400,34 -4,34" fill="#CE392F"/>
      <text x="204" y="22.5" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="13.5" font-weight="bold" letter-spacing="2.8" fill="#FBEDD4">
        ELECTION RANKING · {USERNAME.upper()}
      </text>
    </g>
    <!-- Giant Rank #1 Badge -->
    <g transform="translate(420, 88)">
      <circle class="ledger-compass" r="30" fill="none" stroke="#86d0cb" stroke-width="1.8" stroke-dasharray="14 5 2 11"/>
      <circle r="24" fill="#86D0CB" stroke="#101D2A" stroke-width="2"/>
      <text x="0" y="6" text-anchor="middle" font-family="Georgia, serif" font-size="14" font-weight="bold" fill="#101D2A">✦</text>
    </g>

    <g class="ledger-selector">
      <path d="M37 77H403L395 108H32Z" fill="#326970" opacity=".53"/>
      <path d="M37 77L32 108" stroke="#77d9d3" stroke-width="4"/>
      <path d="M394 77H403L395 108H387Z" fill="#ef6150" opacity=".8"/>
    </g>
    <g class="ledger-intro">
    <g transform="translate(44, 102)" font-family="'Segoe UI', sans-serif" font-size="16" font-weight="bold">
      <text x="0" y="0" fill="#EFE4CA">Public repositories</text>
      <text x="342" y="0" text-anchor="end" font-family="Georgia, serif" font-size="22" fill="#86D0CB">{repos_count}</text>
      <line x1="0" y1="12" x2="342" y2="12" stroke="#86D0CB" stroke-width="0.8" opacity="0.35"/>

      <text x="0" y="42" fill="#EFE4CA">Repository stars</text>
      <text x="342" y="42" text-anchor="end" font-family="Georgia, serif" font-size="22" fill="#86D0CB">{stars_count}</text>
      <line x1="0" y1="54" x2="342" y2="54" stroke="#86D0CB" stroke-width="0.8" opacity="0.35"/>

      <text x="0" y="84" fill="#EFE4CA">Contributions (year)</text>
      <text x="342" y="84" text-anchor="end" font-family="Georgia, serif" font-size="22" fill="#FF6D5A">{contributions}</text>
      <line x1="0" y1="96" x2="342" y2="96" stroke="#CE392F" stroke-width="0.8" opacity="0.45"/>

      <text x="0" y="126" fill="#EFE4CA">Followers</text>
      <text x="342" y="126" text-anchor="end" font-family="Georgia, serif" font-size="22" fill="#8ED8D6">{followers}</text>
    </g>

    </g>

    <!-- RIGHT: DOMINANT TONGUES (BRUSH STROKES ON PARCHMENT) -->
    <g transform="translate(544, 22)">
      <polygon points="8,0 402,0 390,34 -4,34" fill="#101D2A"/>
      <polygon points="8,0 24,0 12,34 -4,34" fill="#216770"/>
      <text x="200" y="22.5" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="13.5" font-weight="bold" letter-spacing="2.8" fill="#FBEDD4">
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
    """Render the contribution streak and campaign date."""
    now = datetime.now(timezone.utc)
    month_abbr = now.strftime("%b").upper()
    day_num = now.strftime("%d")
    dow_abbr = now.strftime("%a").upper()

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 260" role="img" aria-label="Contribution streak, campaign date and contribution totals">
  <style>
    @media (prefers-reduced-motion: no-preference) {{
      .campaign-red {{ animation: unfurl 860ms cubic-bezier(.15,.83,.2,1) both; }}
      .date-card {{ animation: enter-left 750ms cubic-bezier(.15,.83,.2,1) 100ms both; }}
      .score {{ animation: enter-score 920ms cubic-bezier(.12,.8,.2,1) 220ms both; }}
      .campaign-ring {{ transform-origin: 474px 130px; animation: turn 6s linear infinite; }}
      .campaign-ring-inner {{ transform-origin: 474px 130px; animation: turn 4.5s linear infinite reverse; }}
      .ink-bands {{ animation: drift 3.2s ease-in-out infinite alternate; }}
      .campaign-glint {{ animation: glint 3s linear infinite; }}
      .pips path {{ animation: signal 2.4s ease-in-out infinite; }}
      .pips path:nth-child(2) {{ animation-delay: .2s; }}
      .pips path:nth-child(3) {{ animation-delay: .4s; }}
      .pips path:nth-child(4) {{ animation-delay: .6s; }}
      @keyframes unfurl {{ from {{ transform: translateX(-235px); opacity: .25; }} to {{ transform: none; opacity: 1; }} }}
      @keyframes enter-left {{ from {{ transform: translateX(-36px); opacity: 0; }} to {{ transform: none; opacity: 1; }} }}
      @keyframes enter-score {{ from {{ transform: translateY(28px); opacity: .1; }} to {{ transform: none; opacity: 1; }} }}
      @keyframes turn {{ to {{ transform: rotate(360deg); }} }}
      @keyframes drift {{ from {{ transform: translate(-29px, 11px); opacity: .47; }} to {{ transform: translate(26px, -10px); opacity: .85; }} }}
      @keyframes glint {{ from {{ transform: translateX(-360px); }} to {{ transform: translateX(420px); }} }}
      @keyframes signal {{ 0%,35%,100% {{ opacity: .45; transform: none; }} 16% {{ opacity: 1; transform: translateY(-4px); }} }}
    }}
  </style>
  <defs>
    <clipPath id="campaign-plate"><path d="M17 0H1000L986 233L958 260H0Z"/></clipPath>
    <clipPath id="campaign-red"><path d="M322 0H690L621 260H253Z"/></clipPath>
    <linearGradient id="campaign-ink" x2="1" y2="1"><stop stop-color="#1b3746"/><stop offset="1" stop-color="#0b1621"/></linearGradient>
    <linearGradient id="campaign-light">
      <stop stop-color="#ffd9ad" stop-opacity="0"/>
      <stop offset=".48" stop-color="#ffd9ad" stop-opacity=".48"/>
      <stop offset="1" stop-color="#ffd9ad" stop-opacity="0"/>
    </linearGradient>
    <pattern id="campaign-hatch" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(33)">
      <path d="M0 0V9M5 5V9" stroke="#f8e6ca" stroke-width="1" opacity=".22"/>
    </pattern>
  </defs>
  <g clip-path="url(#campaign-plate)">
    <rect width="1000" height="260" fill="url(#campaign-ink)"/>
    <path d="M705 0H1000V260H631Z" fill="#121f2b"/>
    <path class="ink-bands" d="M0 47L311 12L267 26L0 71ZM0 219L293 194L182 218L0 240ZM647 199L1000 153V175L740 208L682 221Z" fill="#2c7880"/>
    <path d="M672 6L748 0L697 110L671 97ZM650 160L686 157L643 260H600Z" fill="url(#campaign-hatch)"/>
    <g class="campaign-red">
      <path d="M322 0H690L621 260H253Z" fill="#a12b30"/>
      <path d="M322 0H690L621 260H253Z" fill="url(#campaign-hatch)"/>
      <path d="M325 0H355L296 260H252L276 193L268 204ZM664 0H695L625 260H602L617 196L610 205Z" fill="#ed5444"/>
      <path d="M329 0L264 260M690 0L618 260" stroke="#ff9a76" stroke-width="3"/>
      <g clip-path="url(#campaign-red)">
        <path class="campaign-glint" d="M396 0H532L448 260H309Z" fill="url(#campaign-light)" opacity=".8"/>
      </g>
    </g>
    <g class="date-card">
      <g transform="translate(43 37) rotate(-5 108 86)">
        <path d="M0 9H223L216 182H-7Z" fill="#ec5a49"/>
        <path d="M0 0H219L208 174H-8Z" fill="#f3e7d0"/>
        <path d="M0 0H219L216 42H-2Z" fill="#152735"/>
        <path d="M0 0H219L208 174H-8Z" fill="url(#campaign-hatch)"/>
        <text x="105" y="27" text-anchor="middle" fill="#a9e3df" font-family="Consolas, monospace" font-size="17" font-weight="bold" letter-spacing="2">{month_abbr} / {dow_abbr}</text>
        <text x="103" y="117" text-anchor="middle" fill="#12212e" font-family="Georgia, serif" font-style="italic" font-size="86" font-weight="bold">{day_num}</text>
        <path d="M13 131H196L192 156H11Z" fill="#a12b30"/>
        <text x="103" y="149" text-anchor="middle" fill="#fff1d2" font-family="'Segoe UI', sans-serif" font-size="13" font-weight="bold" letter-spacing="2">CAMPAIGN DATE</text>
      </g>
    </g>
    <circle class="campaign-ring" cx="474" cy="130" r="103" fill="none" stroke="#ffd9ad" stroke-width="3" stroke-dasharray="53 15 7 28 12 28" opacity=".88"/>
    <circle class="campaign-ring-inner" cx="474" cy="130" r="84" fill="none" stroke="#fff1d2" stroke-width="1.7" stroke-dasharray="20 84 2 18" opacity=".72"/>
    <g class="score" text-anchor="middle" fill="#fff1d2">
      <text x="474" y="62" font-family="Consolas, monospace" font-size="19" font-weight="bold" letter-spacing="2">CURRENT STREAK</text>
      <text x="472" y="165" font-family="Georgia, serif" font-size="112" font-style="italic" font-weight="bold">{current_streak}</text>
      <text x="474" y="190" font-family="Consolas, monospace" font-size="17" font-weight="bold" letter-spacing="3">DAYS</text>
    </g>
    <g class="pips" fill="#ffe1ae">
      <path d="M442 212l6-6 6 6-6 6Z"/><path d="M460 212l6-6 6 6-6 6Z"/>
      <path d="M478 212l6-6 6 6-6 6Z"/><path d="M496 212l6-6 6 6-6 6Z"/>
    </g>
    <g font-family="Consolas, monospace" font-weight="bold">
      <path d="M719 44L946 39L938 49L714 54ZM693 145L950 139L940 149L690 155Z" fill="#397f84"/>
      <text x="730" y="74" font-size="17" fill="#a9e3df" letter-spacing="1">LONGEST STREAK</text>
      <text x="728" y="118" font-size="46" font-family="Georgia, serif" fill="#fff1d2" font-style="italic">{longest_streak}</text>
      <text x="901" y="116" font-size="17" fill="#a9e3df">DAYS</text>
      <text x="703" y="176" font-size="17" fill="#a9e3df" letter-spacing="1">CONTRIBUTIONS</text>
      <text x="700" y="223" font-size="46" font-family="Georgia, serif" fill="#fff1d2" font-style="italic">{contributions}</text>
      <text x="703" y="243" font-size="13" fill="#a9e3df" letter-spacing="1">LAST 365 DAYS</text>
    </g>
    <path d="M22 6H992L977 229L953 254H9Z" fill="none" stroke="#77b6b9" stroke-width="2" opacity=".73"/>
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
        fill = "#CE392F" if c >= 5 else "#216770"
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
                fill, stroke, sw, num_col, cnt_col = "#CE392F", "#101D2A", "2.4", "#FBEDD4", "#FBEDD4"
            elif cnt >= 20:
                fill, stroke, sw, num_col, cnt_col = "#101D2A", "#CE392F", "1.8", "#EFE4CA", "#86D0CB"
            elif cnt >= 10:
                fill, stroke, sw, num_col, cnt_col = "#216770", "#101D2A", "1.6", "#FBEDD4", "#FBEDD4"
            elif cnt > 0:
                fill, stroke, sw, num_col, cnt_col = "#86D0CB", "#101D2A", "1.4", "#101D2A", "#8C191D"
            else:
                fill, stroke, sw, num_col, cnt_col = "#EAE0C8", "#C8B898", "0.9", "#786A56", "#786A56"

            pts_str = f"{x + 3},{y} {x + cell_w},{y} {x + cell_w - 3},{y + cell_h} {x},{y + cell_h}"
            extra = ""
            if is_peak:
                cx_p = x + cell_w / 2
                cy_p = y + cell_h / 2
                extra = (
                    f'\n      <circle class="peak-outline" cx="{cx_p:.1f}" cy="{cy_p:.1f}" r="15" fill="none" stroke="#FBEDD4" stroke-width="1.8">'
                    f''
                    f'</circle>'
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
                bfill, bstroke, label_col = "url(#hmPeakBar)", "#FBEDD4", "#86D0CB"
            else:
                bfill, bstroke, label_col = "url(#hmCobaltBar)", "#8ED8D6", "#8ED8D6"
            bars_svg.append(
                f'      <polygon points="{bx + 3},{by:.1f} {bx + bar_w + 3},{by:.1f} {bx + bar_w},{bar_bottom} {bx},{bar_bottom}" fill="{bfill}" stroke="{bstroke}" stroke-width="1.3"/>\n'
                f'      <path class="month-current" d="M{bx + 10} {bar_bottom - 3}V{by + 3:.1f}" pathLength="100" stroke="#FBEDD4" stroke-width="3" opacity=".85" style="animation-delay: {-i * .27:.2f}s"/>\n'
                f'      <text x="{bx + bar_w / 2 + 3:.1f}" y="{by - 7:.1f}" text-anchor="middle" font-family="Consolas, monospace" font-size="11" font-weight="bold" fill="{label_col}">{val}</text>'
            )
            if i == peak_m_idx:
                bars_svg.append(
                    f'      <polygon class="peak-pointer" points="{bx + bar_w / 2 + 3:.1f},{by - 32:.1f} {bx + bar_w / 2 + 10:.1f},{by - 22:.1f} {bx + bar_w / 2 + 3:.1f},{by - 25:.1f} {bx + bar_w / 2 - 4:.1f},{by - 22:.1f}" fill="#86D0CB"/>'
                )
        else:
            bars_svg.append(
                f'      <polygon points="{bx + 2},{bar_bottom - 5} {bx + bar_w + 2},{bar_bottom - 5} {bx + bar_w},{bar_bottom} {bx},{bar_bottom}" fill="#213645" stroke="#374E60" stroke-width="0.7"/>'
            )
        bars_svg.append(
            f'      <text x="{bx + bar_w / 2:.1f}" y="{bar_bottom + 18}" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" font-weight="{"bold" if val > 0 else "normal"}" fill="{"#86D0CB" if i == peak_m_idx else ("#EFE4CA" if val > 0 else "#7B6E68")}">{m_lbl}</text>'
        )
    bars_block = "\n".join(bars_svg)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 362" width="100%" role="img" aria-label="Royal Deadline Calendar and 12-Month Log-Scale Campaign">
  <style>
    @media (prefers-reduced-motion: no-preference) {{
      .monthly-bars polygon {{ transform-box: fill-box; transform-origin: center bottom; animation: activity-rise 1.45s cubic-bezier(.12,.75,.26,1) 280ms both; }}
      .monthly-bars polygon:nth-child(3n + 2) {{ animation-delay: 390ms; }}
      .monthly-bars polygon:nth-child(3n) {{ animation-delay: 490ms; }}
      @keyframes activity-rise {{ from {{ transform: scaleY(.07); }} to {{ transform: scaleY(1); }} }}
      .calendar-mark {{ animation: calendar-glow 4.2s ease-in-out infinite; }}
      @keyframes calendar-glow {{ 0%,100% {{ opacity: .23; }} 50% {{ opacity: .78; }} }}
      .calendar-sweep {{ animation: tile-sweep 2.55s linear infinite; }}
      .peak-outline {{ stroke-dasharray: 15 7; animation: peak-outline 2s linear infinite; }}
      .month-current {{ stroke-dasharray: 30 100; animation: month-current 2.65s linear infinite; }}
      .momentum-trace {{ stroke-dasharray: 51 480; animation: chart-trace 3s linear infinite; }}
      .peak-pointer {{ animation: peak-pointer 1.65s ease-in-out infinite; }}
      @keyframes tile-sweep {{ from {{ transform: translateX(-95px); }} to {{ transform: translateX(435px); }} }}
      @keyframes peak-outline {{ to {{ stroke-dashoffset: -44; }} }}
      @keyframes month-current {{ to {{ stroke-dashoffset: -130; }} }}
      @keyframes chart-trace {{ to {{ stroke-dashoffset: -531; }} }}
      @keyframes peak-pointer {{ 0%,100% {{ transform: none; }} 50% {{ transform: translateY(-5px); }} }}
      .momentum-ink {{ animation: momentum-ink 3.4s ease-in-out infinite alternate; }}
      .momentum-glint {{ animation: momentum-glint 3s linear infinite; }}
      @keyframes momentum-ink {{ from {{ transform: translate(-65px, 32px); opacity: .42; }} to {{ transform: translate(85px, -28px); opacity: .85; }} }}
      @keyframes momentum-glint {{ from {{ transform: translateX(-206px); }} to {{ transform: translateX(405px); }} }}
    }}
  </style>
  <defs>
    <linearGradient id="hmParch" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F8EDD8"/><stop offset="100%" stop-color="#E5D3B7"/>
    </linearGradient>
    <linearGradient id="hmInk" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#162636"/><stop offset="100%" stop-color="#0B1722"/>
    </linearGradient>
    <linearGradient id="hmGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#216770"/><stop offset="50%" stop-color="#FBEDD4"/><stop offset="100%" stop-color="#216770"/>
    </linearGradient>
    <linearGradient id="hmPeakBar" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#FBEDD4"/><stop offset="38%" stop-color="#86D0CB"/><stop offset="100%" stop-color="#CE392F"/>
    </linearGradient>
    <linearGradient id="hmCobaltBar" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#8ED8D6"/><stop offset="100%" stop-color="#216770"/>
    </linearGradient>
    <pattern id="hmCross" width="9" height="9" patternUnits="userSpaceOnUse">
      <path d="M 0 9 L 9 0" stroke="#101D2A" stroke-width="0.6" opacity="0.11"/>
    </pattern>
    <clipPath id="hmTileClip"><rect x="46" y="104" width="388" height="240"/></clipPath>
    <linearGradient id="hmSweep">
      <stop stop-color="#219a9c" stop-opacity="0"/>
      <stop offset=".45" stop-color="#68d9cf" stop-opacity=".33"/>
      <stop offset=".54" stop-color="#f8efdc" stop-opacity=".58"/>
      <stop offset="1" stop-color="#f8efdc" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="hmChartClip"><path d="M492 68H979V246H468Z"/></clipPath>
    <linearGradient id="hmChartGlow">
      <stop stop-color="#6bdacd" stop-opacity="0"/>
      <stop offset=".45" stop-color="#6bdacd" stop-opacity=".38"/>
      <stop offset=".7" stop-color="#cee8da" stop-opacity=".2"/>
      <stop offset="1" stop-color="#6bdacd" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="hmClip"><polygon points="14,0 1000,0 986,362 0,362"/></clipPath>
  </defs>

  <g clip-path="url(#hmClip)">
    <!-- Split Sunlit Parchment Calendar × Dark Woodcut Ink Log-Scale Bars -->
    <rect width="1000" height="362" fill="url(#hmInk)"/>
    <polygon points="0,0 472,0 456,64 468,136 446,208 460,282 436,362 0,362" fill="url(#hmParch)"/>
    <polygon points="0,0 472,0 456,64 468,136 446,208 460,282 436,362 0,362" fill="url(#hmCross)"/>

    <!-- Torn Carmine Paper Seam -->
    <polygon points="468,0 486,0 470,64 482,136 460,208 474,282 450,362 432,362 456,282 442,208 464,136 452,64" fill="#CE392F"/>
    <polyline points="490,0 474,64 486,136 464,208 478,282 454,362" fill="none" stroke="#86D0CB" stroke-width="2.4"/>

    <!-- LEFT HEADER -->
    <g transform="translate(42, 22)">
      <polygon points="8,0 282,0 274,30 0,30" fill="#101D2A"/>
      <polygon points="8,0 22,0 14,30 0,30" fill="#CE392F"/>
      <text x="148" y="20" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="12" font-weight="bold" letter-spacing="2.2" fill="#FBEDD4">
        ROYAL CALENDAR · {focus_label}
      </text>
    </g>
    <text x="340" y="42" font-family="Consolas, monospace" font-size="10.5" font-weight="bold" fill="#CE392F">● PEAK</text>

    <!-- CALENDAR GRID -->
    <g>
{dow_block}
{cal_block}
    </g>

    <g clip-path="url(#hmTileClip)">
      <path class="calendar-sweep" d="M37 99H113L45 344H-31Z" fill="url(#hmSweep)" opacity=".8"/>
    </g>

    <g clip-path="url(#hmChartClip)">
      <path class="momentum-ink" d="M455 224L993 91L969 108L995 104L927 137L435 253ZM465 265L990 143L975 157L1004 155L960 177L464 289Z" fill="#255d68" opacity=".68"/>
      <path class="momentum-glint" d="M621 68H707L652 246H566Z" fill="url(#hmChartGlow)" opacity=".8"/>
    </g>

    <!-- RIGHT HEADER -->
    <g transform="translate(500, 22)">
      <polygon points="8,0 328,0 320,30 0,30" fill="#CE392F" stroke="#86D0CB" stroke-width="1.2"/>
      <text x="164" y="20" text-anchor="middle" font-family="'Segoe UI', Impact, sans-serif" font-size="12" font-weight="bold" letter-spacing="2.4" fill="#FBEDD4">
        12-MONTH MOMENTUM (LOG SCALE)
      </text>
    </g>
    <text x="844" y="42" font-family="Consolas, monospace" font-size="10" fill="#86D0CB">ACTIVE: {active_days}d</text>

    <line x1="490" y1="136" x2="964" y2="136" stroke="#86D0CB" stroke-width="0.6" stroke-dasharray="4 6" opacity="0.28"/>
    <line x1="490" y1="192" x2="964" y2="192" stroke="#7FCBD1" stroke-width="0.6" stroke-dasharray="4 6" opacity="0.28"/>
    <line x1="490" y1="{bar_bottom}" x2="964" y2="{bar_bottom}" stroke="#86D0CB" stroke-width="1.8"/>

    <path class="calendar-mark" d="M494 136H963M494 192H963" fill="none" stroke="#8ed8d6" stroke-width="1" stroke-dasharray="10 9" opacity=".26"/>
    <path class="momentum-trace" d="M490 248H968" fill="none" stroke="#f6ca92" stroke-width="3" opacity=".88"/>
    <!-- LOG-SCALE BARS -->
    <g class="monthly-bars">
{bars_block}
    </g>

    <!-- BOTTOM SUMMARY PLAQUE -->
    <g transform="translate(490, 290)">
      <polygon points="6,0 478,0 470,48 -2,48" fill="#EFE4CA" stroke="#101D2A" stroke-width="2"/>
      <line x1="158" y1="8" x2="158" y2="40" stroke="#CE392F" stroke-width="1.4"/>
      <line x1="316" y1="8" x2="316" y2="40" stroke="#216770" stroke-width="1.4"/>
      <text x="79" y="20" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" font-weight="bold" fill="#216770">TOTAL YEAR</text>
      <text x="79" y="39" text-anchor="middle" font-family="Georgia, serif" font-size="17.5" font-weight="bold" fill="#101D2A">{total_contributions}</text>
      <text x="237" y="20" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" font-weight="bold" fill="#8C191D">PEAK MONTH</text>
      <text x="237" y="39" text-anchor="middle" font-family="Georgia, serif" font-size="16" font-weight="bold" fill="#8C191D">{peak_month_name} · {peak_month_val}</text>
      <text x="394" y="20" text-anchor="middle" font-family="Consolas, monospace" font-size="9.5" font-weight="bold" fill="#216770">BEST DAY</text>
      <text x="394" y="39" text-anchor="middle" font-family="Georgia, serif" font-size="16" font-weight="bold" fill="#101D2A">{peak_day_count} ({peak_day_date[5:]})</text>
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
