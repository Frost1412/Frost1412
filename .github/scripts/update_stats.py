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
    """Render images/stats.svg with Renaissance Obsidian-Gold styling."""
    bar_colors = ["#f5d061", "#dc2626", "#b8860b", "#991b1b"]
    lang_rows = []
    for idx, (lang, pct) in enumerate(top_langs[:4]):
        y_text = 12 + idx * 36
        y_bar = 20 + idx * 36
        width = max(16, int(512 * (pct / 100.0)))
        color = bar_colors[idx % len(bar_colors)]
        safe_lang = lang.replace("&", "&amp;")
        lang_rows.append(
            f'    <text x="0" y="{y_text}" fill="#f4ecd8">{safe_lang}</text>\n'
            f'    <text x="512" y="{y_text}" text-anchor="end" fill="#f5d061">{pct:.1f}%</text>\n'
            f'    <rect x="0" y="{y_bar}" width="512" height="8" rx="4" fill="#1e1416"/>\n'
            f'    <rect x="0" y="{y_bar}" width="{width}" height="8" rx="4" fill="{color}"/>'
        )
    langs_block = "\n".join(lang_rows)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 240" width="100%" role="img" aria-label="Royal Ledger - GitHub Statistics">
  <defs>
    <linearGradient id="ledgerBg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#0b090a"/>
      <stop offset="50%" stop-color="#140a0e"/>
      <stop offset="100%" stop-color="#0b090a"/>
    </linearGradient>
    <linearGradient id="ledgerGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8b6516"/>
      <stop offset="50%" stop-color="#f5d061"/>
      <stop offset="100%" stop-color="#8b6516"/>
    </linearGradient>
  </defs>

  <rect width="1200" height="240" rx="12" fill="url(#ledgerBg)"/>
  <rect x="10" y="10" width="1180" height="220" rx="8" fill="none" stroke="url(#ledgerGold)" stroke-width="1.6"/>
  <rect x="16" y="16" width="1168" height="208" rx="6" fill="none" stroke="#7f1d1d" stroke-width="1"/>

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
</svg>
"""


def render_streak_svg(contributions: int, current_streak: int, longest_streak: int) -> str:
    """Render images/streak.svg with Renaissance Obsidian-Gold styling."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 150" width="100%" role="img" aria-label="Royal Streak Chronicle">
  <defs>
    <linearGradient id="streakBg" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0b090a"/>
      <stop offset="50%" stop-color="#1a0a0e"/>
      <stop offset="100%" stop-color="#0b090a"/>
    </linearGradient>
    <linearGradient id="streakGold" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#8b6516"/>
      <stop offset="50%" stop-color="#f5d061"/>
      <stop offset="100%" stop-color="#8b6516"/>
    </linearGradient>
  </defs>

  <rect width="1200" height="150" rx="12" fill="url(#streakBg)"/>
  <rect x="10" y="10" width="1180" height="130" rx="8" fill="none" stroke="url(#streakGold)" stroke-width="1.6"/>
  <rect x="16" y="16" width="1168" height="118" rx="6" fill="none" stroke="#7f1d1d" stroke-width="1"/>

  <line x1="400" y1="28" x2="400" y2="122" stroke="#7f1d1d" stroke-width="1.2"/>
  <line x1="800" y1="28" x2="800" y2="122" stroke="#7f1d1d" stroke-width="1.2"/>

  <text x="200" y="64" text-anchor="middle" font-family="Georgia, serif" font-size="36" font-weight="bold" fill="#f5d061">{contributions}</text>
  <text x="200" y="94" text-anchor="middle" font-family="Georgia, serif" font-size="13" letter-spacing="2" fill="#f4ecd8">TOTAL CONTRIBUTIONS</text>
  <text x="200" y="114" text-anchor="middle" font-family="Georgia, serif" font-size="11" fill="#c5a059">Last 365 Days</text>

  <circle cx="600" cy="56" r="32" fill="#2a0a10" stroke="#f5d061" stroke-width="2"/>
  <text x="600" y="65" text-anchor="middle" font-family="Georgia, serif" font-size="24" font-weight="bold" fill="#f5d061">{current_streak}</text>
  <text x="600" y="104" text-anchor="middle" font-family="Georgia, serif" font-size="13" letter-spacing="2" fill="#f5d061">CURRENT STREAK</text>
  <text x="600" y="122" text-anchor="middle" font-family="Georgia, serif" font-size="11" fill="#c5a059">Days Unbroken</text>

  <text x="1000" y="64" text-anchor="middle" font-family="Georgia, serif" font-size="36" font-weight="bold" fill="#f5d061">{longest_streak}</text>
  <text x="1000" y="94" text-anchor="middle" font-family="Georgia, serif" font-size="13" letter-spacing="2" fill="#f4ecd8">LONGEST STREAK</text>
  <text x="1000" y="114" text-anchor="middle" font-family="Georgia, serif" font-size="11" fill="#c5a059">Days Record</text>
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
