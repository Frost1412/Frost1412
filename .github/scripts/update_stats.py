"""Keep the live pictures of the profile in step with GitHub.

The contribution calendar and the election ranking are drawn from the GraphQL API, two quest cards from
their newest project pictures. Everything the current images were drawn from is written down in live.json,
so an image is drawn again only when its source has changed.
"""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

USERNAME = os.environ.get("GITHUB_REPOSITORY_OWNER", "Frost1412")
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
REDRAW = os.environ.get("REDRAW") == "true"
HOME = ZoneInfo("Europe/Rome")
ROOT = Path(__file__).resolve().parents[2]
SCENES = ROOT / "preview" / "source" / "mf"
LIVE = SCENES / "live.json"
BANNER_URL = "https://raw.githubusercontent.com/Frost1412/Re.Rinascita/main/assets/readme/banner.jpg"
BANNER = SCENES / "src" / "rinascita.jpg"
LEGACY = ROOT / "images" / "legacy-preview.jpg"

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


def compute_streaks(days: dict[str, int], today: str) -> tuple[int, int]:
    """Return (current_streak, longest_streak). A day that is not over yet does not break a streak."""
    longest = running = current = 0
    for date, count in sorted(days.items()):
        if date > today:
            break
        running = running + 1 if count else 0
        longest = max(longest, running)
        if count or date != today:
            current = running
    return current, longest


def summarise(user: dict) -> dict:
    """The numbers the calendar and the ranking are drawn from."""
    today = datetime.now(HOME).date().isoformat()
    calendar = user["contributionsCollection"]["contributionCalendar"]
    days = {day["date"]: day["contributionCount"] for week in calendar["weeks"] for day in week["contributionDays"]}
    current, longest = compute_streaks(days, today)

    repos = user["repositories"]
    sizes: dict[str, int] = {}
    for node in repos["nodes"]:
        for edge in node["languages"]["edges"]:
            name = edge["node"]["name"]
            sizes[name] = sizes.get(name, 0) + edge["size"]
    total = sum(sizes.values()) or 1
    top = sorted(sizes.items(), key=lambda item: item[1], reverse=True)[:4]

    return {
        "today": today,
        "repositories": repos["totalCount"],
        "stars": sum(node["stargazerCount"] for node in repos["nodes"]),
        "followers": user["followers"]["totalCount"],
        "contributions": calendar["totalContributions"],
        "streak": current,
        "longest_streak": longest,
        "languages": [[name, round(size * 100 / total, 1)] for name, size in top],
        "days": {date: count for date, count in sorted(days.items()) if count},
    }


def fetch_banner() -> None:
    """Store the newest Re.Rinascita banner; without a connection the one in the repository stays."""
    request = urllib.request.Request(BANNER_URL, headers={"User-Agent": f"{USERNAME}-profile-updater"})
    try:
        with urllib.request.urlopen(request, timeout=25) as response:
            BANNER.write_bytes(response.read())
    except OSError as error:
        print(f"Banner not reachable, keeping the current one: {error}")


def draw(script: str, *scenes: str) -> None:
    subprocess.run([sys.executable, script, *scenes], cwd=SCENES, check=True)


def main() -> None:
    old = json.loads(LIVE.read_text(encoding="utf-8")) if LIVE.exists() and not REDRAW else {}
    fetch_banner()
    pictures = {path.stem: hashlib.sha256(path.read_bytes()).hexdigest() for path in (BANNER, LEGACY)}
    new = {**summarise(fetch_github_stats()), "pictures": pictures}
    if new == old:
        print("Nothing has changed since the last run.")
        return

    LIVE.write_text(json.dumps(new, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    if {**new, "pictures": None} != {**old, "pictures": None}:
        draw("cal.py", "calendar", "stats")
    for path, scene in ((BANNER, "0"), (LEGACY, "1")):
        if pictures[path.stem] != old.get("pictures", {}).get(path.stem):
            draw("quests.py", scene)


if __name__ == "__main__":
    main()
