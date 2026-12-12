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
    """Render images/stats.svg with animated 1000px Renaissance Obsidian-Gold styling."""
    bar_colors = ["#f5d061", "#dc2626", "#b8860b", "#991b1b"]
    lang_rows = []
    for idx, (lang, pct) in enumerate(top_langs[:4]):
        y_text = 12 + idx * 35
        y_bar = 20 + idx * 35
        width = max(14, int(414 * (pct / 100.0)))
        dur = 1.4 + idx * 0.2
        color = bar_colors[idx % len(bar_colors)]
        safe_lang = lang.replace("&", "&amp;")
        lang_rows.append(
            f'      <text x="0" y="{y_text}" fill="#f4ecd8">{safe_lang}</text>\n'
            f'      <text x="414" y="{y_text}" text-anchor="end" fill="#f5d061">{pct:.1f}%</text>\n'
            f'      <rect x="0" y="{y_bar}" width="414" height="9" rx="4.5" fill="#1e1416"/>\n'
            f'      <rect x="0" y="{y_bar}" width="{width}" height="9" rx="4.5" fill="{color}">\n'
            f'        <animate attributeName="width" from="0" to="{width}" dur="{dur:.1f}s" fill="freeze"/>\n'
            f'      </rect>'
        )
    langs_block = "\n".join(lang_rows)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 268" width="100%" role="img" aria-label="Royal Ledger - GitHub Statistics">
  <defs>
    <linearGradient id="ledgerBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#070507"/>
      <stop offset="50%" stop-color="#180a10"/>
      <stop offset="100%" stop-color="#070507"/>
    </linearGradient>
    <linearGradient id="ledgerGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8b6516"/>
      <stop offset="40%" stop-color="#fff8d6">
        <animate attributeName="offset" values="0.12;0.88;0.12" dur="5.8s" repeatCount="indefinite"/>
      </stop>
      <stop offset="72%" stop-color="#d4af37"/>
      <stop offset="100%" stop-color="#7c5611"/>
    </linearGradient>
    <linearGradient id="ledgerSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f5d061" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fff6c7" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#f5d061" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="ledgerClip"><rect width="1000" height="268" rx="14"/></clipPath>
  </defs>

  <g clip-path="url(#ledgerClip)">
    <rect width="1000" height="268" fill="url(#ledgerBg)"/>
    <g transform="skewX(-24)">
      <rect x="-220" y="-10" width="150" height="290" fill="url(#ledgerSheen)">
        <animate attributeName="x" values="-220;1280;-220" dur="10.5s" keyTimes="0;0.58;1" repeatCount="indefinite"/>
      </rect>
    </g>

    <rect x="10" y="10" width="980" height="248" rx="10" fill="none" stroke="url(#ledgerGold)" stroke-width="2.2"/>
    <rect x="18" y="18" width="964" height="232" rx="7" fill="none" stroke="#881337" stroke-width="1.2"/>
    <g stroke="#f5d061" stroke-width="2" fill="none">
      <path d="M 18 48 L 18 18 L 48 18"/><circle cx="25" cy="25" r="2.4" fill="#f5d061"/>
      <path d="M 952 18 L 982 18 L 982 48"/><circle cx="975" cy="25" r="2.4" fill="#f5d061"/>
      <path d="M 18 220 L 18 250 L 48 250"/><circle cx="25" cy="243" r="2.4" fill="#f5d061"/>
      <path d="M 952 250 L 982 250 L 982 220"/><circle cx="975" cy="243" r="2.4" fill="#f5d061"/>
    </g>

    <text x="48" y="54" font-family="Georgia, serif" font-size="16" font-weight="bold" letter-spacing="3" fill="#f5d061">
      ROYAL LEDGER · {USERNAME.upper()}
    </text>
    <line x1="48" y1="68" x2="462" y2="68" stroke="url(#ledgerGold)" stroke-width="1"/>

    <g transform="translate(48, 102)" font-family="Georgia, serif" font-size="17.5">
      <text x="0" y="0" fill="#d8c398">Public Chronicles</text>
      <text x="414" y="0" text-anchor="end" font-family="Consolas, monospace" font-size="19" font-weight="bold" fill="#f5d061">{repos_count}</text>

      <text x="0" y="36" fill="#d8c398">Total Stars Earned</text>
      <text x="414" y="36" text-anchor="end" font-family="Consolas, monospace" font-size="19" font-weight="bold" fill="#f5d061">{stars_count}</text>

      <text x="0" y="72" fill="#d8c398">Contributions (Year)</text>
      <text x="414" y="72" text-anchor="end" font-family="Consolas, monospace" font-size="19" font-weight="bold" fill="#f5d061">{contributions}</text>

      <text x="0" y="108" fill="#d8c398">Guild Allies (Followers)</text>
      <text x="414" y="108" text-anchor="end" font-family="Consolas, monospace" font-size="19" font-weight="bold" fill="#f5d061">{followers}</text>
    </g>

    <line x1="500" y1="36" x2="500" y2="232" stroke="#7f1d1d" stroke-width="1.4"/>

    <text x="538" y="54" font-family="Georgia, serif" font-size="16" font-weight="bold" letter-spacing="3" fill="#f5d061">
      DOMINANT TONGUES
    </text>
    <line x1="538" y1="68" x2="952" y2="68" stroke="url(#ledgerGold)" stroke-width="1"/>

    <g transform="translate(538, 96)" font-family="Consolas, monospace" font-size="15.5" font-weight="bold">
{langs_block}
    </g>
  </g>
