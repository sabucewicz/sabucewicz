#!/usr/bin/env python3
"""Generate clean @rafaela_dev-inspired dark pro SVG widgets for sabucewicz's GitHub profile."""

from __future__ import annotations

import datetime as dt
import html
import json
import math
import os
import re
import urllib.request
from collections import defaultdict
from pathlib import Path

USERNAME = os.environ.get("GITHUB_USERNAME", "sabucewicz")
TOKEN = os.environ.get("GITHUB_TOKEN", "")

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

MONO_FONT = "'JetBrains Mono', 'Fira Code', 'Cascadia Mono', 'SFMono-Regular', Consolas, monospace"
SANS_FONT = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"

LANG_COLORS: dict[str, str] = {
    "TypeScript": "#3178C6",
    "JavaScript": "#F1E05A",
    "Python": "#3572A5",
    "Dart": "#00B4AB",
    "HTML": "#E34C26",
    "CSS": "#A855F7",
    "Shell": "#22C55E",
    "PowerShell": "#38BDF8",
    "C++": "#F43F5E",
    "CMake": "#FB923C",
}


def http_get(url: str, accept: str = "application/vnd.github+json") -> bytes:
    headers = {"User-Agent": "sabucewicz-profile/3.0", "Accept": accept}
    if TOKEN and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read()


def fetch_github_data() -> dict:
    user = json.loads(http_get(f"https://api.github.com/users/{USERNAME}").decode("utf-8"))
    repos = json.loads(
        http_get(f"https://api.github.com/users/{USERNAME}/repos?per_page=100&sort=updated").decode("utf-8")
    )

    lang_bytes: dict[str, int] = {}
    for repo in repos:
        if repo.get("fork"):
            continue
        try:
            langs = json.loads(http_get(repo["languages_url"]).decode("utf-8"))
            for lang, count in langs.items():
                lang_bytes[lang] = lang_bytes.get(lang, 0) + int(count)
        except Exception:
            pass

    contrib_html = http_get(
        f"https://github.com/users/{USERNAME}/contributions", accept="text/html"
    ).decode("utf-8", errors="replace")

    id_to_date = dict(
        re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="(contribution-day-component-[^"]+)"', contrib_html)
    )
    # Reverse map id -> date
    comp_to_date = {comp_id: d for d, comp_id in id_to_date.items()}
    tip_matches = re.findall(
        r'<tool-tip[^>]*for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)</tool-tip>',
        contrib_html,
    )

    day_counts: dict[str, int] = {d: 0 for d in comp_to_date.values()}
    for comp_id, text in tip_matches:
        d = comp_to_date.get(comp_id)
        if not d:
            continue
        m = re.match(r"(\d+)\s+contribution", text.strip())
        day_counts[d] = int(m.group(1)) if m else 0

    sorted_days = sorted(day_counts.items(), key=lambda x: x[0])
    total_match = re.search(r"([\d,]+)\s+contributions?\s+in the last year", contrib_html)
    total_contribs = total_match.group(1) if total_match else str(sum(day_counts.values()))
    active_days = sum(1 for _, c in sorted_days if c > 0)

    # Compute longest & current streaks
    longest_streak = 0
    longest_range = ("", "")
    cur = 0
    cur_start = ""
    for d, c in sorted_days:
        if c > 0:
            if cur == 0:
                cur_start = d
            cur += 1
            if cur > longest_streak:
                longest_streak = cur
                longest_range = (cur_start, d)
        else:
            cur = 0

    # Current streak up to yesterday/today
    current_streak = 0
    for d, c in reversed(sorted_days):
        if c > 0:
            current_streak += 1
        elif current_streak > 0:
            break
        elif d < sorted_days[-1][0]:
            break

    return {
        "user": user,
        "repos": [r for r in repos if not r.get("fork")],
        "lang_bytes": lang_bytes,
        "days": sorted_days,
        "total_contribs": total_contribs,
        "active_days": active_days,
        "longest_streak": longest_streak,
        "longest_range": longest_range,
        "current_streak": current_streak,
    }


