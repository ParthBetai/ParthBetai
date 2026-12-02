"""Fetches your public GitHub contribution calendar and saves data/contributions.json.

No token needed: it reads the same HTML fragment your profile page uses,
https://github.com/users/<username>/contributions

Run:  python scripts/fetch_contributions.py
      (optional) python scripts/fetch_contributions.py --html saved.html   # parse a saved copy instead
"""
import datetime as dt, json, os, re, sys
from collections import OrderedDict

import requests
from bs4 import BeautifulSoup

USERNAME = os.environ.get("GH_USER", "ParthBetai")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "data", "contributions.json")
URL = f"https://github.com/users/{USERNAME}/contributions"


def get_html():
    if "--html" in sys.argv:
        return open(sys.argv[sys.argv.index("--html") + 1], encoding="utf-8").read()
    r = requests.get(URL, timeout=30, headers={
        "User-Agent": "Mozilla/5.0 (profile-readme contribution fetcher)",
        "Accept": "text/html",
    })
    r.raise_for_status()
    return r.text


def parse(html):
    soup = BeautifulSoup(html, "html.parser")
    tips = {t.get("for"): t.get_text(" ", strip=True) for t in soup.select("tool-tip[for]")}
    days = []
    for td in soup.select("td.ContributionCalendar-day[data-date]"):
        text = tips.get(td.get("id"), "")
        m = re.match(r"([\d,]+)\s+contribution", text)
        days.append({
            "date": td["data-date"],
            "count": int(m.group(1).replace(",", "")) if m else 0,
            "level": int(td.get("data-level", 0)),
        })
    if not days:
        raise SystemExit("No contribution cells found - GitHub may have changed the page layout.")
    days.sort(key=lambda d: d["date"])

    h2 = soup.find("h2")
    m = re.search(r"([\d,]+)\s+contribution", h2.get_text(" ", strip=True) if h2 else "")
    total = int(m.group(1).replace(",", "")) if m else sum(d["count"] for d in days)
    return days, total


def stats(days):
    longest = run = 0
    for d in days:
        run = run + 1 if d["count"] else 0
        longest = max(longest, run)

    # current streak: counts back from the latest day (today may still be empty)
    current, i = 0, len(days) - 1
    if i >= 0 and days[i]["count"] == 0:
        i -= 1
    while i >= 0 and days[i]["count"]:
        current += 1
        i -= 1

    best = max(days, key=lambda d: d["count"])
    months = OrderedDict()
    for d in days:
        months[d["date"][:7]] = months.get(d["date"][:7], 0) + d["count"]
    return {
        "active_days": sum(1 for d in days if d["count"]),
        "current_streak": current,
        "longest_streak": longest,
        "best_day": {"date": best["date"], "count": best["count"]},
        "monthly": months,
    }


def main():
    days, total = parse(get_html())
    data = {
        "username": USERNAME,
        "fetched_at": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "range": {"from": days[0]["date"], "to": days[-1]["date"]},
        "total": total,
        **stats(days),
        "days": days,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    print(f"Saved {os.path.abspath(OUT)}: {len(days)} days, {total} contributions, "
          f"{data['active_days']} active days, longest streak {data['longest_streak']}")


if __name__ == "__main__":
    main()
