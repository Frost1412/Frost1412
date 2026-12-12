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
        y_text = 12 + idx * 38
        y_bar = 20 + idx * 38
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

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 250" width="100%" role="img" aria-label="Royal Ledger - GitHub Statistics">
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
    <clipPath id="ledgerClip"><rect width="1000" height="250" rx="14"/></clipPath>
  </defs>

  <g clip-path="url(#ledgerClip)">
    <rect width="1000" height="250" fill="url(#ledgerBg)"/>
    <g transform="skewX(-24)">
      <rect x="-220" y="-10" width="150" height="270" fill="url(#ledgerSheen)">
        <animate attributeName="x" values="-220;1280;-220" dur="10.5s" keyTimes="0;0.58;1" repeatCount="indefinite"/>
      </rect>
    </g>

    <rect x="10" y="10" width="980" height="230" rx="10" fill="none" stroke="url(#ledgerGold)" stroke-width="2.2"/>
    <rect x="18" y="18" width="964" height="214" rx="7" fill="none" stroke="#881337" stroke-width="1.2"/>

    <text x="48" y="54" font-family="Georgia, serif" font-size="16" font-weight="bold" letter-spacing="3" fill="#f5d061">
      ROYAL LEDGER · {USERNAME.upper()}
    </text>
    <line x1="48" y1="68" x2="462" y2="68" stroke="url(#ledgerGold)" stroke-width="1"/>

    <g transform="translate(48, 100)" font-family="Georgia, serif" font-size="17.5">
      <text x="0" y="0" fill="#d8c398">Public Chronicles</text>
      <text x="414" y="0" text-anchor="end" font-family="Consolas, monospace" font-size="19" font-weight="bold" fill="#f5d061">{repos_count}</text>

      <text x="0" y="36" fill="#d8c398">Total Stars Earned</text>
      <text x="414" y="36" text-anchor="end" font-family="Consolas, monospace" font-size="19" font-weight="bold" fill="#f5d061">{stars_count}</text>

      <text x="0" y="72" fill="#d8c398">Contributions (Year)</text>
      <text x="414" y="72" text-anchor="end" font-family="Consolas, monospace" font-size="19" font-weight="bold" fill="#f5d061">{contributions}</text>

      <text x="0" y="108" fill="#d8c398">Guild Allies (Followers)</text>
      <text x="414" y="108" text-anchor="end" font-family="Consolas, monospace" font-size="19" font-weight="bold" fill="#f5d061">{followers}</text>
    </g>

    <line x1="500" y1="36" x2="500" y2="214" stroke="#7f1d1d" stroke-width="1.4"/>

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
    """Render images/heatmap.svg as an opulent Renaissance x Metaphor stained-glass diamond mosaic."""
    recent_weeks = weeks[-53:]
    step = 16
    origin_x = (1000 - (len(recent_weeks) * step)) // 2 + 8
    origin_y = 104

    month_names = ["", "JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    month_labels = []
    last_month = ""
    active_days = 0
    peak_count = 0
    peak_date = "—"

    def jewel_polygon(cx: float, cy: float, r: float) -> str:
        return f"{cx:.1f},{cy - r:.1f} {cx + r:.1f},{cy:.1f} {cx:.1f},{cy + r:.1f} {cx - r:.1f},{cy:.1f}"

    tiles = []
    for w_idx, week in enumerate(recent_weeks):
        cx = origin_x + w_idx * step
        days = week["contributionDays"]
        if days:
            first_date = days[0]["date"]
            month_num = int(first_date[5:7])
            m_label = month_names[month_num]
            if m_label != last_month and w_idx < len(recent_weeks) - 2:
                month_labels.append(
                    f'      <text x="{cx}" y="86" text-anchor="middle" font-family="Georgia, serif" font-size="10.5" letter-spacing="1.2" fill="#d8c398">{m_label}</text>'
                )
                last_month = m_label

        for d_idx, day in enumerate(days):
            cy = origin_y + d_idx * step
            count = day["contributionCount"]
            if count > 0:
                active_days += 1
            if count > peak_count:
                peak_count = count
                peak_date = day["date"]

            title = f"{day['date']}: {count} contribution{'s' if count != 1 else ''}"
            if count <= 0:
                pts = jewel_polygon(cx, cy, 5.8)
                tiles.append(
                    f'      <polygon points="{pts}" fill="#140b0f" stroke="#2f1c23" stroke-width="0.7"><title>{title}</title></polygon>'
                )
            elif count <= 2:
                pts = jewel_polygon(cx, cy, 6.2)
                tiles.append(
                    f'      <polygon points="{pts}" fill="#6e4714" stroke="#b8860b" stroke-width="0.8"><title>{title}</title></polygon>'
                )
            elif count <= 5:
                pts = jewel_polygon(cx, cy, 6.6)
                tiles.append(
                    f'      <polygon points="{pts}" fill="#c5971f" stroke="#f5d061" stroke-width="0.9"><title>{title}</title></polygon>'
                )
            elif count <= 9:
                pts = jewel_polygon(cx, cy, 7.0)
                tiles.append(
                    f'      <polygon points="{pts}" fill="#b91c1c" stroke="#f5d061" stroke-width="1.0" filter="url(#hmGlow)"><title>{title}</title></polygon>'
                )
            else:
                pts = jewel_polygon(cx, cy, 7.4)
                dur = 2.2 + (w_idx + d_idx) % 4 * 0.45
                tiles.append(
                    f'      <polygon points="{pts}" fill="#fff3b0" stroke="#f5d061" stroke-width="1.2" filter="url(#hmJewel)">'
                    f'<animate attributeName="opacity" values="0.78;1;0.78" dur="{dur:.2f}s" repeatCount="indefinite"/>'
                    f"<title>{title}</title></polygon>"
                )

    months_block = "\n".join(month_labels)
    tiles_block = "\n".join(tiles)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 302" width="100%" role="img" aria-label="Celestial Stained-Glass Contribution Mosaic - {USERNAME}">
  <defs>
    <linearGradient id="hmBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#060406"/>
      <stop offset="50%" stop-color="#1c0811"/>
      <stop offset="100%" stop-color="#070507"/>
    </linearGradient>
    <radialGradient id="hmRoseHalo" cx="50%" cy="50%" r="48%">
      <stop offset="0%" stop-color="#991b1b" stop-opacity="0.34">
        <animate attributeName="stop-opacity" values="0.24;0.42;0.24" dur="5.2s" repeatCount="indefinite"/>
      </stop>
      <stop offset="60%" stop-color="#450a0a" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#060406" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="hmGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8b6516"/>
      <stop offset="35%" stop-color="#f5d061"/>
      <stop offset="50%" stop-color="#fff8d6">
        <animate attributeName="offset" values="0.12;0.88;0.12" dur="5.6s" repeatCount="indefinite"/>
      </stop>
      <stop offset="72%" stop-color="#d4af37"/>
      <stop offset="100%" stop-color="#7c5611"/>
    </linearGradient>
    <linearGradient id="hmPillar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#150a0d"/>
      <stop offset="45%" stop-color="#462b14"/>
      <stop offset="55%" stop-color="#d4af37" stop-opacity="0.45"/>
      <stop offset="100%" stop-color="#0f070a"/>
    </linearGradient>
    <linearGradient id="hmSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f5d061" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fff6c7" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#f5d061" stop-opacity="0"/>
    </linearGradient>
    <filter id="hmGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.0" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="hmJewel" x="-60%" y="-60%" width="220%" height="220%">
      <feGaussianBlur stdDeviation="3.0" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="hmClip"><rect width="1000" height="302" rx="14"/></clipPath>
  </defs>

  <g clip-path="url(#hmClip)">
    <rect width="1000" height="302" fill="url(#hmBg)"/>
    <rect width="1000" height="302" fill="url(#hmRoseHalo)"/>

    <!-- Subtle Rotating Metaphor Astrolabe Behind Stained Glass -->
    <g transform="translate(500, 152)" opacity="0.16">
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="90s" repeatCount="indefinite"/>
        <circle r="136" fill="none" stroke="#f5d061" stroke-width="1" stroke-dasharray="6 6"/>
        <circle r="102" fill="none" stroke="#dc2626" stroke-width="0.9"/>
        <polygon points="0,-130 112,65 -112,65" fill="none" stroke="#f5d061" stroke-width="0.8"/>
        <polygon points="0,130 112,-65 -112,-65" fill="none" stroke="#dc2626" stroke-width="0.8"/>
      </g>
    </g>

    <!-- Diagonal Golden Foil Sweep -->
    <g transform="skewX(-24)">
      <rect x="-220" y="-10" width="160" height="325" fill="url(#hmSheen)">
        <animate attributeName="x" values="-220;1280;-220" dur="9.6s" keyTimes="0;0.58;1" repeatCount="indefinite"/>
      </rect>
    </g>

    <!-- Side Baroque Cathedral Pilasters -->
    <g opacity="0.72">
      <rect x="24" y="48" width="22" height="206" fill="url(#hmPillar)" stroke="#9a7420" stroke-width="0.8"/>
      <rect x="19" y="40" width="32" height="9" rx="2" fill="#2b1b12" stroke="#d4af37" stroke-width="0.9"/>
      <rect x="19" y="253" width="32" height="9" rx="2" fill="#2b1b12" stroke="#d4af37" stroke-width="0.9"/>

      <rect x="954" y="48" width="22" height="206" fill="url(#hmPillar)" stroke="#9a7420" stroke-width="0.8"/>
      <rect x="949" y="40" width="32" height="9" rx="2" fill="#2b1b12" stroke="#d4af37" stroke-width="0.9"/>
      <rect x="949" y="253" width="32" height="9" rx="2" fill="#2b1b12" stroke="#d4af37" stroke-width="0.9"/>
    </g>

    <!-- Ornate Double Gilded Borders & Corner Filigree -->
    <rect x="10" y="10" width="980" height="282" rx="10" fill="none" stroke="url(#hmGold)" stroke-width="2.4"/>
    <rect x="17" y="17" width="966" height="268" rx="7" fill="none" stroke="#881337" stroke-width="1.2"/>
    <g stroke="#f5d061" stroke-width="2" fill="none" filter="url(#hmGlow)">
      <path d="M 17 50 L 17 17 L 50 17"/><circle cx="24" cy="24" r="2.6" fill="#f5d061"/>
      <path d="M 950 17 L 983 17 L 983 50"/><circle cx="976" cy="24" r="2.6" fill="#f5d061"/>
      <path d="M 17 252 L 17 285 L 50 285"/><circle cx="24" cy="278" r="2.6" fill="#f5d061"/>
      <path d="M 950 285 L 983 285 L 983 252"/><circle cx="976" cy="278" r="2.6" fill="#f5d061"/>
    </g>

    <!-- Top Imperial Cornice & Moon Crest -->
    <line x1="70" y1="46" x2="292" y2="46" stroke="url(#hmGold)" stroke-width="1" opacity="0.8"/>
    <line x1="708" y1="46" x2="930" y2="46" stroke="url(#hmGold)" stroke-width="1" opacity="0.8"/>
    <text x="500" y="51" text-anchor="middle" font-family="Georgia, serif" font-size="16" font-weight="bold" letter-spacing="3.5" fill="url(#hmGold)" filter="url(#hmGlow)">
      ✦  VITRAVM CONTRIBVTIONVM  ✦
    </text>
    <text x="500" y="68" text-anchor="middle" font-family="Georgia, serif" font-size="11" font-style="italic" letter-spacing="2.2" fill="#d8c398">
      STAINED-GLASS MOSAIC OF THE ROYAL YEAR  ·  {USERNAME.upper()}
    </text>

    <!-- Month Labels -->
    <g>
{months_block}
    </g>

    <!-- Day-of-Week Markers -->
    <g font-family="Georgia, serif" font-size="9.5" fill="#c5a059" text-anchor="end">
      <text x="{origin_x - 13}" y="{origin_y + step + 3.5}">M</text>
      <text x="{origin_x - 13}" y="{origin_y + step * 3 + 3.5}">W</text>
      <text x="{origin_x - 13}" y="{origin_y + step * 5 + 3.5}">F</text>
    </g>

    <!-- Stained-Glass Diamond Jewels Grid (53x7) -->
    <g>
{tiles_block}
    </g>

    <!-- Bottom Imperial Plaque: Summary Metrics + Diamond Legend -->
    <rect x="66" y="232" width="868" height="44" rx="8" fill="#180a10" stroke="#9a7420" stroke-width="1"/>
    <line x1="265" y1="242" x2="265" y2="266" stroke="#7f1d1d" stroke-width="1"/>
    <line x1="455" y1="242" x2="455" y2="266" stroke="#7f1d1d" stroke-width="1"/>
    <line x1="695" y1="242" x2="695" y2="266" stroke="#7f1d1d" stroke-width="1"/>

    <text x="165" y="259" text-anchor="middle" font-family="Georgia, serif" font-size="13.5" fill="#f4ecd8">
      <tspan font-weight="bold" fill="#f5d061">{total_contributions}</tspan> Contributions
    </text>
    <text x="360" y="259" text-anchor="middle" font-family="Georgia, serif" font-size="13.5" fill="#f4ecd8">
      <tspan font-weight="bold" fill="#f5d061">{active_days}</tspan> Active Days
    </text>
    <text x="575" y="259" text-anchor="middle" font-family="Georgia, serif" font-size="13.5" fill="#f4ecd8">
      Peak: <tspan font-weight="bold" fill="#fff3b0">{peak_count}</tspan> <tspan font-size="11.5" fill="#d8c398">({peak_date})</tspan>
    </text>

    <!-- 5-Jewel Legend -->
    <g transform="translate(756, 254)" font-family="Georgia, serif" font-size="11.5" fill="#d8c398">
      <text x="-10" y="4" text-anchor="end">Less</text>
      <polygon points="8,-5 13,0 8,5 3,0" fill="#140b0f" stroke="#2f1c23" stroke-width="0.7"/>
      <polygon points="28,-5.5 33.5,0 28,5.5 22.5,0" fill="#6e4714" stroke="#b8860b" stroke-width="0.8"/>
      <polygon points="48,-6 54,0 48,6 42,0" fill="#c5971f" stroke="#f5d061" stroke-width="0.9"/>
      <polygon points="68,-6.5 74.5,0 68,6.5 61.5,0" fill="#b91c1c" stroke="#f5d061" stroke-width="1"/>
      <polygon points="88,-7 95,0 88,7 81,0" fill="#fff3b0" stroke="#f5d061" stroke-width="1.1" filter="url(#hmJewel)"/>
      <text x="106" y="4">More</text>
    </g>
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