def build_wave_top() -> str:
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="110" viewBox="0 0 900 110" preserveAspectRatio="none" role="img" aria-label="Header Wave">
  <defs>
    <linearGradient id="waveGrad1" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#0F4C5C"/>
      <stop offset="50%" stop-color="#0EA5E9"/>
      <stop offset="100%" stop-color="#10B981"/>
    </linearGradient>
    <linearGradient id="waveGrad2" x1="100%" y1="0%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#0284C7" stop-opacity="0.45"/>
      <stop offset="50%" stop-color="#14B8A6" stop-opacity="0.4"/>
      <stop offset="100%" stop-color="#0EA5E9" stop-opacity="0.5"/>
    </linearGradient>
  </defs>
  <path d="M0,0 L900,0 L900,66 C740,104 560,24 380,68 C210,108 90,46 0,72 Z" fill="url(#waveGrad2)">
    <animate attributeName="d" dur="9s" repeatCount="indefinite" values="
      M0,0 L900,0 L900,66 C740,104 560,24 380,68 C210,108 90,46 0,72 Z;
      M0,0 L900,0 L900,76 C720,30 530,102 360,56 C180,18 80,84 0,58 Z;
      M0,0 L900,0 L900,66 C740,104 560,24 380,68 C210,108 90,46 0,72 Z"/>
  </path>
  <path d="M0,0 L900,0 L900,52 C720,88 540,14 340,54 C170,88 70,32 0,56 Z" fill="url(#waveGrad1)">
    <animate attributeName="d" dur="7s" repeatCount="indefinite" values="
      M0,0 L900,0 L900,52 C720,88 540,14 340,54 C170,88 70,32 0,56 Z;
      M0,0 L900,0 L900,44 C700,18 520,84 320,44 C160,12 60,72 0,46 Z;
      M0,0 L900,0 L900,52 C720,88 540,14 340,54 C170,88 70,32 0,56 Z"/>
  </path>
</svg>
'''


def build_wave_bottom() -> str:
    return '''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="96" viewBox="0 0 900 96" preserveAspectRatio="none" role="img" aria-label="Footer Wave">
  <defs>
    <linearGradient id="bWaveGrad1" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#10B981"/>
      <stop offset="50%" stop-color="#0EA5E9"/>
      <stop offset="100%" stop-color="#0F4C5C"/>
    </linearGradient>
    <linearGradient id="bWaveGrad2" x1="100%" y1="0%" x2="0%" y2="0%">
      <stop offset="0%" stop-color="#0EA5E9" stop-opacity="0.45"/>
      <stop offset="50%" stop-color="#14B8A6" stop-opacity="0.4"/>
      <stop offset="100%" stop-color="#0284C7" stop-opacity="0.5"/>
    </linearGradient>
  </defs>
  <path d="M0,96 L900,96 L900,34 C740,-4 560,72 380,30 C210,-8 90,54 0,28 Z" fill="url(#bWaveGrad2)">
    <animate attributeName="d" dur="9s" repeatCount="indefinite" values="
      M0,96 L900,96 L900,34 C740,-4 560,72 380,30 C210,-8 90,54 0,28 Z;
      M0,96 L900,96 L900,24 C720,66 530,-4 360,40 C180,78 80,14 0,40 Z;
      M0,96 L900,96 L900,34 C740,-4 560,72 380,30 C210,-8 90,54 0,28 Z"/>
  </path>
  <path d="M0,96 L900,96 L900,46 C720,12 540,82 340,42 C170,10 70,64 0,42 Z" fill="url(#bWaveGrad1)">
    <animate attributeName="d" dur="7s" repeatCount="indefinite" values="
      M0,96 L900,96 L900,46 C720,12 540,82 340,42 C170,10 70,64 0,42 Z;
      M0,96 L900,96 L900,54 C700,78 520,14 320,52 C160,84 60,26 0,50 Z;
      M0,96 L900,96 L900,46 C720,12 540,82 340,42 C170,10 70,64 0,42 Z"/>
  </path>