</svg>
"""


def render_streak_svg(contributions: int, current_streak: int, longest_streak: int) -> str:
    """Render images/streak.svg with animated 1000px Renaissance Obsidian-Gold styling."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 180" width="100%" role="img" aria-label="Royal Streak Chronicle">
  <defs>
    <linearGradient id="streakBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#070507"/>
      <stop offset="50%" stop-color="#210a12"/>
      <stop offset="100%" stop-color="#070507"/>
    </linearGradient>
    <linearGradient id="streakGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8b6516"/>
      <stop offset="40%" stop-color="#fff8d6">
        <animate attributeName="offset" values="0.12;0.88;0.12" dur="5.6s" repeatCount="indefinite"/>
      </stop>
      <stop offset="72%" stop-color="#d4af37"/>
      <stop offset="100%" stop-color="#7c5611"/>
    </linearGradient>
    <linearGradient id="streakSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f5d061" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fff6c7" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#f5d061" stop-opacity="0"/>
    </linearGradient>
    <filter id="streakGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="streakClip"><rect width="1000" height="180" rx="14"/></clipPath>
  </defs>

  <g clip-path="url(#streakClip)">
    <rect width="1000" height="180" fill="url(#streakBg)"/>

    <g transform="skewX(-24)">
      <rect x="-220" y="-10" width="150" height="200" fill="url(#streakSheen)">
        <animate attributeName="x" values="-220;1280;-220" dur="9.6s" begin="1.2s" keyTimes="0;0.58;1" repeatCount="indefinite"/>
      </rect>
    </g>

    <rect x="10" y="10" width="980" height="160" rx="10" fill="none" stroke="url(#streakGold)" stroke-width="2.2"/>
    <rect x="18" y="18" width="964" height="144" rx="7" fill="none" stroke="#881337" stroke-width="1.2"/>
    <g stroke="#f5d061" stroke-width="2" fill="none" filter="url(#streakGlow)">
      <path d="M 18 46 L 18 18 L 46 18"/><circle cx="25" cy="25" r="2.4" fill="#f5d061"/>
      <path d="M 954 18 L 982 18 L 982 46"/><circle cx="975" cy="25" r="2.4" fill="#f5d061"/>
      <path d="M 18 134 L 18 162 L 46 162"/><circle cx="25" cy="155" r="2.4" fill="#f5d061"/>
      <path d="M 954 162 L 982 162 L 982 134"/><circle cx="975" cy="155" r="2.4" fill="#f5d061"/>
    </g>

    <line x1="333" y1="34" x2="333" y2="146" stroke="#7f1d1d" stroke-width="1.3"/>
    <line x1="667" y1="34" x2="667" y2="146" stroke="#7f1d1d" stroke-width="1.3"/>

    <text x="172" y="78" text-anchor="middle" font-family="Georgia, serif" font-size="44" font-weight="bold" fill="#f5d061" filter="url(#streakGlow)">{contributions}</text>
    <text x="172" y="114" text-anchor="middle" font-family="Georgia, serif" font-size="14.5" font-weight="bold" letter-spacing="2" fill="#f4ecd8">TOTAL CONTRIBUTIONS</text>
    <text x="172" y="136" text-anchor="middle" font-family="Georgia, serif" font-size="13" fill="#d8c398">Last 365 Days</text>

    <g transform="translate(500, 68)">
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="28s" repeatCount="indefinite"/>
        <circle r="44" fill="none" stroke="#f5d061" stroke-width="1.4" stroke-dasharray="7 5"/>
      </g>
      <circle r="36" fill="#2c0913" stroke="#f5d061" stroke-width="2.2" filter="url(#streakGlow)"/>
      <text x="0" y="11" text-anchor="middle" font-family="Georgia, serif" font-size="30" font-weight="bold" fill="#f5d061">{current_streak}</text>
    </g>
    <text x="500" y="130" text-anchor="middle" font-family="Georgia, serif" font-size="14.5" font-weight="bold" letter-spacing="2" fill="#f5d061">CURRENT STREAK</text>
    <text x="500" y="150" text-anchor="middle" font-family="Georgia, serif" font-size="13" fill="#d8c398">Days Unbroken</text>

    <text x="828" y="78" text-anchor="middle" font-family="Georgia, serif" font-size="44" font-weight="bold" fill="#f5d061" filter="url(#streakGlow)">{longest_streak}</text>
    <text x="828" y="114" text-anchor="middle" font-family="Georgia, serif" font-size="14.5" font-weight="bold" letter-spacing="2" fill="#f4ecd8">LONGEST STREAK</text>
    <text x="828" y="136" text-anchor="middle" font-family="Georgia, serif" font-size="13" fill="#d8c398">Days Record</text>
  </g>
