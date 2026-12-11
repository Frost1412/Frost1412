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
    """Render images/stats.svg with animated Renaissance Obsidian-Gold styling."""
    bar_colors = ["#f5d061", "#dc2626", "#b8860b", "#991b1b"]
    lang_rows = []
    for idx, (lang, pct) in enumerate(top_langs[:4]):
        y_text = 12 + idx * 36
        y_bar = 20 + idx * 36
        width = max(16, int(512 * (pct / 100.0)))
        dur = 1.4 + idx * 0.2
        color = bar_colors[idx % len(bar_colors)]
        safe_lang = lang.replace("&", "&amp;")
        lang_rows.append(
            f'      <text x="0" y="{y_text}" fill="#f4ecd8">{safe_lang}</text>\n'
            f'      <text x="512" y="{y_text}" text-anchor="end" fill="#f5d061">{pct:.1f}%</text>\n'
            f'      <rect x="0" y="{y_bar}" width="512" height="8" rx="4" fill="#1e1416"/>\n'
            f'      <rect x="0" y="{y_bar}" width="{width}" height="8" rx="4" fill="{color}">\n'
            f'        <animate attributeName="width" from="0" to="{width}" dur="{dur:.1f}s" fill="freeze"/>\n'
            f'      </rect>'
        )
    langs_block = "\n".join(lang_rows)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 240" width="100%" role="img" aria-label="Royal Ledger - GitHub Statistics">
  <defs>
    <linearGradient id="ledgerBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#090608"/>
      <stop offset="50%" stop-color="#170a0f"/>
      <stop offset="100%" stop-color="#090608"/>
    </linearGradient>
    <linearGradient id="ledgerGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8b6516"/>
      <stop offset="40%" stop-color="#fff3b0">
        <animate attributeName="offset" values="0.1;0.9;0.1" dur="5.8s" repeatCount="indefinite"/>
      </stop>
      <stop offset="70%" stop-color="#d4af37"/>
      <stop offset="100%" stop-color="#8b6516"/>
    </linearGradient>
    <linearGradient id="ledgerSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f5d061" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fff3b0" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#f5d061" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="ledgerClip"><rect width="1200" height="240" rx="12"/></clipPath>
  </defs>

  <g clip-path="url(#ledgerClip)">
    <rect width="1200" height="240" fill="url(#ledgerBg)"/>
    <g transform="skewX(-24)">
      <rect x="-240" y="-10" width="150" height="260" fill="url(#ledgerSheen)">
        <animate attributeName="x" values="-240;1520;-240" dur="10.5s" keyTimes="0;0.55;1" repeatCount="indefinite"/>
      </rect>
    </g>

    <rect x="10" y="10" width="1180" height="220" rx="8" fill="none" stroke="url(#ledgerGold)" stroke-width="2"/>
    <rect x="16" y="16" width="1168" height="208" rx="6" fill="none" stroke="#881337" stroke-width="1.1"/>

    <text x="48" y="52" font-family="Georgia, serif" font-size="15" letter-spacing="3" fill="#f5d061">
      ROYAL LEDGER · {USERNAME.upper()}
    </text>
    <line x1="48" y1="64" x2="560" y2="64" stroke="url(#ledgerGold)" stroke-width="0.9"/>

    <g transform="translate(48, 92)" font-family="Georgia, serif" font-size="16">
      <text x="0" y="0" fill="#c5a059">Public Chronicles</text>
      <text x="510" y="0" text-anchor="end" font-family="Consolas, monospace" font-weight="bold" fill="#f5d061">{repos_count}</text>

      <text x="0" y="34" fill="#c5a059">Total Stars Earned</text>
      <text x="510" y="34" text-anchor="end" font-family="Consolas, monospace" font-weight="bold" fill="#f5d061">{stars_count}</text>

      <text x="0" y="68" fill="#c5a059">Contributions (Last Year)</text>
      <text x="510" y="68" text-anchor="end" font-family="Consolas, monospace" font-weight="bold" fill="#f5d061">{contributions}</text>

      <text x="0" y="102" fill="#c5a059">Allies (Followers)</text>
      <text x="510" y="102" text-anchor="end" font-family="Consolas, monospace" font-weight="bold" fill="#f5d061">{followers}</text>
    </g>

    <line x1="600" y1="34" x2="600" y2="206" stroke="#7f1d1d" stroke-width="1.4"/>

    <text x="640" y="52" font-family="Georgia, serif" font-size="15" letter-spacing="3" fill="#f5d061">
      DOMINANT TONGUES
    </text>
    <line x1="640" y1="64" x2="1152" y2="64" stroke="url(#ledgerGold)" stroke-width="0.9"/>

    <g transform="translate(640, 88)" font-family="Consolas, monospace" font-size="14">
{langs_block}
    </g>
  </g>