</svg>
'''


def build_typing_header() -> str:
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="114" viewBox="0 0 900 114" role="img" aria-label="Stanisław Abucewicz — Applied CS Student, IT Support and Cybersecurity">
  <defs>
    <style>
      .line1 {{
        animation: fadeInOut 9s ease-in-out infinite;
      }}
      .cursor {{
        animation: blink 1s steps(1) infinite;
      }}
      @keyframes blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0; }}
      }}
    </style>
    <clipPath id="typeSub">
      <rect x="150" y="72" width="600" height="28">
        <animate attributeName="width" values="180;600" dur="1.1s" repeatCount="1" fill="freeze"/>
      </rect>
    </clipPath>
  </defs>

  <text x="450" y="24" text-anchor="middle" font-family="{MONO_FONT}" font-size="12.5" fill="#38BDF8" letter-spacing="1.4">@sabucewicz · Kraków, Poland</text>
  <text x="450" y="60" text-anchor="middle" font-family="{SANS_FONT}" font-size="30" font-weight="700" fill="#F1F5F9" letter-spacing="-0.4">Hi, I'm Stanisław Abucewicz</text>

  <g clip-path="url(#typeSub)">
    <text x="450" y="92" text-anchor="middle" font-family="{MONO_FONT}" font-size="14" fill="#10B981">Applied CS Student · IT Support &amp; Cybersecurity</text>
  </g>
</svg>
'''


def build_dashboard_row1(data: dict) -> str:
    user = data["user"]
    public_repos = user.get("public_repos", len(data["repos"]))
    created_raw = user.get("created_at", "2023-10-21T00:00:00Z")[:10]
    created_label = dt.datetime.strptime(created_raw, "%Y-%m-%d").strftime("%b %Y")

    # Card 1: Stats + Octocat silhouette (x=0..286)
    stats = [
        ("Contributions (1y)", str(data["total_contribs"])),
        ("Active Days", str(data["active_days"])),
        ("Longest Streak", f"{data['longest_streak']}d"),
        ("Public Repos", str(public_repos)),
        ("Joined", created_label),
    ]
    stat_rows = []
    sy = 70
    for label, val in stats:
        stat_rows.append(
            f'<text x="20" y="{sy}" font-family="{SANS_FONT}" font-size="12" fill="#94A3B8">{html.escape(label)}</text>'
            f'<text x="174" y="{sy}" text-anchor="end" font-family="{MONO_FONT}" font-size="12" font-weight="700" fill="#E2E8F0">{html.escape(val)}</text>'
        )
        sy += 23

    # Card 2: Top Languages Donut (x=302..598)
    lang_bytes = data["lang_bytes"]
    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda x: -x[1])[:5]

    legend_rows = []
    ly = 72
    cx, cy_donut, r = 528, 114, 38
    circ = 2 * math.pi * r
    offset = 0.0
    donut_arcs = []

    for lang, count in top_langs:
        pct = count / total_bytes
        color = LANG_COLORS.get(lang, "#38BDF8")
        legend_rows.append(
            f'<rect x="322" y="{ly-9}" width="10" height="10" rx="2.5" fill="{color}"/>'
            f'<text x="339" y="{ly}" font-family="{SANS_FONT}" font-size="12" fill="#CBD5E1">{html.escape(lang)}</text>'
            f'<text x="462" y="{ly}" text-anchor="end" font-family="{MONO_FONT}" font-size="11" fill="#64748B">{pct*100:.1f}%</text>'
        )
        ly += 22
        seg = pct * circ
        gap = 2.0 if seg > 4 else 0.0
        donut_arcs.append(
            f'<circle cx="{cx}" cy="{cy_donut}" r="{r}" fill="none" stroke="{color}" stroke-width="13" '
            f'stroke-dasharray="{max(0.5, seg - gap):.2f} {circ:.2f}" stroke-dashoffset="{-offset:.2f}" '
            f'transform="rotate(-90 {cx} {cy_donut})"/>'
        )
        offset += seg

    # Remainder slice if needed
    rem = max(0.0, circ - offset)
    if rem > 2:
        donut_arcs.append(
            f'<circle cx="{cx}" cy="{cy_donut}" r="{r}" fill="none" stroke="#334155" stroke-width="13" '
            f'stroke-dasharray="{rem:.2f} {circ:.2f}" stroke-dashoffset="{-offset:.2f}" '
            f'transform="rotate(-90 {cx} {cy_donut})"/>'
        )

    # Card 3: Monthly Contributions Bar Chart (x=614..900)
    monthly: dict[str, int] = defaultdict(int)
    for d_str, count in data["days"]:
        monthly[d_str[:7]] += count
    last_12_months = sorted(monthly.items())[-10:]
    max_m = max((v for _, v in last_12_months), default=1) or 1

    bars = []
    bx = 636
    bar_w = 16
    bar_step = 24
    base_y = 156
    max_h = 84
    for ym, count in last_12_months:
        lbl = dt.datetime.strptime(ym, "%Y-%m").strftime("%b")[0]
        h = max(3, int((count / max_m) * max_h)) if count > 0 else 2
        fill = "#14B8A6" if count > 0 else "#1E293B"
        bars.append(
            f'<rect x="{bx}" y="{base_y - h}" width="{bar_w}" height="{h}" rx="2.5" fill="{fill}"/>'
            f'<text x="{bx + bar_w/2}" y="172" text-anchor="middle" font-family="{MONO_FONT}" font-size="10" fill="#64748B">{lbl}</text>'
        )
        bx += bar_step

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="190" viewBox="0 0 900 190" role="img" aria-label="GitHub Stats, Top Languages, and Monthly Activity">
  <defs>
    <linearGradient id="octoGrad" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="100%" stop-color="#10B981"/>
    </linearGradient>
  </defs>

  <!-- Card 1: Stats -->
  <rect x="0.6" y="0.6" width="285" height="188.8" rx="10" fill="#0B1016" stroke="#1E3A5F" stroke-width="1.2"/>
  <text x="20" y="34" font-family="{SANS_FONT}" font-size="14" font-weight="600" fill="#F1F5F9">Stats</text>
  {"".join(stat_rows)}
  <!-- Octocat mark -->
  <g transform="translate(192, 62) scale(3.1)" fill="url(#octoGrad)" opacity="0.88">
    <path fill-rule="evenodd" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/>
  </g>

  <!-- Card 2: Top Languages Donut -->
  <rect x="302" y="0.6" width="296" height="188.8" rx="10" fill="#0B1016" stroke="#1E3A5F" stroke-width="1.2"/>
  <text x="322" y="34" font-family="{SANS_FONT}" font-size="14" font-weight="600" fill="#F1F5F9">Top Languages by Repo</text>
  {"".join(legend_rows)}
  {"".join(donut_arcs)}

  <!-- Card 3: Monthly Contributions -->
  <rect x="614" y="0.6" width="285.4" height="188.8" rx="10" fill="#0B1016" stroke="#1E3A5F" stroke-width="1.2"/>
  <text x="634" y="34" font-family="{SANS_FONT}" font-size="14" font-weight="600" fill="#F1F5F9">Monthly Contributions</text>
  <line x1="634" y1="156" x2="876" y2="156" stroke="#1E293B" stroke-width="1"/>
  {"".join(bars)}