</svg>
"""


def render_heatmap_svg(weeks: list[dict], total_contributions: int) -> str:
    """Render images/heatmap.svg as an opulent Da Vinci Celestial Area Graph."""
    month_names = ["", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    days = [day for week in weeks for day in week["contributionDays"]]
    days.sort(key=lambda d: d["date"])

    monthly: dict[str, int] = {}
    active_days = 0
    peak_day_count = 0
    peak_day_date = "—"

    for day in days:
        count = day["contributionCount"]
        ym = day["date"][:7]
        monthly[ym] = monthly.get(ym, 0) + count
        if count > 0:
            active_days += 1
        if count > peak_day_count:
            peak_day_count = count
            peak_day_date = day["date"]

    # Keep the most recent 12 months
    keys = sorted(monthly.keys())[-12:]
    if not keys:
        keys = ["2026-01"]
        monthly["2026-01"] = 0

    values = [monthly[k] for k in keys]
    max_val = max(max(values), 1)
    # Nice rounded ceiling for clean drafting grid
    y_ceil = ((max_val + 9) // 10) * 10

    plot_left = 104
    plot_right = 896
    plot_top = 92
    plot_bottom = 206
    plot_w = plot_right - plot_left
    plot_h = plot_bottom - plot_top

    n = len(keys)
    pts: list[tuple[float, float]] = []
    for i, val in enumerate(values):
        x = plot_left + (plot_w * i / max(n - 1, 1))
        y = plot_bottom - (val / y_ceil) * plot_h
        pts.append((x, y))

    # Build smooth horizontal cubic Bezier spline
    line_parts = [f"M {pts[0][0]:.1f} {pts[0][1]:.1f}"]
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        cx = (x0 + x1) / 2.0
        line_parts.append(f"C {cx:.1f} {y0:.1f}, {cx:.1f} {y1:.1f}, {x1:.1f} {y1:.1f}")
    line_d = " ".join(line_parts)
    area_d = f"{line_d} L {pts[-1][0]:.1f} {plot_bottom:.1f} L {pts[0][0]:.1f} {plot_bottom:.1f} Z"

    # Y-axis horizontal Da Vinci drafting grid
    y_ticks = [0, y_ceil // 2, y_ceil]
    grid_lines = []
    for tv in y_ticks:
        ty = plot_bottom - (tv / y_ceil) * plot_h
        grid_lines.append(
            f'      <line x1="{plot_left}" y1="{ty:.1f}" x2="{plot_right}" y2="{ty:.1f}" '
            f'stroke="#d4af37" stroke-width="0.7" stroke-dasharray="4 5" opacity="0.32"/>\n'
            f'      <text x="{plot_left - 14}" y="{ty + 4:.1f}" text-anchor="end" '
            f'font-family="Consolas, monospace" font-size="11" fill="#c5a059">{tv}</text>'
        )
    grid_block = "\n".join(grid_lines)

    # Traveling Golden Comet + Constellation Echo linking active peaks
    active_pts = [(x, y) for val, (x, y) in zip(values, pts) if val > 0]
    constellation_d = ""
    if len(active_pts) >= 2:
        c_parts = [f"M {active_pts[0][0]:.1f} {active_pts[0][1]:.1f}"]
        for cx_p, cy_p in active_pts[1:]:
            c_parts.append(f"L {cx_p:.1f} {cy_p:.1f}")
        constellation_d = " ".join(c_parts)

    constellation_block = (
        f'      <path d="{constellation_d}" fill="none" stroke="#fff3b0" stroke-width="0.9" stroke-dasharray="3 6" opacity="0.48"/>\n'
        if constellation_d
        else ""
    )

    # Sagittarius Arrow Trajectory from origin/first active peak to Zenith peak
    peak_m_idx = values.index(max(values))
    peak_x, peak_y = pts[peak_m_idx]
    arrow_start_x = active_pts[0][0] if len(active_pts) >= 2 else plot_left + 12
    arrow_start_y = active_pts[0][1] if len(active_pts) >= 2 else plot_bottom - 8
    dx = peak_x - arrow_start_x
    dy = peak_y - arrow_start_y
    length = (dx * dx + dy * dy) ** 0.5 or 1.0
    ux, uy = dx / length, dy / length
    # Stop arrowhead slightly before center star so it points right into the crown
    tip_x = peak_x - ux * 15
    tip_y = peak_y - uy * 15
    base_x = tip_x - ux * 16
    base_y = tip_y - uy * 16
    px, py = -uy * 6.5, ux * 6.5
    archer_arrow_block = ""
    if length > 40:
        archer_arrow_block = (
            f'      <line x1="{arrow_start_x:.1f}" y1="{arrow_start_y:.1f}" x2="{tip_x:.1f}" y2="{tip_y:.1f}" '
            f'stroke="#f5d061" stroke-width="1.8" stroke-dasharray="6 4" opacity="0.82" filter="url(#cgGlow)"/>\n'
            f'      <polygon points="{tip_x:.1f},{tip_y:.1f} {base_x + px:.1f},{base_y + py:.1f} {base_x - px:.1f},{base_y - py:.1f}" '
            f'fill="#fff3b0" stroke="#f5d061" stroke-width="0.8" filter="url(#cgJewel)"/>\n'
            f'      <circle r="3.6" fill="#fff8d6" filter="url(#cgJewel)">\n'
            f'        <animateMotion path="M {arrow_start_x:.1f} {arrow_start_y:.1f} L {tip_x:.1f} {tip_y:.1f}" dur="3.4s" repeatCount="indefinite"/>\n'
            f'        <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.15;0.85;1" dur="3.4s" repeatCount="indefinite"/>\n'
            f'      </circle>\n'
        )

    # Vertical ticks, month labels, and radiant star nodes
    v_guides = []
    m_labels = []
    nodes = []
    for i, (k, val, (x, y)) in enumerate(zip(keys, values, pts)):
        m_num = int(k[5:7])
        label = month_names[m_num]
        v_guides.append(
            f'      <line x1="{x:.1f}" y1="{plot_top}" x2="{x:.1f}" y2="{plot_bottom}" '
            f'stroke="#7f1d1d" stroke-width="0.6" opacity="0.35"/>'
        )
        m_labels.append(
            f'      <text x="{x:.1f}" y="{plot_bottom + 20}" text-anchor="middle" '
            f'font-family="Georgia, serif" font-size="11" letter-spacing="1.2" '
            f'fill="{"#f5d061" if val > 0 else "#a58d63"}" font-weight="{"bold" if i == peak_m_idx else "normal"}">{label}</text>'
        )
        if val > 0:
            if i == peak_m_idx:
                nodes.append(
                    f'      <g transform="translate({x:.1f}, {y:.1f})">\n'
                    f'        <g opacity="0.62">\n'
                    f'          <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="16s" repeatCount="indefinite"/>\n'
                    f'          <circle r="22" fill="none" stroke="#f5d061" stroke-width="0.8" stroke-dasharray="4 4"/>\n'
                    f'          <line x1="0" y1="-28" x2="0" y2="28" stroke="#f5d061" stroke-width="1"/>\n'
                    f'          <line x1="-28" y1="0" x2="28" y2="0" stroke="#f5d061" stroke-width="1"/>\n'
                    f'          <line x1="-19" y1="-19" x2="19" y2="19" stroke="#dc2626" stroke-width="0.9"/>\n'
                    f'          <line x1="19" y1="-19" x2="-19" y2="19" stroke="#dc2626" stroke-width="0.9"/>\n'
                    f'        </g>\n'
                    f'        <circle r="16" fill="#dc2626" opacity="0.32">\n'
                    f'          <animate attributeName="r" values="12;26;12" dur="2.6s" repeatCount="indefinite"/>\n'
                    f'          <animate attributeName="opacity" values="0.45;0.1;0.45" dur="2.6s" repeatCount="indefinite"/>\n'
                    f'        </circle>\n'
                    f'        <polygon points="0,-11.5 3.4,-3.4 11.5,0 3.4,3.4 0,11.5 -3.4,3.4 -11.5,0 -3.4,-3.4" fill="#fff8d6" stroke="#f5d061" stroke-width="1.1" filter="url(#cgJewel)"/>\n'
                    f'        <text x="0" y="-33" text-anchor="middle" font-family="Georgia, serif" font-size="9.5" letter-spacing="2" fill="#f5d061">♐ ZENITH</text>\n'
                    f'        <text x="0" y="-18" text-anchor="middle" font-family="Georgia, serif" font-size="14" font-weight="bold" fill="#fff3b0">{val}</text>\n'
                    f'      </g>'
                )
            else:
                nodes.append(
                    f'      <g transform="translate({x:.1f}, {y:.1f})">\n'
                    f'        <polygon points="0,-6.5 6.5,0 0,6.5 -6.5,0" fill="#dc2626" stroke="#f5d061" stroke-width="1.2" filter="url(#cgGlow)"/>\n'
                    f'        <text x="0" y="-12" text-anchor="middle" font-family="Georgia, serif" font-size="12" font-weight="bold" fill="#f5d061">{val}</text>\n'
                    f'      </g>'
                )
        else:
            nodes.append(
                f'      <circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="#6b4a16" stroke="#b8860b" stroke-width="0.6" opacity="0.65"/>'
            )

    v_guides_block = "\n".join(v_guides)
    m_labels_block = "\n".join(m_labels)
    nodes_block = "\n".join(nodes)
    peak_month_name = month_names[int(keys[peak_m_idx][5:7])]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 310" width="100%" role="img" aria-label="Charta Contributionvm - Da Vinci Celestial Activity Graph">
  <defs>
    <linearGradient id="cgBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#060406"/>
      <stop offset="50%" stop-color="#1d0811"/>
      <stop offset="100%" stop-color="#070507"/>
    </linearGradient>
    <radialGradient id="cgHalo" cx="55%" cy="46%" r="50%">
      <stop offset="0%" stop-color="#991b1b" stop-opacity="0.34">
        <animate attributeName="stop-opacity" values="0.24;0.42;0.24" dur="5.2s" repeatCount="indefinite"/>
      </stop>
      <stop offset="100%" stop-color="#060406" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="cgGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8b6516"/>
      <stop offset="35%" stop-color="#f5d061"/>
      <stop offset="50%" stop-color="#fff8d6">
        <animate attributeName="offset" values="0.12;0.88;0.12" dur="5.4s" repeatCount="indefinite"/>
      </stop>
      <stop offset="72%" stop-color="#d4af37"/>
      <stop offset="100%" stop-color="#7c5611"/>
    </linearGradient>
    <linearGradient id="cgArea" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#f5d061" stop-opacity="0.46"/>
      <stop offset="45%" stop-color="#b91c1c" stop-opacity="0.32"/>
      <stop offset="100%" stop-color="#1a080f" stop-opacity="0.04"/>
    </linearGradient>
    <linearGradient id="cgPillar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#150a0d"/>
      <stop offset="45%" stop-color="#462b14"/>
      <stop offset="55%" stop-color="#d4af37" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#0f070a"/>
    </linearGradient>
    <linearGradient id="cgSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f5d061" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fff6c7" stop-opacity="0.15"/>
      <stop offset="100%" stop-color="#f5d061" stop-opacity="0"/>
    </linearGradient>
    <filter id="cgGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.2" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="cgJewel" x="-70%" y="-70%" width="240%" height="240%">
      <feGaussianBlur stdDeviation="3.2" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="cgClip"><rect width="1000" height="310" rx="14"/></clipPath>
  </defs>

  <g clip-path="url(#cgClip)">
    <rect width="1000" height="310" fill="url(#cgBg)"/>
    <rect width="1000" height="310" fill="url(#cgHalo)"/>

    <!-- Rotating Metaphor Astrolabe Watermark -->
    <g transform="translate(500, 152)" opacity="0.15">
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="96s" repeatCount="indefinite"/>
        <circle r="134" fill="none" stroke="#f5d061" stroke-width="1" stroke-dasharray="6 6"/>
        <circle r="98" fill="none" stroke="#dc2626" stroke-width="0.9"/>
        <polygon points="0,-128 110,64 -110,64" fill="none" stroke="#f5d061" stroke-width="0.8"/>
      </g>
    </g>

    <!-- Diagonal Golden Foil Sweep -->
    <g transform="skewX(-24)">
      <rect x="-220" y="-10" width="160" height="330" fill="url(#cgSheen)">
        <animate attributeName="x" values="-220;1280;-220" dur="9.8s" keyTimes="0;0.58;1" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Side Baroque Cathedral Pilasters -->
    <g opacity="0.72">
      <rect x="24" y="48" width="22" height="214" fill="url(#cgPillar)" stroke="#9a7420" stroke-width="0.8"/>
      <rect x="19" y="40" width="32" height="9" rx="2" fill="#2b1b12" stroke="#d4af37" stroke-width="0.9"/>
      <rect x="19" y="261" width="32" height="9" rx="2" fill="#2b1b12" stroke="#d4af37" stroke-width="0.9"/>

      <rect x="954" y="48" width="22" height="214" fill="url(#cgPillar)" stroke="#9a7420" stroke-width="0.8"/>
      <rect x="949" y="40" width="32" height="9" rx="2" fill="#2b1b12" stroke="#d4af37" stroke-width="0.9"/>
      <rect x="949" y="261" width="32" height="9" rx="2" fill="#2b1b12" stroke="#d4af37" stroke-width="0.9"/>
    </g>

    <!-- Double Gilded Frame & Corner Filigree -->
    <rect x="10" y="10" width="980" height="290" rx="10" fill="none" stroke="url(#cgGold)" stroke-width="2.4"/>
    <rect x="17" y="17" width="966" height="276" rx="7" fill="none" stroke="#881337" stroke-width="1.2"/>
    <g stroke="#f5d061" stroke-width="2" fill="none" filter="url(#cgGlow)">
      <path d="M 17 50 L 17 17 L 50 17"/><circle cx="24" cy="24" r="2.6" fill="#f5d061"/>
      <path d="M 950 17 L 983 17 L 983 50"/><circle cx="976" cy="24" r="2.6" fill="#f5d061"/>
      <path d="M 17 260 L 17 293 L 50 293"/><circle cx="24" cy="286" r="2.6" fill="#f5d061"/>
      <path d="M 950 293 L 983 293 L 983 260"/><circle cx="976" cy="286" r="2.6" fill="#f5d061"/>
    </g>

    <!-- Header Cornice -->
    <line x1="70" y1="45" x2="282" y2="45" stroke="url(#cgGold)" stroke-width="1" opacity="0.8"/>
    <line x1="718" y1="45" x2="930" y2="45" stroke="url(#cgGold)" stroke-width="1" opacity="0.8"/>
    <text x="500" y="50" text-anchor="middle" font-family="Georgia, serif" font-size="16.5" font-weight="bold" letter-spacing="3.5" fill="url(#cgGold)" filter="url(#cgGlow)">
      ♐  SAGITTA CONTRIBVTIONVM  ♐
    </text>
    <text x="500" y="68" text-anchor="middle" font-family="Georgia, serif" font-size="11" font-style="italic" letter-spacing="2.2" fill="#d8c398">
      THE ARCHER'S CELESTIAL ACTIVITY GRAPH  ·  {USERNAME.upper()}
    </text>

    <!-- Faint Sagittarius Constellation in Quiet Left Sky -->
    <g opacity="0.34" stroke="#d4af37" stroke-width="0.75" stroke-dasharray="3 4">
      <line x1="158" y1="126" x2="205" y2="104"/>
      <line x1="205" y1="104" x2="248" y2="132"/>
      <line x1="248" y1="132" x2="222" y2="168"/>
      <line x1="222" y1="168" x2="174" y2="158"/>
      <line x1="174" y1="158" x2="158" y2="126"/>
    </g>
    <g fill="#f5d061" opacity="0.72" filter="url(#cgGlow)">
      <circle cx="158" cy="126" r="1.9"><animate attributeName="opacity" values="0.3;0.95;0.3" dur="3.4s" repeatCount="indefinite"/></circle>
      <circle cx="205" cy="104" r="2.4"><animate attributeName="opacity" values="0.9;0.3;0.9" dur="4.1s" repeatCount="indefinite"/></circle>
      <circle cx="248" cy="132" r="1.8"><animate attributeName="opacity" values="0.35;0.95;0.35" dur="2.9s" repeatCount="indefinite"/></circle>
      <circle cx="222" cy="168" r="2.1"><animate attributeName="opacity" values="0.85;0.3;0.85" dur="3.7s" repeatCount="indefinite"/></circle>
      <circle cx="174" cy="158" r="1.8"><animate attributeName="opacity" values="0.3;0.85;0.3" dur="4.5s" repeatCount="indefinite"/></circle>
    </g>

    <!-- Da Vinci Folio Grid -->
    <g>
{grid_block}
{v_guides_block}
      <line x1="{plot_left}" y1="{plot_bottom}" x2="{plot_right}" y2="{plot_bottom}" stroke="#d4af37" stroke-width="1.2" opacity="0.85"/>
    </g>

    <!-- Velvet Crimson to Imperial Gold Area Fill + Constellation + Archer Trajectory Arrow + Spline + Comet -->
    <path d="{area_d}" fill="url(#cgArea)"/>
{constellation_block}{archer_arrow_block}    <path d="{line_d}" fill="none" stroke="url(#cgGold)" stroke-width="3" stroke-linecap="round" filter="url(#cgGlow)"/>
    <circle r="4.8" fill="#fff8d6" filter="url(#cgJewel)">
      <animateMotion path="{line_d}" dur="5.8s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="0.2;1;1;0.3" keyTimes="0;0.1;0.9;1" dur="5.8s" repeatCount="indefinite"/>
    </circle>

    <!-- Month Labels & Star Nodes -->
    <g>
{m_labels_block}
{nodes_block}
    </g>

    <!-- Bottom Imperial Summary Plaque -->
    <rect x="66" y="242" width="868" height="40" rx="8" fill="#180a10" stroke="#9a7420" stroke-width="1"/>
    <line x1="292" y1="251" x2="292" y2="273" stroke="#7f1d1d" stroke-width="1"/>
    <line x1="504" y1="251" x2="504" y2="273" stroke="#7f1d1d" stroke-width="1"/>
    <line x1="712" y1="251" x2="712" y2="273" stroke="#7f1d1d" stroke-width="1"/>

    <text x="179" y="267" text-anchor="middle" font-family="Georgia, serif" font-size="13.5" fill="#f4ecd8">
      <tspan font-weight="bold" fill="#f5d061">{total_contributions}</tspan> Total Contributions
    </text>
    <text x="398" y="267" text-anchor="middle" font-family="Georgia, serif" font-size="13.5" fill="#f4ecd8">
      <tspan font-weight="bold" fill="#f5d061">{active_days}</tspan> Active Days
    </text>
    <text x="608" y="267" text-anchor="middle" font-family="Georgia, serif" font-size="13.5" fill="#f4ecd8">
      Peak Month: <tspan font-weight="bold" fill="#fff3b0">{peak_month_name}</tspan> ({max(values)})
    </text>
    <text x="822" y="267" text-anchor="middle" font-family="Georgia, serif" font-size="13.5" fill="#f4ecd8">
      Peak Day: <tspan font-weight="bold" fill="#fff3b0">{peak_day_count}</tspan> <tspan font-size="11.5" fill="#d8c398">({peak_day_date})</tspan>
    </text>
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