</svg>
"""


def render_streak_svg(contributions: int, current_streak: int, longest_streak: int) -> str:
    """Render images/streak.svg with animated Renaissance Obsidian-Gold styling."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 160" width="100%" role="img" aria-label="Royal Streak Chronicle">
  <defs>
    <linearGradient id="streakBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#090608"/>
      <stop offset="50%" stop-color="#1d0a10"/>
      <stop offset="100%" stop-color="#090608"/>
    </linearGradient>
    <linearGradient id="streakGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8b6516"/>
      <stop offset="40%" stop-color="#fff3b0">
        <animate attributeName="offset" values="0.1;0.9;0.1" dur="5.6s" repeatCount="indefinite"/>
      </stop>
      <stop offset="70%" stop-color="#d4af37"/>
      <stop offset="100%" stop-color="#8b6516"/>
    </linearGradient>
    <linearGradient id="streakSheen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#f5d061" stop-opacity="0"/>
      <stop offset="50%" stop-color="#fff3b0" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#f5d061" stop-opacity="0"/>
    </linearGradient>
    <filter id="streakGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <clipPath id="streakClip"><rect width="1200" height="160" rx="12"/></clipPath>
  </defs>

  <g clip-path="url(#streakClip)">
    <rect width="1200" height="160" fill="url(#streakBg)"/>

    <g transform="skewX(-24)">
      <rect x="-240" y="-10" width="150" height="180" fill="url(#streakSheen)">
        <animate attributeName="x" values="-240;1520;-240" dur="9.5s" begin="1.2s" keyTimes="0;0.55;1" repeatCount="indefinite"/>
      </rect>
    </g>

    <rect x="10" y="10" width="1180" height="140" rx="8" fill="none" stroke="url(#streakGold)" stroke-width="2"/>
    <rect x="16" y="16" width="1168" height="128" rx="6" fill="none" stroke="#881337" stroke-width="1.1"/>

    <line x1="400" y1="28" x2="400" y2="132" stroke="#7f1d1d" stroke-width="1.2"/>
    <line x1="800" y1="28" x2="800" y2="132" stroke="#7f1d1d" stroke-width="1.2"/>

    <text x="200" y="68" text-anchor="middle" font-family="Georgia, serif" font-size="38" font-weight="bold" fill="#f5d061" filter="url(#streakGlow)">{contributions}</text>
    <text x="200" y="100" text-anchor="middle" font-family="Georgia, serif" font-size="13" letter-spacing="2" fill="#f4ecd8">TOTAL CONTRIBUTIONS</text>
    <text x="200" y="120" text-anchor="middle" font-family="Georgia, serif" font-size="11" fill="#c5a059">Last 365 Days</text>

    <g transform="translate(600, 58)">
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="28s" repeatCount="indefinite"/>
        <circle r="39" fill="none" stroke="#f5d061" stroke-width="1.2" stroke-dasharray="6 4"/>
      </g>
      <circle r="32" fill="#2a0a10" stroke="#f5d061" stroke-width="2" filter="url(#streakGlow)"/>
      <text x="0" y="9" text-anchor="middle" font-family="Georgia, serif" font-size="25" font-weight="bold" fill="#f5d061">{current_streak}</text>
    </g>
    <text x="600" y="114" text-anchor="middle" font-family="Georgia, serif" font-size="13" letter-spacing="2" fill="#f5d061">CURRENT STREAK</text>
    <text x="600" y="132" text-anchor="middle" font-family="Georgia, serif" font-size="11" fill="#c5a059">Days Unbroken</text>

    <text x="1000" y="68" text-anchor="middle" font-family="Georgia, serif" font-size="38" font-weight="bold" fill="#f5d061" filter="url(#streakGlow)">{longest_streak}</text>
    <text x="1000" y="100" text-anchor="middle" font-family="Georgia, serif" font-size="13" letter-spacing="2" fill="#f4ecd8">LONGEST STREAK</text>
    <text x="1000" y="120" text-anchor="middle" font-family="Georgia, serif" font-size="11" fill="#c5a059">Days Record</text>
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


if __name__ == "__main__":
    main()