</svg>
'''


def build_dashboard_row2(data: dict) -> str:
    # Left wide card (0..548): Weekly Activity Area Chart
    days = data["days"]
    weekly: list[tuple[str, int]] = []
    for i in range(0, len(days), 7):
        chunk = days[i : i + 7]
        weekly.append((chunk[0][0], sum(c for _, c in chunk)))

    max_w = max((v for _, v in weekly), default=1) or 1
    x0, x1 = 36, 520
    y0, y1 = 148, 66
    pts = []
    n = max(1, len(weekly) - 1)
    for idx, (_, val) in enumerate(weekly):
        px = x0 + (idx / n) * (x1 - x0)
        py = y0 - (val / max_w) * (y0 - y1)
        pts.append((px, py))

    line_d = "M " + " L ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area_d = f"{line_d} L {x1},{y0} L {x0},{y0} Z"

    # Month ticks along x axis
    tick_indices = [0, len(weekly) // 4, len(weekly) // 2, (3 * len(weekly)) // 4, len(weekly) - 1]
    ticks_svg = []
    for ti in tick_indices:
        tx = x0 + (ti / n) * (x1 - x0)
        lbl = dt.datetime.strptime(weekly[ti][0], "%Y-%m-%d").strftime("%d/%m")
        ticks_svg.append(
            f'<text x="{tx:.1f}" y="166" text-anchor="middle" font-family="{MONO_FONT}" font-size="10" fill="#64748B">{lbl}</text>'
        )

    # Right card (564..900): Streak Card
    lr_start, lr_end = data["longest_range"]
    lr_label = ""
    if lr_start and lr_end:
        s_fmt = dt.datetime.strptime(lr_start, "%Y-%m-%d").strftime("%b %d")
        e_fmt = dt.datetime.strptime(lr_end, "%Y-%m-%d").strftime("%b %d")
        lr_label = f"{s_fmt} – {e_fmt}"

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="186" viewBox="0 0 900 186" role="img" aria-label="Contribution Timeline and Streak">
  <defs>
    <linearGradient id="areaFill" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#14B8A6" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#14B8A6" stop-opacity="0.02"/>
    </linearGradient>
  </defs>

  <!-- Left Wide Card: Weekly Contributions Graph -->
  <rect x="0.6" y="0.6" width="548" height="184.8" rx="10" fill="#0B1016" stroke="#1E3A5F" stroke-width="1.2"/>
  <text x="24" y="34" font-family="{SANS_FONT}" font-size="14" font-weight="600" fill="#38BDF8">@{html.escape(USERNAME)}</text>
  <text x="524" y="34" text-anchor="end" font-family="{SANS_FONT}" font-size="11.5" fill="#94A3B8">weekly contributions in the last year</text>
  <line x1="36" y1="{y0}" x2="{x1}" y2="{y0}" stroke="#1E293B" stroke-width="1"/>
  <line x1="36" y1="{(y0+y1)/2:.0f}" x2="{x1}" y2="{(y0+y1)/2:.0f}" stroke="#131C28" stroke-width="1" stroke-dasharray="3 3"/>
  <path d="{area_d}" fill="url(#areaFill)"/>
  <path d="{line_d}" fill="none" stroke="#14B8A6" stroke-width="2" stroke-linejoin="round"/>
  {"".join(ticks_svg)}

  <!-- Right Card: Streak -->
  <rect x="564" y="0.6" width="335.4" height="184.8" rx="10" fill="#0B1016" stroke="#1E3A5F" stroke-width="1.2"/>

  <!-- Col 1: Total -->
  <text x="622" y="84" text-anchor="middle" font-family="{SANS_FONT}" font-size="24" font-weight="700" fill="#38BDF8">{html.escape(str(data['total_contribs']))}</text>
  <text x="622" y="108" text-anchor="middle" font-family="{SANS_FONT}" font-size="11.5" fill="#E2E8F0">Total</text>
  <text x="622" y="124" text-anchor="middle" font-family="{SANS_FONT}" font-size="10.5" fill="#64748B">Last 12 mo</text>

  <line x1="676" y1="42" x2="676" y2="146" stroke="#1E293B" stroke-width="1"/>

  <!-- Col 2: Current Streak Ring -->
  <circle cx="732" cy="82" r="34" fill="none" stroke="#1E293B" stroke-width="4.5"/>
  <circle cx="732" cy="82" r="34" fill="none" stroke="#10B981" stroke-width="4.5" stroke-dasharray="170 220" transform="rotate(-90 732 82)"/>
  <text x="732" y="89" text-anchor="middle" font-family="{SANS_FONT}" font-size="21" font-weight="700" fill="#F1F5F9">{data['current_streak']}</text>
  <text x="732" y="138" text-anchor="middle" font-family="{SANS_FONT}" font-size="11.5" font-weight="600" fill="#38BDF8">Current Streak</text>

  <line x1="788" y1="42" x2="788" y2="146" stroke="#1E293B" stroke-width="1"/>

  <!-- Col 3: Longest Streak -->
  <text x="844" y="84" text-anchor="middle" font-family="{SANS_FONT}" font-size="24" font-weight="700" fill="#38BDF8">{data['longest_streak']}</text>
  <text x="844" y="108" text-anchor="middle" font-family="{SANS_FONT}" font-size="11.5" fill="#E2E8F0">Longest</text>
  <text x="844" y="124" text-anchor="middle" font-family="{SANS_FONT}" font-size="10" fill="#64748B">{html.escape(lr_label)}</text>
</svg>
'''


def main() -> None:
    data = fetch_github_data()
    (ASSETS_DIR / "wave-top.svg").write_text(build_wave_top(), encoding="utf-8")
    (ASSETS_DIR / "wave-bottom.svg").write_text(build_wave_bottom(), encoding="utf-8")
    (ASSETS_DIR / "typing-header.svg").write_text(build_typing_header(), encoding="utf-8")
    (ASSETS_DIR / "dashboard-row1.svg").write_text(build_dashboard_row1(data), encoding="utf-8")
    (ASSETS_DIR / "dashboard-row2.svg").write_text(build_dashboard_row2(data), encoding="utf-8")
    print("Generated clean wave & dashboard SVGs in", ASSETS_DIR)


if __name__ == "__main__":
    main()
