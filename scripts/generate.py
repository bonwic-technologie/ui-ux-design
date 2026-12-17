#!/usr/bin/env python3
"""
Rebuilds every README, palette swatch and the gallery page from data/projects.json.

Usage (from the repository root):
    python3 scripts/generate.py

No third-party packages are needed.
"""
import json
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data" / "projects.json").read_text(encoding="utf-8"))
MOBILE = [p for p in DATA["projects"] if p["type"] == "mobile"]
WEB = [p for p in DATA["projects"] if p["type"] == "web"]
PLATFORM_ORDER = ["Shopify Stores", "WordPress Websites", "Custom Web Platforms"]


def badge(text, color="0f172a"):
    label = quote(text.replace("-", "--").replace("_", "__"), safe="")
    return f"![{text}](https://img.shields.io/badge/{label}-{color}?style=flat-square)"


def host(url):
    if "play.google.com" in url:
        return "Google Play"
    return url.split("//", 1)[-1].strip("/").removeprefix("www.")


def text_color(hex_):
    r, g, b = (int(hex_[i:i + 2], 16) for i in (1, 3, 5))
    return "#111827" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "#FFFFFF"


def palette_svg(colors):
    w, h = 140, 96
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w * len(colors)}" height="{h}" '
             f'font-family="Segoe UI, Roboto, Helvetica, Arial, sans-serif" font-size="13">']
    for i, c in enumerate(colors):
        x = i * w
        parts.append(f'<rect x="{x}" y="0" width="{w}" height="{h}" fill="{c}"/>')
        parts.append(f'<text x="{x + 12}" y="{h - 14}" fill="{text_color(c)}">{c}</text>')
    parts.append(f'<rect x="0.5" y="0.5" width="{w * len(colors) - 1}" height="{h - 1}" '
                 'fill="none" stroke="#E2E8F0"/></svg>')
    return "".join(parts)


def common_head(p, back):
    kind = "Mobile app" if p["type"] == "mobile" else "Website"
    link_label = "Google Play listing" if p["type"] == "mobile" else "Live website"
    return [
        f"# {p['name']}",
        "",
        f"{badge('UI/UX Design', '7c3aed')} {badge(p['platform'], '334155')} "
        f"{badge(p['industry'], '475569')} {badge(p['country'], '64748b')}",
        "",
        f"> {p['summary']}",
        "",
        f"🔗 **{link_label}:** [{host(p['url'])}]({p['url']})",
        "",
    ]


def design_sections(p):
    L = [
        "## Design focus",
        "",
        p["design_focus"],
        "",
        "## UI highlights",
        "",
    ] + [f"- {h}" for h in p["ui_highlights"]] + [
        "",
        "## Colour palette",
        "",
        "![Colour palette](./palette.svg)",
        "",
        " ".join(f"`{c}`" for c in p["palette"]),
        "",
    ]
    if p["type"] == "web":
        L += ["<sub>Colours sampled from the homepage screenshot, including photography.</sub>", ""]
    return L


def process_section(p):
    steps = (["Discovery and user research", "Information architecture and user flows",
              "Wireframes for key screens", "High-fidelity UI and design system",
              "Interactive prototype and usability review", "Developer handoff and design QA"]
             if p["type"] == "mobile" else
             ["Discovery and competitor review", "Sitemap and information architecture",
              "Wireframes for desktop and mobile", "High-fidelity UI and component library",
              "Responsive prototype and review", "Developer handoff and design QA"])
    return ["## Design process", ""] + [f"{i}. {s}" for i, s in enumerate(steps, 1)] + [""]


def footer():
    return ["---", "", "⬅️ [Back to all projects](../../README.md)", ""]


def web_readme(p):
    L = common_head(p, "../../")
    L += [f"![{p['name']} homepage design](./screenshot.jpg)", "",
          f"<sub>Homepage of [{host(p['url'])}]({p['url']})</sub>", ""]
    L += ["## Project overview", "", "| | |", "|---|---|",
          f"| **Client** | {p['name']} |", f"| **Industry** | {p['industry']} |",
          f"| **Market** | {p['country']} |", f"| **Platform** | {p['platform']} |",
          "| **Scope** | UI/UX design, responsive web design |",
          f"| **Designed by** | [{DATA['company']}]({DATA['github']}) |", ""]
    L += design_sections(p) + process_section(p) + footer()
    return "\n".join(L)


def mobile_readme(p):
    L = common_head(p, "../../")
    cells = "".join(f'<td><img src="./{Path(s).relative_to(Path("mobile") / p["slug"]).as_posix()}" width="200" '
                    f'alt="{p["name"]} screen {i}"></td>' for i, s in enumerate(p["screens"], 1))
    L += ["## Screens", "", f"<table><tr>{cells}</tr></table>", "",
          "<sub>Screens from the app's Google Play listing.</sub>", ""]
    L += ["## Project overview", "", "| | |", "|---|---|",
          f"| **App** | {p['name']} |", f"| **Category** | {p['industry']} |",
          f"| **Market** | {p['country']} |", f"| **Platform** | {p['platform']} |",
          "| **Scope** | Mobile UI/UX design, app flows, store listing visuals |",
          f"| **Designed by** | [{DATA['company']}]({DATA['github']}) |", ""]
    L += design_sections(p) + process_section(p) + footer()
    return "\n".join(L)


