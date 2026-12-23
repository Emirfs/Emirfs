"""Render assets/ai-usage.svg: AI token usage by harness, model vendor and week.

The only source is the public Tokscale API. The local machine keeps it complete and current:

* `%APPDATA%/tokscale/settings.json` → `scanner.extraScanPaths.omp` lists every Oh My Pi profile's
  sessions (`~/.omp/profiles/*/agent/sessions`) and the session backup of retired profiles;
  Tokscale on its own reads only `~/.omp/agent/sessions`.
* `tokscale autosubmit` submits every 3 hours. Submitted day totals never decrease, so usage from
  logs deleted later stays counted.

Usage:
  python .github/scripts/ai_usage_card.py   # CI: re-render from the API
"""

from __future__ import annotations

import json
import urllib.request
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from xml.sax.saxutils import escape

USER = "Emirfs"
API = f"https://tokscale.ai/api/users/{USER}"
REPO = Path(__file__).resolve().parents[2]
CARD = REPO / "assets" / "ai-usage.svg"

# vendor -> (title, subtitle, colour); order is the fallback sort order
VENDORS = {
    "anthropic": ("Claude", "Anthropic", "#D97757"),
    "openai": ("GPT · Codex", "OpenAI", "#10A37F"),
    "google": ("Gemini", "Google", "#4E8CF7"),
    "deepseek": ("DeepSeek", "DeepSeek", "#6C8CFF"),
    "local": ("Local models", "Ollama", "#A78BFA"),
    "other": ("Other", "", "#8B96A8"),
}
HARNESSES = {
    "claude": "Claude Code",
    "codex": "Codex CLI",
    "gemini": "Gemini CLI",
    "antigravity-cli": "Antigravity CLI",
    "opencode": "OpenCode",
    "pi": "Pi",
    "omp": "Oh My Pi",
    "hermes": "Hermes Agent",
    "antigravity-extension": "Antigravity",
}


def vendor_of(model: str) -> str:
    m = model.lower().split("/")[-1]
    if m.startswith("claude"):
        return "anthropic"
    if m.startswith(("gpt", "codex", "o1", "o3", "o4")):
        return "openai"
    if m.startswith("gemini"):
        return "google"
    if m.startswith("deepseek"):
        return "deepseek"
    if ":" in m or m.startswith(("qwen", "llama", "mistral", "phi")):
        return "local"
    return "other"


def row(day: str, client: str, model: str, tokens: dict, cost: float, messages: int) -> dict:
    return {
        "date": day,
        "client": client,
        "model": model,
        "tokens": int(sum(tokens.get(k, 0) or 0 for k in ("input", "output", "cacheRead", "cacheWrite"))),
        "cost": round(float(cost or 0), 6),
        "messages": int(messages or 0),
    }


def parse(data: dict) -> tuple[list[dict], str]:
    rows = []
    for day in data["contributions"]:
        for entry in day["clients"]:
            for model, m in entry["models"].items():
                rows.append(row(day["date"], entry["client"], model, m, m.get("cost"), m.get("messages")))
    return rows, data["dateRange"]["end"]


