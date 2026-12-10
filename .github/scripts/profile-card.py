#!/usr/bin/env python3
"""Render assets/stats-{light,dark}.svg: headline numbers plus commits by hour. Needs gh and GH_TOKEN."""
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta, timezone

THEMES = {
    "light": dict(bg="#ffffff", bd="#d0d7de", fg="#1f2328", mu="#59636e", ln="#c8d1da", red="#cf222e"),
    "dark": dict(bg="#0d1117", bd="#30363d", fg="#e6edf3", mu="#9198a1", ln="#3d444d", red="#f85149"),
}
SANS = '-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif'
MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
# The card is public: every search pins is:public, because a user token would also match private repos.
MAX_PAGES = 5  # search/commits trips GitHub's secondary rate limit if paged fast


def gh(*args):
    return json.loads(subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout)


def search_count(q):
    return int(gh("api", "-X", "GET", "search/issues", "-f", f"q={q}", "-f", "per_page=100")["total_count"])


def fetch(user):
    cal = gh("api", "graphql", "-f", "query=query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions}}}}",
             "-f", f"u={user}")["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]
    upstream = gh("api", "-X", "GET", "search/issues", "-f", f"q=author:{user} type:pr is:merged is:public -user:{user}", "-f", "per_page=100")
    dates = []
    for page in range(1, MAX_PAGES + 1):
        items = gh("api", "-X", "GET", "search/commits", "-f", f"q=author:{user} is:public", "-f", "sort=author-date", "-f", "order=desc",
                   "-f", "per_page=100", "-f", f"page={page}")["items"]
        dates += [i["commit"]["author"]["date"] for i in items]
        if len(items) < 100:
            break
        time.sleep(3)
    return dict(
        contributions=int(cal),
        merged_prs=search_count(f"author:{user} type:pr is:merged is:public"),
        upstream_prs=int(upstream["total_count"]),
        upstream_repos=len({i["repository_url"] for i in upstream["items"]}),
    ), dates


def hours_histogram(dates, offset):
    tz = timezone(offset)
    hist = [0] * 24
    for d in dates:
        hist[datetime.fromisoformat(d.replace("Z", "+00:00")).astimezone(tz).hour] += 1
    return hist


# wide: numbers left, chart right. narrow: numbers above chart, so phones keep readable text.
LAYOUTS = {
    "wide": dict(W=1200, H=240, nx=48, ndx=190, ny=122, ly=(152, 172), nf=40, mf=15, hy=58, x0=700, cy=58, bw=18, base=170, bh=100),
    "narrow": dict(W=480, H=380, nx=32, ndx=150, ny=110, ly=(136, 154), nf=34, mf=14, hy=50, x0=32, cy=212, bw=17, base=318, bh=80),
}


def render(stats, hist, c, tz_label, layout="wide"):
    for k in ("contributions", "merged_prs", "upstream_prs", "upstream_repos"):
        if not isinstance(stats.get(k), int) or stats[k] < 0:
            raise ValueError(f"missing or invalid stat: {k}")
    if sum(hist) == 0:
        raise ValueError("no commit timestamps")
    L = LAYOUTS[layout]
    cols = [
        (f'{stats["contributions"]:,}', "contributions,", "last 12 months"),
        (f'{stats["merged_prs"]:,}', "pull requests", "merged"),
        (f'{stats["upstream_prs"]:,}', "merged upstream,", f'{stats["upstream_repos"]} projects'),
    ]
    nums = "".join(
        f'<text x="{L["nx"] + i * L["ndx"]}" y="{L["ny"]}" class="n">{n}</text>'
        f'<text x="{L["nx"] + 2 + i * L["ndx"]}" y="{L["ly"][0]}" class="m">{a}</text>'
        f'<text x="{L["nx"] + 2 + i * L["ndx"]}" y="{L["ly"][1]}" class="m">{b}</text>'
        for i, (n, a, b) in enumerate(cols))
    peak, top = hist.index(max(hist)), max(hist)
    x0, w, base, h = L["x0"], L["bw"], L["base"], L["bh"]
    bars = "".join(
        f'<rect x="{x0 + i * w}" y="{base - max(2, round(v / top * h))}" width="{w - 5}" height="{max(2, round(v / top * h))}" rx="2" '
        f'fill="{c["red"] if i == peak else c["ln"]}"/>' for i, v in enumerate(hist))
    ticks = "".join(f'<text x="{x0 + i * w + (w - 5) / 2}" y="{base + 22}" class="m" text-anchor="middle">{i:02d}</text>' for i in (0, 6, 12, 18))
    W, H = L["W"], L["H"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="{stats["contributions"]:,} contributions in the last 12 months, {stats["merged_prs"]:,} merged pull requests, {stats["upstream_prs"]} merged upstream across {stats["upstream_repos"]} projects. Most commits land around {peak:02d}:00 {tz_label}.">
<style>.n{{font:700 {L["nf"]}px {SANS};fill:{c["fg"]}}}.m{{font:400 {L["mf"]}px {MONO};fill:{c["mu"]}}}.p{{font:700 {L["mf"]}px {MONO};fill:{c["red"]}}}</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{c["bg"]}" stroke="{c["bd"]}" stroke-width="2"/>
<text x="{L["nx"] + 2}" y="{L["hy"]}" class="m">by the numbers</text>
{nums}
<text x="{x0}" y="{L["cy"]}" class="m">commits by hour, {tz_label}</text>
<text x="{x0 + 24 * w - 5}" y="{L["cy"]}" class="p" text-anchor="end">peak {peak:02d}:00</text>
{bars}{ticks}
</svg>
'''


def write_atomic(path, text):
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(path) or ".", suffix=".tmp")
    with os.fdopen(fd, "w") as f:
        f.write(text)
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)


def main():
    user = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "assets"
    stats, dates = fetch(user)
    hist = hours_histogram(dates, timedelta(hours=5, minutes=30))  # IST has no DST
    svgs = {  # render all before writing any
        f"stats-{n}{'' if lay == 'wide' else '-narrow'}.svg": render(stats, hist, c, "IST", lay)
        for n, c in THEMES.items() for lay in LAYOUTS}
    for name, s in svgs.items():
        write_atomic(os.path.join(out, name), s)
    print(json.dumps(dict(stats, commits_sampled=len(dates), peak_hour=hist.index(max(hist)))))


if __name__ == "__main__":
    main()