def card(p):
    folder = f"{p['type']}/{p['slug']}/README.md"
    return (f'<a href="{folder}"><img src="{p["thumbnail"]}" alt="{p["name"]}" width="100%"></a><br>'
            f'<b><a href="{folder}">{p["name"]}</a></b><br>'
            f'<sub>{p["industry"]} · {p["country"]}</sub><br>'
            f'<sub><a href="{p["url"]}">{host(p["url"])}</a></sub>')


def grid(items, cols=3):
    out = ["<table>"]
    for i in range(0, len(items), cols):
        out.append("  <tr>")
        for p in items[i:i + cols]:
            out.append(f'    <td width="33%" valign="top">{card(p)}</td>')
        out.append("  </tr>")
    out.append("</table>")
    return "\n".join(out)


def main_readme():
    countries = sorted({p["country"] for p in DATA["projects"]})
    L = [
        '<div align="center">', "",
        f"# {DATA['company']} — UI/UX Design Portfolio", "",
        "**Mobile app UI · Website UX · E-commerce design · Design systems**", "",
        f"![Projects](https://img.shields.io/badge/Projects-{len(DATA['projects'])}-7c3aed?style=for-the-badge) "
        f"![Mobile](https://img.shields.io/badge/Mobile%20apps-{len(MOBILE)}-ec4899?style=for-the-badge) "
        f"![Web](https://img.shields.io/badge/Websites-{len(WEB)}-2563eb?style=for-the-badge)",
        "", "</div>", "",
        "## About", "",
        f"{DATA['company']} designs digital products for brands across {', '.join(countries[:-1])} and "
        f"{countries[-1]}, from mobile apps to e-commerce stores and corporate websites. Each project page "
        "shows the screens, the design focus, the main UI decisions and the colour palette.", "",
        f"For the development side of these projects, see "
        f"[website-design-and-development]({DATA['sister_repo']}).", "",
        "## Contents", "",
        "- [📱 Mobile app design](#mobile)",
    ]
    for plat in PLATFORM_ORDER:
        L.append(f"- [🖥️ Web design: {plat}](#{plat.split()[0].lower()})")
    L += ["- [🧭 Our design process](#process)", "- [🧰 Tools and deliverables](#tools)",
          "- [📁 Repository structure](#structure)", "",
          '<a id="mobile"></a>', "", "## 📱 Mobile app design", ""]
    for m in MOBILE:
        shots = "".join(f'<td><img src="{s}" width="150" alt="{m["name"]} screen"></td>' for s in m["screens"][:4])
        L += [f"### [{m['name']}](mobile/{m['slug']}/README.md)", "",
              f"{m['summary']} [View on Google Play]({m['url']})", "",
              f"<table><tr>{shots}</tr></table>", ""]
    for plat in PLATFORM_ORDER:
        items = [p for p in WEB if p["platform"] == plat]
        L += [f'<a id="{plat.split()[0].lower()}"></a>', "", f"## 🖥️ Web design: {plat}", "", grid(items), ""]
    L += [
        '<a id="process"></a>', "", "## 🧭 Our design process", "",
        "| Stage | What happens |", "|---|---|",
        "| **1. Discover** | Stakeholder interviews, audience and competitor research, goals and KPIs |",
        "| **2. Define** | Personas, user journeys, sitemap and information architecture |",
        "| **3. Wireframe** | Low-fidelity layouts for key screens on desktop and mobile |",
        "| **4. Design** | High-fidelity UI, brand-aligned colour and type, reusable components |",
        "| **5. Prototype & test** | Clickable prototypes, usability review and iteration |",
        "| **6. Handoff** | Specs, assets and design QA alongside development |", "",
        '<a id="tools"></a>', "", "## 🧰 Tools and deliverables", "",
        "| | |", "|---|---|",
        "| **Design tools** | Figma, Adobe Photoshop, Adobe Illustrator |",
        "| **Deliverables** | Wireframes, UI kits, design systems, prototypes, app store visuals, responsive web layouts |",
        "| **Platforms** | Android and iOS apps, Shopify, WordPress, custom web apps |", "",
        '<a id="structure"></a>', "", "## 📁 Repository structure", "", "```", ".",
        "├── README.md                 # this page",
        "├── index.html                # filterable gallery (works with GitHub Pages)",
        "├── data/projects.json        # single source of truth for every project",
        "├── mobile/<app>/             # README.md, palette.svg, screens/",
        "├── web/<site>/               # README.md, palette.svg, screenshot.jpg",
        "├── assets/thumbnails/        # small images used in the grids",
        "└── scripts/generate.py       # rebuilds READMEs, palettes and index.html",
        "```", "",
        "To add or change a project, edit `data/projects.json`, add its images, then run "
        "`python3 scripts/generate.py`.", "",
        "---", "",
        f'<div align="center"><sub>© {DATA["company"]} · <a href="{DATA["github"]}">GitHub</a> · '
        "Screens show each client's live product; all trademarks belong to their respective owners.</sub></div>", "",
    ]
    return "\n".join(L)


INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__COMPANY__ — UI/UX Design</title>
<style>
  :root{--bg:#faf9ff;--card:#fff;--ink:#0f172a;--muted:#64748b;--line:#e9e5f5;--accent:#7c3aed}
  *{box-sizing:border-box}
  body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--ink)}
  header{padding:56px 24px 16px;text-align:center}
  h1{margin:0 0 8px;font-size:clamp(28px,4vw,42px);letter-spacing:-.02em}
  header p{margin:0;color:var(--muted)}
  .filters{display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin:24px 0 8px}
  .filters button{border:1px solid var(--line);background:var(--card);padding:8px 16px;border-radius:999px;cursor:pointer;font:inherit;color:var(--ink)}
  .filters button.on{background:var(--accent);color:#fff;border-color:var(--accent)}
  main{max-width:1200px;margin:0 auto;padding:16px 24px 64px;display:grid;gap:24px;grid-template-columns:repeat(auto-fill,minmax(320px,1fr))}
  .card{background:var(--card);border:1px solid var(--line);border-radius:16px;overflow:hidden;display:flex;flex-direction:column}
  .card img{width:100%;aspect-ratio:16/10;object-fit:cover;object-position:top;display:block;border-bottom:1px solid var(--line);background:#f1f5f9}
  .body{padding:16px 18px 18px;display:flex;flex-direction:column;gap:8px;flex:1}
  .meta{font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.06em}
  h2{margin:0;font-size:18px}
  .sum{margin:0;font-size:14px;line-height:1.5;color:#334155}
  .sw{display:flex;margin-top:auto;padding-top:6px;border-radius:8px;overflow:hidden}
  .sw{border:1px solid var(--line)}
  .sw span{flex:1;height:22px}
  .links{display:flex;gap:14px;font-size:14px}
  .links a{color:var(--accent);text-decoration:none;font-weight:600}
  footer{text-align:center;color:var(--muted);font-size:13px;padding:0 24px 40px}
</style>
</head>
<body>
<header>
  <h1>__COMPANY__ · UI/UX Design</h1>
  <p>__COUNT__ projects · mobile apps and websites</p>
  <div class="filters" id="filters"></div>
</header>
<main id="grid"></main>
<footer>Screens show each client's live product. All trademarks belong to their respective owners.</footer>
<script>
const DATA = __DATA__;
const grid = document.getElementById('grid'), filters = document.getElementById('filters');
const esc = s => s.replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
const groups = [['all','All'],['mobile','Mobile apps'],['Shopify Stores','Shopify'],['WordPress Websites','WordPress'],['Custom Web Platforms','Custom web']];
function match(p, k){ return k==='all' || p.type===k || p.platform===k; }
function render(k){
  grid.innerHTML = DATA.projects.filter(p => match(p,k)).map(p => `
    <article class="card">
      <a href="${p.type}/${p.slug}/README.md"><img src="${p.thumbnail}" alt="${esc(p.name)}" loading="lazy"></a>
      <div class="body">
        <div class="meta">${esc(p.platform)} · ${esc(p.industry)}</div>
        <h2>${esc(p.name)}</h2>
        <p class="sum">${esc(p.design_focus)}</p>
        <div class="sw">${p.palette.map(c=>`<span style="background:${c}" title="${c}"></span>`).join('')}</div>
        <div class="links"><a href="${p.type}/${p.slug}/README.md">Case study</a>
        <a href="${p.url}" target="_blank" rel="noopener">${p.type==='mobile'?'Google Play':'Live site'} ↗</a></div>
      </div>
    </article>`).join('');
  [...filters.children].forEach(b => b.classList.toggle('on', b.dataset.k===k));
}
groups.forEach(([k,v]) => { const b=document.createElement('button'); b.textContent=v; b.dataset.k=k; b.onclick=()=>render(k); filters.appendChild(b); });
render('all');
</script>
</body>
</html>
"""


def main():
    for p in DATA["projects"]:
        d = ROOT / p["type"] / p["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "palette.svg").write_text(palette_svg(p["palette"]), encoding="utf-8")
        (d / "README.md").write_text(mobile_readme(p) if p["type"] == "mobile" else web_readme(p), encoding="utf-8")
    (ROOT / "README.md").write_text(main_readme(), encoding="utf-8")
    (ROOT / "index.html").write_text(
        INDEX_HTML.replace("__COMPANY__", DATA["company"]).replace("__COUNT__", str(len(DATA["projects"])))
        .replace("__DATA__", json.dumps(DATA, ensure_ascii=False)), encoding="utf-8")
    print(f"Generated README.md, index.html and {len(DATA['projects'])} project pages.")


if __name__ == "__main__":
    main()