def fetch_server() -> tuple[list[dict], str]:
    req = urllib.request.Request(API, headers={"User-Agent": f"{USER}-profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return parse(json.load(resp))


# ---------------------------------------------------------------- render

def human(n: float) -> str:
    for unit, size in (("B", 1e9), ("M", 1e6), ("K", 1e3)):
        if n >= size:
            return f"{n / size:.2f}{unit}"
    return str(int(n))


def money(n: float) -> str:
    return f"${n / 1000:.2f}K" if n >= 1000 else f"${n:.0f}"


def summarise(rows: list[dict]) -> list[dict]:
    groups: dict[str, dict] = defaultdict(lambda: {"tokens": 0, "cost": 0.0, "via": defaultdict(int)})
    for r in rows:
        g = groups[vendor_of(r["model"])]
        g["tokens"] += r["tokens"]
        g["cost"] += r["cost"]
        g["via"][r["client"]] += r["tokens"]
    out = [{"vendor": v, **g} for v, g in groups.items() if g["tokens"] > 0]
    out.sort(key=lambda g: g["tokens"], reverse=True)
    return out


def flows(rows: list[dict]) -> dict[tuple[str, str], int]:
    """Tokens per (harness, vendor)."""
    out: dict[tuple[str, str], int] = defaultdict(int)
    for r in rows:
        out[r["client"], vendor_of(r["model"])] += r["tokens"]
    return dict(out)


def weekly(rows: list[dict]) -> list[tuple[date, dict[str, int]]]:
    """Tokens per vendor for each week (Monday first), empty weeks included, last 52 at most."""
    weeks: dict[date, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    for r in rows:
        day = date.fromisoformat(r["date"])
        weeks[day - timedelta(days=day.weekday())][vendor_of(r["model"])] += r["tokens"]
    monday, last = min(weeks), max(weeks)
    out = []
    while monday <= last:
        out.append((monday, dict(weeks.get(monday, {}))))
        monday += timedelta(days=7)
    return out[-52:]


def day_label(d: date) -> str:
    return f"{d.day} {d:%b}"


WIDTH, PAD = 860, 32
STYLE = """<style>
text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;font-size:13px;fill:#8397AF}
.d{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:56px;font-weight:700;fill:#96D7FF}
.k{font-size:21px;font-weight:700;fill:#E6F1FC}
.n{font-size:14px;font-weight:600;fill:#E6F1FC}
.roll{animation:roll 2.4s cubic-bezier(.16,.84,.24,1) backwards}
.lane{stroke-dasharray:5 55;stroke-linecap:round;animation:lane linear infinite}
.week{transform-box:fill-box;transform-origin:50% 100%;animation:week .9s cubic-bezier(.2,.8,.2,1) backwards}
.now{animation:now 1.8s ease-in-out infinite}
.scan{animation:scan 7s linear infinite}
@keyframes roll{from{transform:translateY(0)}}
@keyframes lane{to{stroke-dashoffset:-60}}
@keyframes week{from{transform:scaleY(0)}}
@keyframes now{50%{opacity:.45}}
@keyframes scan{from{transform:translateX(-120px)}to{transform:translateX(860px)}}
@media (prefers-reduced-motion:reduce){.roll,.lane,.week,.now,.scan{animation:none}}
</style>"""


def odometer(total: int) -> list[str]:
    """The full count; every digit rolls through one whole turn before it stops."""
    cell_w, cell_h, top = 35, 66, 24
    strip = "".join(f'<text class="d" x="{cell_w / 2}" y="{i * cell_h + 52}" text-anchor="middle">{i % 10}</text>'
                    for i in range(20))
    out = [f'<defs><g id="digits">{strip}</g></defs>']
    x = PAD - 2
    for i, ch in enumerate(f"{total:,}"):
        if ch == ",":
            out.append(f'<text class="d" x="{x + 6}" y="{top + 52}" text-anchor="middle">,</text>')
            x += 13
            continue
        out.append(
            f'<svg x="{x}" y="{top}" width="{cell_w}" height="{cell_h}"><g class="roll" '
            f'style="transform:translateY(-{(10 + int(ch)) * cell_h}px);animation-delay:{i * 0.09:.2f}s">'
            '<use href="#digits"/></g></svg>'
        )
        x += cell_w
    return out


def flow_diagram(rows: list[dict], groups: list[dict], total: int, top: int) -> tuple[list[str], int]:
    """Harnesses on the left, model vendors on the right, one stream per pair. Returns the SVG and its bottom."""
    scale, left_x, right_x = 150 / total, 206, 612
    vendors = [g["vendor"] for g in groups]
    by_client: dict[str, int] = defaultdict(int)
    for r in rows:
        by_client[r["client"]] += r["tokens"]
    ranked = sorted(by_client, key=by_client.get, reverse=True)
    named = ranked[:5]
    links: dict[tuple[str, str], int] = defaultdict(int)
    for (client, vendor), tokens in flows(rows).items():
        if vendor in vendors:
            links[client if client in named else "other", vendor] += tokens
    clients = named + (["other"] if len(ranked) > len(named) else [])

    def stack(keys: list[str], size: dict[str, float], label_h: int, height: float) -> dict[str, float]:
        slots = [max(size[k], label_h) for k in keys]
        gap = (height - sum(slots)) / max(1, len(keys) - 1) if len(keys) > 1 else 0
        y, tops = float(top), {}
        for k, slot in zip(keys, slots):
            tops[k] = y + (slot - size[k]) / 2
            y += slot + gap
        return tops

    width = {pair: max(1.5, t * scale) for pair, t in links.items()}
    size_l = {c: sum(w for (k, _), w in width.items() if k == c) for c in clients}
    size_r = {v: sum(w for (_, k), w in width.items() if k == v) for v in vendors}
    clients = [c for c in clients if size_l[c]]
    height = max(sum(max(size_l[c], 22) + 8 for c in clients), sum(max(size_r[v], 38) + 8 for v in vendors)) - 8
    y_l, y_r = stack(clients, size_l, 22, height), stack(vendors, size_r, 38, height)

    streams, lanes, nodes = [], [], []
    at_l, at_r = dict(y_l), dict(y_r)
    mid = (left_x + right_x) / 2
    for client in clients:
        for vendor in vendors:
            w = width.get((client, vendor))
            if not w:
                continue
            colour, y0, y1 = VENDORS[vendor][2], at_l[client], at_r[vendor]
            at_l[client] += w
            at_r[vendor] += w

            def curve(offset: float) -> str:
                a, b = y0 + offset, y1 + offset
                return f"M{left_x} {a:.1f}C{mid} {a:.1f} {mid} {b:.1f} {right_x} {b:.1f}"

            streams.append(f'<path d="{curve(w / 2)}" stroke="{colour}" stroke-width="{w:.1f}"/>')
            count = max(1, int(w // 8))
            for i in range(count):
                n = len(lanes)
                lanes.append(
                    f'<path class="lane" d="{curve(w * (i + 0.5) / count)}" stroke="{colour}" '
                    f'style="animation-duration:{1.5 + n * 7 % 10 / 10:.1f}s;animation-delay:-{n * 13 % 17 / 10:.1f}s"/>'
                )
    for client in clients:
        y, h = y_l[client], size_l[client]
        tokens = sum(t for (c, _), t in links.items() if c == client)
        nodes += [
            f'<rect x="{left_x - 6}" y="{y:.1f}" width="6" height="{h:.1f}" rx="2" fill="#C9D9EA"/>',
            f'<text x="{PAD}" y="{y + h / 2 + 5:.1f}" class="n">{escape(HARNESSES.get(client, client.capitalize()))}</text>',
            f'<text x="{left_x - 16}" y="{y + h / 2 + 5:.1f}" text-anchor="end">{human(tokens)}</text>',
        ]
    for g in groups:
        title, _, colour = VENDORS[g["vendor"]]
        y, h = y_r[g["vendor"]], size_r[g["vendor"]]
        nodes += [
            f'<rect x="{right_x}" y="{y:.1f}" width="6" height="{h:.1f}" rx="2" fill="{colour}"/>',
            f'<text x="{right_x + 18}" y="{y + h / 2 - 3:.1f}" class="n">{escape(title)}</text>',
            f'<text x="{right_x + 18}" y="{y + h / 2 + 15:.1f}">{human(g["tokens"])} · '
            f'{100 * g["tokens"] / total:.1f}% · {money(g["cost"])}</text>',
        ]
    out = [f'<g fill="none" stroke-opacity=".28">{"".join(streams)}</g>',
           f'<g fill="none" stroke-width="2">{"".join(lanes)}</g>', *nodes]
    return out, round(top + height)


def week_chart(rows: list[dict], vendors: list[str], top: int) -> tuple[list[str], int]:
    """Stacked weekly bars. Returns the SVG and its bottom."""
    weeks, height, base = weekly(rows), 104, top + 118
    peak = max(sum(w.values()) for _, w in weeks)
    step = (WIDTH - 2 * PAD) / max(len(weeks), 12)
    by_day: dict[str, int] = defaultdict(int)
    for r in rows:
        by_day[r["date"]] += r["tokens"]
    best = max(by_day, key=by_day.get)
    out = [
        f'<text x="{PAD}" y="{top + 4}" class="n">Tokens per week</text>',
        f'<text x="{PAD}" y="{top + 23}">Biggest day: {day_label(date.fromisoformat(best))}, {human(by_day[best])}</text>',
        f'<line x1="{PAD}" x2="{WIDTH - PAD}" y1="{base + .5}" y2="{base + .5}" stroke="#1E2A3A"/>',
    ]
    month = None
    for i, (monday, tokens) in enumerate(weeks):
        x, y, bars = PAD + i * step, float(base), []
        for vendor in vendors:
            h = height * tokens.get(vendor, 0) / peak
            if h >= 0.2:
                y -= h
                bars.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{step - 3:.1f}" height="{h:.1f}" '
                            f'fill="{VENDORS[vendor][2]}"/>')
        if bars:
            inner = "".join(bars)
            if i == len(weeks) - 1:
                inner = f'<g class="now">{inner}</g>'
            out.append(f'<g class="week" style="animation-delay:{0.3 + i * 0.035:.2f}s">{inner}</g>')
        if monday.month != month and (month is not None or monday.day <= 21):
            out.append(f'<text x="{x:.1f}" y="{base + 19}">{monday:%b}</text>')
        month = monday.month
    out += [
        '<defs><linearGradient id="beam"><stop offset="0" stop-color="#96D7FF" stop-opacity="0"/>'
        '<stop offset="1" stop-color="#96D7FF" stop-opacity=".14"/></linearGradient></defs>',
        f'<rect class="scan" x="0" y="{base - height}" width="110" height="{height}" fill="url(#beam)"/>',
    ]
    return out, base + 19


def render(rows: list[dict], server_end: str) -> str:
    groups = summarise(rows)
    total = sum(g["tokens"] for g in groups)
    cost = sum(g["cost"] for g in groups)
    groups = [g for g in groups if g["tokens"] >= total * 0.001]  # hide vendors under 0.1%
    dates = {r["date"] for r in rows}
    since = date.fromisoformat(min(dates))
    until = date.fromisoformat(server_end)

    diagram, bottom = flow_diagram(rows, groups, total, 156)
    chart, bottom = week_chart(rows, [g["vendor"] for g in groups], bottom + 48)
    height = bottom + 50
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height}" '
        f'viewBox="0 0 {WIDTH} {height}" role="img" aria-label="{human(total)} AI tokens by harness, model vendor and week">',
        STYLE,
        f'<clipPath id="card"><rect width="{WIDTH}" height="{height}" rx="14"/></clipPath>',
        '<g clip-path="url(#card)">',
        f'<rect width="{WIDTH}" height="{height}" fill="#080E18"/>',
        *odometer(total),
        f'<text x="{PAD}" y="114">tokens through my coding agents, {day_label(since)} {since.year} to '
        f'{day_label(until)} {until.year}</text>',
    ]
    kpis = [
        (money(cost), "at list price"),
        (f'{sum(r["messages"] for r in rows):,}', "responses"),
        (str(len(dates)), "active days"),
    ]
    for (value, label), x in zip(kpis, (548, 652, 756)):
        out.append(f'<text x="{x}" y="66" class="k">{escape(value)}</text><text x="{x}" y="86">{label}</text>')
    out += diagram + chart
    out += [
        f'<text x="{PAD}" y="{height - 18}">Tokens include cache reads. '
        "Cost is the list-price equivalent, not the amount billed.</text>",
        "</g>",
        f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="{height - 1}" rx="13.5" fill="none" stroke="#1E2A3A"/>',
        "</svg>",
    ]
    return "\n".join(out) + "\n"


def main() -> int:
    rows, server_end = fetch_server()
    rows = [r for r in rows if r["tokens"] > 0]
    CARD.parent.mkdir(parents=True, exist_ok=True)
    CARD.write_text(render(rows, server_end), encoding="utf-8")
    for g in summarise(rows):
        print(f'{g["vendor"]:<10}{human(g["tokens"]):>10}{money(g["cost"]):>10}  '
              + ", ".join(f"{HARNESSES.get(c, c)}={human(t)}" for c, t in g["via"].items()))
    print(f"total {human(sum(r['tokens'] for r in rows))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
