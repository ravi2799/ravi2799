"""Draw the contribution chart from the public GitHub contribution calendar."""
import re, sys, urllib.request
from datetime import date
from pathlib import Path

USER = "ravi2799"
OUT = Path(__file__).resolve().parent.parent / "assets"
THEMES = {
    "dark": dict(bg="#081426", fg="#EEF3FA", mut="#98ABC7", c=["#14284A", "#1B5E6B", "#249C95", "#39D1C1", "#FF6F4E"]),
    "light": dict(bg="#F3F6FB", fg="#081426", mut="#4A5F80", c=["#DDE5F0", "#A5DAD4", "#4FB5AB", "#0B7F74", "#C93F1D"]),
}


def parse(html):
    tips = {}
    for m in re.finditer(r"<tool-tip\b([^>]*)>\s*(No|[\d,]+) contributions?", html):
        ref = re.search(r'\bfor="([^"]+)"', m[1])
        if ref:
            tips[ref[1]] = 0 if m[2] == "No" else int(m[2].replace(",", ""))
    days = {}
    for m in re.finditer(r"<td\b[^>]*>", html):
        d = re.search(r'data-date="([\d-]+)"', m[0])
        i = re.search(r'\bid="([^"]+)"', m[0])
        if d and i and i[1] in tips:
            days[date.fromisoformat(d[1])] = tips[i[1]]
    return days


def level(n):
    return sum(n >= t for t in (1, 3, 6, 10))


def draw(days, t):
    first = min(days)
    sunday = first.toordinal() - (first.weekday() + 1) % 7
    total = sum(days.values())
    font = '-apple-system,BlinkMacSystemFont,\'Segoe UI\',Helvetica,Arial,sans-serif'
    cells, months, last_x = [], [], -99
    for d, n in sorted(days.items()):
        col, row = divmod(d.toordinal() - sunday, 7)
        x, y = 44 + col * 21, 128 + row * 21
        cells.append(f'<rect x="{x}" y="{y}" width="17" height="17" rx="4" fill="{t["c"][level(n)]}"/>')
        if d.day == 1 and x - last_x > 60 and x < 1120:
            months.append(f'<text x="{x}" y="112" font-size="22" fill="{t["mut"]}">{d:%b}</text>')
            last_x = x
    key = "".join(f'<rect x="{986 + i * 24}" y="43" width="19" height="19" rx="4" fill="{c}"/>' for i, c in enumerate(t["c"]))
    label = f"{total:,} contributions in the last year"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 304" role="img" aria-label="{label}" font-family="{font}">'
            f'<rect width="1200" height="304" rx="16" fill="{t["bg"]}"/>'
            f'<text x="44" y="64" font-size="32" font-weight="700" fill="{t["fg"]}">{label}</text>'
            f'<text x="974" y="60" font-size="22" text-anchor="end" fill="{t["mut"]}">Less</text>{key}'
            f'<text x="1112" y="60" font-size="22" fill="{t["mut"]}">More</text>'
            f'{"".join(months)}{"".join(cells)}</svg>\n')


def main():
    req = urllib.request.Request(f"https://github.com/users/{USER}/contributions", headers={"User-Agent": "profile-chart"})
    with urllib.request.urlopen(req, timeout=30) as r:
        days = parse(r.read().decode())
    if len(days) < 360:
        sys.exit(f"Only {len(days)} days found; keeping the previous chart.")
    save(days)


def save(days):
    for name, t in THEMES.items():
        (OUT / f"contributions-{name}.svg").write_text(draw(days, t))


if __name__ == "__main__":
    main()
