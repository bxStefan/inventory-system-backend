#!/usr/bin/env python3
"""Generate the static docs site in docs/ (served by GitHub Pages from the /docs folder).

Every page, the sidebar, the previous/next links, the code highlighting and
docs/assets/search-index.js come from this file. Edit the content here, then run:

    python bin/generate-docs.py

Only the Python standard library is needed. Code samples that quote project files
(.htaccess, build.sh, phpunit.xml, ...) are read from the repo, so they stay current.
Shared files that are not generated: docs/assets/docs.css, docs/assets/docs.js,
docs/img/ and docs/fonts/.
"""
import sys, re, html, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "docs"


def src(rel):
    """Read a project file to quote it in the docs."""
    return (ROOT / rel).read_text(encoding="utf-8")
(OUT / "assets").mkdir(exist_ok=True)
MODIFIED = "5 December 2026"  # "Last modified" on every page; update when the content changes
REPO = "https://github.com/bxStefan/inventory-system-backend"
README_API = REPO + "/blob/insys-refresh/README.md#api-reference"

# ------------------------------------------------------------------ highlighting
KW_PHP = r"\b(?:use|return|function|class|public|private|protected|declare|namespace|require|require_once|new|fn|if|else|foreach|as|extends|static|true|false|null|void|string|int|array|bool|self|parent|echo)\b"
RULES = {
    "php": [(r"/\*[\s\S]*?\*/|//[^\n]*|#(?!\[)[^\n]*", "com"), (r"@OA\\\w+", "ann"), (r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"", "str"),
            (r"\$\w+", "var"), (KW_PHP, "kw"), (r"\b\d+\b", "num"), (r"\b[A-Z]\w*(?=::|\\)", "cls"), (r"(?<=->)\w+|(?<=::)\w+", "fn")],
    "bash": [(r"(?<![\w$])#[^\n]*", "com"), (r"'[^']*'|\"(?:\$\([^)]*\)|\\.|[^\"\\])*\"", "str"), (r"\$\w+|\$\([^)]*\)", "var"), (r"(?<=\s)--?[\w-]+", "ann"),
             (r"^\s*(?:docker|composer|php|cd|cp|mkdir|sed|source|echo|vendor/bin/phpunit|git|chmod|\./build\.sh)\b", "kw")],
    "ini": [(r"#[^\n]*", "com"), (r"^[A-Z_][A-Z0-9_]*(?==)", "var"), (r"(?<==).*", "str")],
    "apache": [(r"#[^\n]*", "com"), (r"<[^>]+>", "kw"), (r"\b(?:RewriteEngine|RewriteRule|RewriteCond|RewriteBase|DocumentRoot|ServerName|Require|AllowOverride)\b", "kw"), (r"\"[^\"]*\"", "str"), (r"\[[^\]]*\]", "ann"), (r"%\{[^}]*\}", "var")],
    "xml": [(r"<!--[\s\S]*?-->", "com"), (r"</?[\w:.-]+|/?>|<\?xml|\?>", "kw"), (r"\b[\w:-]+(?==)", "ann"), (r"\"[^\"]*\"", "str")],
    "json": [(r"\"(?:\\.|[^\"\\])*\"(?=\s*:)", "var"), (r"\"(?:\\.|[^\"\\])*\"", "str"), (r"\b(?:true|false|null)\b|\b\d+\b", "num")],
    "js": [(r"'[^'\n]*'|\"[^\"\n]*\"|`[^`]*`", "str"), (r"(?<![:\w])//[^\n]*", "com"), (r"\b(?:const|let|var|function|return|new|if|else)\b", "kw"), (r"\b\d+\b", "num")],
    "text": [],
}
def hl(code, lang):
    rules = RULES[lang]
    if not rules:
        return html.escape(code)
    rx = re.compile("|".join(f"(?P<g{i}>{r})" for i, (r, _) in enumerate(rules)), re.M)
    out, pos = [], 0
    for m in rx.finditer(code):
        out.append(html.escape(code[pos:m.start()]))
        cls = rules[int(m.lastgroup[1:])][1]
        out.append(f'<span class="t-{cls}">{html.escape(m.group(0))}</span>')
        pos = m.end()
    out.append(html.escape(code[pos:]))
    return "".join(out)

LANG_LABEL = {"php": "PHP", "bash": "Shell", "ini": ".env", "apache": "Apache", "xml": "XML", "json": "JSON", "js": "JavaScript", "text": "Text"}
def code(lang, src, title=None):
    src = src.strip("\n")
    label = title or LANG_LABEL[lang]
    return f'<div class="code"><div class="code-bar"><span>{html.escape(label)}</span><button class="copy" type="button">Copy</button></div><pre><code>{hl(src, lang)}</code></pre></div>'

def c(x):  # inline code
    return f"<code>{html.escape(x)}</code>"

def note(text, kind="note"):
    title = {"note": "Note", "tip": "Tip", "warn": "Warning"}[kind]
    return f'<div class="callout {kind}"><b>{title}</b><div>{text}</div></div>'

# ------------------------------------------------------------------ logos and icons
BRAND = {"php": "#777BB4", "mariadb": "#003545", "docker": "#2496ED", "nginx": "#009639", "swagger": "#4E9A2B", "composer": "#885630",
         "firebase": "#DD2C00", "apache": "#D22128", "phpunit": "#3C9CD7", "git": "#F05032", "ubuntu": "#E95420", "caddy": "#1F88C0", "jsonwebtokens": "#000000", "github": "#181717", "openapiinitiative": "#6BA539", "react": "#087EA4", "html5": "#E34F26", "javascript": "#F7DF1E"}
ICONS = {
    "browser": "M3 5h18v14H3zM3 9h18M6 7h.01M8.5 7h.01",
    "braces": "M8 4c-2 0-3 1-3 3v2c0 1.2-.8 2-2 2 1.2 0 2 .8 2 2v4c0 2 1 3 3 3M16 4c2 0 3 1 3 3v2c0 1.2.8 2 2 2-1.2 0-2 .8-2 2v4c0 2-1 3-3 3",
    "cog": "M12 9a3 3 0 1 0 0 6 3 3 0 1 0 0-6M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9 7 7M17 17l2.1 2.1M4.9 19.1 7 17M17 7l2.1-2.1",
    "table": "M4 5h16v14H4zM4 10h16M4 15h16M10 5v14",
    "shield": "M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z",
    "box": "M3 7l9-4 9 4-9 4zM3 7v10l9 4 9-4V7M12 11v10",
    "check": "M5 12l4 4 10-10",
    "upload": "M12 16V4M7 9l5-5 5 5M4 16v4h16v-4",
    "file": "M6 3h8l5 5v13H6zM14 3v5h5",
    "book": "M4 5a2 2 0 0 1 2-2h14v16H6a2 2 0 0 0-2 2zM4 19V5M8 7h8",
    "clock": "M12 3a9 9 0 1 0 0 18 9 9 0 1 0 0-18M12 7v5l3 2",
    "mail": "M3 6h18v12H3zM3 7l9 6 9-6",
    "database": "M12 3c4.4 0 8 1.3 8 3s-3.6 3-8 3-8-1.3-8-3 3.6-3 8-3M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3",
    "folder": "M3 6h6l2 2h10v11H3z",
    "terminal": "M3 5h18v14H3zM7 10l3 2-3 2M12 15h5",
    "layout": "M3 3h7v9H3zM14 3h7v5h-7zM14 12h7v9h-7zM3 16h7v5H3z",
    "lock": "M6 11h12v10H6zM8 11V7a4 4 0 0 1 8 0v4",
    "server": "M4 4h16v7H4zM4 13h16v7H4zM8 7.5h.01M8 16.5h.01",
}
def logo(name, size=""):
    if name == "slim":
        return f'<span class="tile{size}"><img src="img/slim-mark.png" alt="" class="slim"></span>'
    if name in ICONS:
        return f'<span class="tile{size} ico"><svg viewBox="0 0 24 24"><path d="{ICONS[name]}"/></svg></span>'
    return f'<span class="tile{size}"><svg viewBox="0 0 24 24" style="color:{BRAND[name]}"><use href="img/logos.svg#{name}"/></svg></span>'

def pipe(steps):
    items = "".join(f'<li>{logo(l)}<b>{t}</b><small>{s}</small></li>' for l, t, s in steps)
    return f'<ol class="pipe">{items}</ol>'

# ------------------------------------------------------------------ navigation
NAV = [
    ("index.html", "Introduction", []),
    ("getting-started.html", "Getting started", [("docker.html", "Running with Docker"), ("local-setup.html", "Running without Docker"), ("environment-variables.html", "Environment variables")]),
    ("architecture.html", "Architecture", [("architecture-docker.html", "With Docker"), ("architecture-virtualmin.html", "Bare metal with Virtualmin")]),
    ("basic-slim-setup.html", "Basic Slim setup", [("slimphp-installation.html", "SlimPHP installation and setup"), ("project-structure.html", "Project structure"), ("decoupling.html", "Decoupling"), ("layers.html", "Controllers, services and repositories")]),
    ("api-documentation.html", "API documentation", [("swagger-php.html", "SwaggerPHP step by step"), ("swagger-ui.html", "Using Swagger UI")]),
    ("dashboard.html", "Admin dashboard", []),
    ("deployment.html", "Deployment", [("deploy-build-script.html", "With the build script"), ("build-script.html", "Build script step by step"), ("deploy-docker.html", "With Docker on a VPS")]),
    ("phpunit.html", "PHPUnit", []),
    ("read-more.html", "Read more", []),
]
ORDER, PARENT, TITLE = [], {}, {}
for f, t, kids in NAV:
    ORDER.append(f); TITLE[f] = t
    for kf, kt in kids:
        ORDER.append(kf); TITLE[kf] = kt; PARENT[kf] = f

def sidebar(cur):
    out = []
    for f, t, kids in NAV:
        active = ' class="on"' if f == cur else ""
        if kids:
            opened = " open" if cur == f or PARENT.get(cur) == f else ""
            sub = "".join(f'<a href="{kf}"{" class=\"on\"" if kf == cur else ""}>{kt}</a>' for kf, kt in kids)
            out.append(f'<details{opened}><summary><a href="{f}"{active}>{t}</a></summary><div class="sub">{sub}</div></details>')
        else:
            out.append(f'<a href="{f}"{active}>{t}</a>')
    gh = f'<a class="side-gh" href="{REPO}"><svg viewBox="0 0 24 24"><use href="img/logos.svg#github"/></svg>Source on GitHub</a>'
    return '<div class="nav">' + "\n".join(out) + '</div>' + gh

SEARCH = []
def plain(h):
    h = re.sub(r'<div class="code-bar">.*?</div>', " ", h)
    h = re.sub(r"<svg[\s\S]*?</svg>\s*</div>", " ", h)  # diagram labels are not prose
    h = re.sub(r"<[^>]+>", " ", h)
    return re.sub(r"\s+", " ", html.unescape(h)).strip()[:700]

THEME_JS ="try{var t=localStorage.getItem('docs-theme');if(t)document.documentElement.dataset.theme=t}catch(e){}"
def page(fname, body, lead_img=None, wide=False):
    title = TITLE[fname]
    heads = re.findall(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    toc = "".join(f'<a href="#{i}">{re.sub("<[^>]+>", "", t)}</a>' for i, t in heads)
    crumbs = ""
    if fname in PARENT:
        p = PARENT[fname]
        crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="{p}">{TITLE[p]}</a> / <span>{title}</span></nav>'
    i = ORDER.index(fname)
    prev = f'<a class="prev" href="{ORDER[i-1]}"><small>Previous</small>{TITLE[ORDER[i-1]]}</a>' if i > 0 else "<span></span>"
    nxt = f'<a class="next" href="{ORDER[i+1]}"><small>Next</small>{TITLE[ORDER[i+1]]}</a>' if i + 1 < len(ORDER) else "<span></span>"
    doc_title = "Inventory System Docs" if fname == "index.html" else f"{title} | Inventory System Docs"
    img = f'<img class="lead-img" src="{lead_img[0]}" alt="{lead_img[1]}">' if lead_img else ""
    html_doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{doc_title}</title>
<link rel="icon" href="img/favicon.svg">
<link rel="stylesheet" href="assets/docs.css">
<script>{THEME_JS}</script>
</head>
<body{' class="wide"' if wide else ''}>
<header class="top">
  <button class="menu" type="button" aria-label="Show topics" aria-expanded="false"><svg viewBox="0 0 24 24"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
  <a class="name" href="index.html"><img src="img/favicon.svg" alt="">Inventory System Docs</a>
  <span class="grow"></span>
  <button class="search-btn" type="button" aria-label="Search the docs (Ctrl+K)"><svg viewBox="0 0 24 24"><path d="M11 4a7 7 0 1 0 0 14 7 7 0 1 0 0-14M20 20l-4-4"/></svg><span>Search</span><kbd>Ctrl K</kbd></button>
  <button class="theme" type="button" aria-label="Switch theme"><svg viewBox="0 0 24 24"><path d="M12 3a9 9 0 1 0 0 18 9 9 0 1 0 0-18M12 3v18"/><path d="M12 3a9 9 0 0 1 0 18z" class="fill"/></svg></button>
</header>
<div class="shell">
<nav class="side" aria-label="Topics">
{sidebar(fname)}
</nav>
<main>
<article>
{crumbs}
<h1>{title}</h1>
<p class="mod">Last modified: {MODIFIED}</p>
{img}
{body}
<nav class="pager">{prev}{nxt}</nav>
</article>
</main>
<aside class="toc" aria-label="On this page">{('<b>On this page</b>' + toc) if toc else ''}</aside>
</div>
<script src="assets/search-index.js"></script>
<script src="assets/docs.js"></script>
</body>
</html>
'''
    (OUT / fname).write_text(html_doc, encoding="utf-8", newline="\n")
    parts = re.split(r'<h2 id="([^"]+)">(.*?)</h2>', body)
    SEARCH.append({"p": fname, "t": title, "s": title, "a": "", "x": plain(parts[0])})
    for k in range(1, len(parts), 3):
        SEARCH.append({"p": fname, "t": title, "s": re.sub("<[^>]+>", "", parts[k + 1]), "a": parts[k], "x": plain(parts[k + 2])})

def h2(i, t):
    return f'<h2 id="{i}">{t}</h2>'

def chapter(items):
    return '<ul class="covers">' + "".join(f'<li><a href="{f}">{logo(l)}<span><b>{TITLE[f]}</b><small>{d}</small></span></a></li>' for f, l, d in items) + "</ul>"

# ------------------------------------------------------------------ UML deployment diagrams (inline SVG, styled by .uml in docs.css)
E = html.escape
def u_icon(name, x, y, s=28):
    if name in ICONS:
        return (f'<rect class="u-tile-i" x="{x}" y="{y}" width="{s}" height="{s}" rx="6"/>'
                f'<svg x="{x}" y="{y}" width="{s}" height="{s}" viewBox="-5 -5 34 34"><path class="u-ico" d="{ICONS[name]}"/></svg>')
    p = round(s * .17)
    return (f'<rect class="u-tile" x="{x}" y="{y}" width="{s}" height="{s}" rx="6"/>'
            f'<use href="img/logos.svg#{name}" x="{x+p}" y="{y+p}" width="{s-2*p}" height="{s-2*p}" fill="{BRAND[name]}"/>')

# Oxygen advance widths per 1000 units for ASCII 32-126, then « » →, measured once in Chrome from docs/fonts/
OXY = {400: [250, 286, 347, 554, 606, 917, 721, 207, 297, 297, 540, 550, 247, 328, 241, 465, 606, 306, 545, 539, 591, 575, 585, 514, 577, 569, 241, 253, 574, 600, 574, 422, 886, 636, 628, 630, 733, 558, 508, 713, 727, 264, 269, 606, 499, 887, 740, 794, 566, 794, 654, 599, 537, 702, 606, 983, 605, 583, 578, 330, 412, 330, 565, 530, 314, 536, 593, 473, 591, 541, 327, 580, 543, 250, 217, 508, 278, 866, 578, 586, 586, 591, 364, 465, 347, 537, 503, 784, 516, 499, 445, 358, 390, 360, 613, 488, 494, 1000],
       700: [264, 218, 383, 582, 583, 874, 701, 215, 317, 317, 539, 576, 248, 331, 231, 463, 633, 335, 515, 526, 612, 556, 588, 506, 562, 593, 225, 219, 584, 587, 584, 433, 830, 664, 651, 635, 739, 563, 539, 716, 742, 294, 309, 658, 523, 899, 759, 794, 608, 794, 681, 581, 563, 717, 645, 1001, 653, 613, 590, 318, 441, 318, 563, 564, 251, 558, 614, 492, 615, 565, 371, 619, 612, 264, 257, 573, 342, 933, 612, 597, 613, 615, 390, 481, 392, 568, 549, 836, 565, 545, 477, 384, 371, 384, 633, 529, 570, 1000]}
def text_w(t, size, bold=False):
    tbl = OXY[700 if bold else 400]
    extra = {"«": 95, "»": 96, "→": 97}
    return sum(tbl[extra[ch]] if ch in extra else tbl[ord(ch) - 32] if 32 <= ord(ch) < 127 else 600 for ch in t) * size / 1000

LINES = {"st": (12, False, 16), "nm": (16, True, 21), "an": (14.5, True, 19), "sub": (13, False, 17)}  # size, bold, line height
def u_head(x, y, w, h, stereo, name, icon, sub=None, top=False, nk="nm"):
    """Icon and text lines («stereotype», name, note), centred in the box; with top=True, centred across the top only."""
    lines = ([("st", f"«{stereo}»")] if stereo else []) + [(nk, name)] + ([("sub", sub)] if sub else [])
    tw = max(text_w(t, LINES[k][0], LINES[k][1]) for k, t in lines)
    th = sum(LINES[k][2] for k, _ in lines)
    bw = tw + (40 if icon else 0)
    x0 = x + (w - bw) / 2
    cy = y + (12 + max(th, 28) / 2 if top else h / 2)
    out = u_icon(icon, round(x0), round(cy - 14), 28) if icon else ""
    tx, ty = round(x0 + (40 if icon else 0), 1), cy - th / 2
    for k, t in lines:
        size, _, lh = LINES[k]
        out += f'<text class="u-{k}" x="{tx}" y="{round(ty + lh / 2 + size * .35, 1)}">{E(t)}</text>'
        ty += lh
    return out

def u_node(x, y, w, h, stereo, name, icon=None, sub=None, top=False):
    """A UML node (a machine): a 3D box."""
    d = 10
    return (f'<g><polygon class="u-dev3" points="{x},{y} {x+d},{y-d} {x+w+d},{y-d} {x+w},{y}"/>'
            f'<polygon class="u-dev3" points="{x+w},{y} {x+w+d},{y-d} {x+w+d},{y+h-d} {x+w},{y+h}"/>'
            f'<rect class="u-dev" x="{x}" y="{y}" width="{w}" height="{h}"/>{u_head(x, y, w, h, stereo, name, icon, sub, top)}</g>')

def u_env(x, y, w, h, name, icon=None, sub=None, cls="u-env", stereo=None, top=False):
    """An execution environment (a container, a browser, a service) inside a node."""
    return f'<g><rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="10"/>{u_head(x, y, w, h, stereo, name, icon, sub, top)}</g>'

def u_art(x, y, w, h, name, icon=None):
    """An artifact (files deployed on a node): the UML document shape, a box with a folded corner."""
    f = 14
    out = (f'<g><path class="u-art" d="M{x} {y}h{w-f}l{f} {f}v{h-f}h{-w}z"/>'
           f'<path class="u-doc" d="M{x+w-f} {y}v{f}h{f}"/>')
    return out + u_head(x, y, w, h, None, name, icon, nk="an") + "</g>"

def u_line(pts, mid, label=None, at=None, dashed=False, arrow=True, anchor="middle"):
    d = " ".join(f"{a},{b}" for a, b in pts)
    m = f' marker-end="url(#{mid})"' if arrow else ""
    out = f'<polyline class="u-ln{" dash" if dashed else ""}" points="{d}"{m}/>'
    if label:
        lx, ly = at
        out += f'<text class="u-lbl" x="{lx}" y="{ly}" text-anchor="{anchor}">{E(label)}</text>'
    return out

def u_port(x, y, label, dx=-10, anchor="end"):
    return f'<rect class="u-port" x="{x-6}" y="{y-6}" width="12" height="12"/><text class="u-pt" x="{x+dx}" y="{y-10}" text-anchor="{anchor}">{E(label)}</text>'

def uml(mid, vb, title, body, caption):
    defs = f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path class="u-head" d="M0 0L10 5L0 10z"/></marker></defs>'
    # the round button opens the diagram full screen (docs.js); the icon is ICONS-style line art
    zoom = '<button class="uml-zoom" type="button" aria-label="Enlarge diagram"><svg viewBox="0 0 24 24"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button>'
    return (f'<figure class="uml"><div class="uml-scroll"><svg viewBox="{vb}" role="img" aria-label="{E(title)}">{defs}{body}</svg></div>'
            f'<figcaption><span>{caption}</span>{zoom}</figcaption></figure>')

# ================================================================== pages
page("index.html", f'''
{h2("overview", "Overview")}
<p>This is the documentation for the backend of a web based inventory system: a REST API written in PHP with the Slim framework. Companies store their equipment in rooms, workers are grouped into teams, and teams run stocktaking tasks where every item is checked by scanning its QR code.</p>
<div class="stack">
{"".join(f'<div>{logo(l)}<span>{n}</span></div>' for l, n in [("php","PHP 8.2"),("slim","Slim 4"),("mariadb","MariaDB 11.4"),("docker","Docker"),("nginx","nginx"),("composer","Composer"),("swagger","Swagger UI"),("jsonwebtokens","JWT"),("firebase","Firebase"),("phpunit","PHPUnit"),("html5","HTML"),("javascript","JavaScript")])}
</div>
{h2("about", "About")}
<p>Here you can find how the project is put together and how to run it yourself: starting the stack with Docker, configuring it, how a Slim app is structured and split into layers, documenting an API with swagger-php, writing unit tests and preparing a build for deployment.</p>
<p>Every chapter explains the why as well as the how, so you can read it from the start or jump to the topic you need.</p>
{chapter([("getting-started.html","docker","Run the project with Docker or on your own PHP install."),("architecture.html","layout","The machines the system runs on, with Docker or with Virtualmin, as UML diagrams."),("basic-slim-setup.html","slim","From a single index.php to a layered Slim app."),("api-documentation.html","swagger","Annotations, the live OpenAPI spec and Swagger UI."),("dashboard.html","lock","The control panel for admins: token, API reference, links."),("deployment.html","box","Put the API on a server, with the build script or with Docker."),("phpunit.html","phpunit","Write and run unit tests."),("read-more.html","book","Official docs of the tools we use.")])}
{h2("upgrading", "Upgrading")}
<p>To try the project, install the exact versions from {c("composer.lock")} and follow <a href="getting-started.html">Getting started</a>.</p>
{code("bash", "composer install")}
<p>If you want to upgrade dependencies, make a copy of the project and upgrade one package at a time, running it after each step. For PHP itself check <a href="https://php.watch/versions">PHP Watch</a>, for Slim the <a href="https://www.slimframework.com/docs/v4/start/upgrade.html">Slim upgrade guide</a>, and for everything else <a href="https://packagist.org/">Packagist</a> or the package's repository.</p>
{h2("legal-note", "Legal note")}
<p>This documentation is written for students at VTS Subotica, for classes such as Web development and Advanced web development, and is part of a final exam project. It is free to use and share. The code is licensed under <a href="{REPO}/blob/insys-refresh/LICENSE">GPLv3</a>.</p>
<p>The frontend is a separate React project: <a href="https://github.com/cofi333/inventory-system-frontend">inventory-system-frontend</a>.</p>
''')

page("getting-started.html", f'''
<p>Set up a development environment and get the API running on your machine.</p>
{h2("what-this-covers", "What this covers")}
{chapter([("docker.html","docker","The recommended way: nginx, PHP and MariaDB in containers."),("local-setup.html","apache","Your own PHP install, the built-in server or Apache."),("environment-variables.html","php","Keeping settings and secrets in a .env file.")])}
''')

page("docker.html", f'''
<p>Docker runs everything the API needs in three containers, so you don't have to install PHP, a web server or a database on your machine. The PHP container runs a copy of the project that is built into its image, so after you change PHP code you rebuild it with one command.</p>
{pipe([("browser","Browser","localhost:8000"),("nginx","nginx","serves public/"),("php","PHP-FPM 8.2","runs index.php"),("mariadb","MariaDB 11.4","the database")])}
{h2("1-install-docker", "1. Install Docker")}
<p>Install <a href="https://docs.docker.com/get-started/get-docker/">Docker Desktop</a> and make sure it is running. Everything below is described in {c("compose.dev.yaml")} in the project root, the development stack. {c("compose.yaml")} next to it is the production stack, see <a href="deploy-docker.html">With Docker on a VPS</a>.</p>
{h2("2-create-env", "2. Create the .env file")}
<p>Copy {c(".env.example")} to {c(".env")} and fill it in (see <a href="environment-variables.html">Environment variables</a>). Keep the {c("COMPOSE_FILE")} line: it makes every {c("docker compose")} command use the development stack. For Docker, the database settings must point to the MariaDB container:</p>
{code("ini", "COMPOSE_FILE=compose.dev.yaml\nDB_DRIVER=mysql\nDB_HOST=mariadb\nDB_CHARSET=utf8mb4\nDB_USER=inventory\nLOCAL_STORAGE_URL=/var/www/html/public/")}
<p>Compose reads the same {c("DB_NAME")}, {c("DB_USER")} and {c("DB_PASSWORD")} values to create the database and its user, so you only set them once. Don't use {c("root")} as the user. Put the Firebase service account file {c("firebase.json")} next to {c(".env")}.</p>
{h2("3-database", "3. Add the database")}
<p>The repository doesn't contain a schema. Put a {c(".sql")} dump into {c("docker/mariadb/init/")} and MariaDB imports it the first time it starts.</p>
{note(f"The dump is imported only into an empty database volume. To import it again, remove the volume with {c('docker compose down -v')}.")}
{h2("4-start", "4. Install dependencies and start")}
{code("bash", "docker compose up -d --build")}
<p>The build copies the project into the PHP image and installs the packages there, for the same PHP version the app uses. Only {c(".env")} and {c("firebase.json")} are not copied: the container reads them from your project folder. The first build takes a minute while Composer downloads everything. Later builds reuse the installed packages until {c("composer.lock")} changes, so they take a few seconds. Open <a href="http://localhost:8000/swagger/">localhost:8000/swagger/</a> and you should see the API documentation.</p>
{note(f"Changed PHP code? Run {c('docker compose up -d --build')} again: the API keeps running the old copy until then. Files in {c('public/')} (the dashboard, Swagger UI) are served by nginx straight from your folder and only need a browser refresh. The project is copied instead of shared because Docker Desktop on Windows and macOS reads shared folders slowly: with the folder shared, a request took up to 350 ms instead of about 15 ms.", "tip")}
<p>phpMyAdmin starts with the stack at <a href="http://localhost:8080">localhost:8080</a>. Sign in with your {c("DB_USER")} and {c("DB_PASSWORD")}.</p>
{h2("possible-problems", "Possible problems")}
<p><b>Port 3306 is already in use.</b> Another MySQL is running on your machine. Set {c("DB_HOST_PORT=3307")} in {c(".env")} and start again.</p>
<p><b>Settings are ignored.</b> PHP-FPM doesn't pass container environment variables to PHP, so every setting has to be in {c(".env")}.</p>
''')

page("local-setup.html", f'''
<p>If you'd rather use your own PHP install, for example XAMPP, you need PHP 8.2 with the {c("gd")} and {c("pdo_mysql")} extensions, <a href="https://getcomposer.org/">Composer</a> and a MySQL or MariaDB server.</p>
{h2("built-in-server", "PHP's built-in server")}
<p>The quickest way. Install dependencies, then start the server from the {c("public/")} folder, because {c("index.php")} loads files with paths relative to it:</p>
{code("bash", "composer install\ncd public\nphp -S localhost:8000")}
{h2("apache", "Apache")}
<img class="inline-logo" src="img/apache.png" alt="Apache HTTP Server">
<p>On Apache, two {c(".htaccess")} files send every request to {c("public/index.php")}. The one in the project root forwards everything into {c("public/")}:</p>
{code("apache", src(".htaccess"), ".htaccess")}
<p>and {c("public/.htaccess")} hands every path that isn't a real file or folder to Slim:</p>
{code("apache", src("public/.htaccess"), "public/.htaccess")}
{note(f"The last line of both files passes the {c('Authorization')} header on to PHP. Without it the JWT never reaches the app and every protected route returns 401.")}
{h2("virtual-host", "A domain of your own")}
<p>Instead of opening {c("localhost/inventory-system-backend")}, you can give the project its own address. In Apache's {c("httpd.conf")}, uncomment {c("Include conf/extra/httpd-vhosts.conf")}, then add the site to {c("httpd-vhosts.conf")}:</p>
{code("apache", '''<VirtualHost *:80>
    DocumentRoot "C:/xampp/htdocs/inventory-system-backend"
    ServerName inventory.localhost
    <Directory "C:/xampp/htdocs/inventory-system-backend">
        Require all granted
        AllowOverride All
    </Directory>
</VirtualHost>''', "httpd-vhosts.conf")}
<p>Restart Apache and open {c("inventory.localhost")}. Names ending in {c(".localhost")} work without any other change; for any other name, also add a line such as {c("127.0.0.1 inventory.test")} to your hosts file.</p>
''')

page("environment-variables.html", f'''
<p>Passwords, keys and addresses don't belong in the code. We keep them in a {c(".env")} file, which <a href="https://github.com/vlucas/phpdotenv">phpdotenv</a> loads when the app starts.</p>
{h2("env-files", "The .env and .env.example files")}
<p>{c(".env.example")} is committed to Git and lists every setting with a placeholder value. Each developer copies it to {c(".env")} and fills in their own values. {c(".env")} is in {c(".gitignore")}, so real secrets never end up in the repository.</p>
{code("bash", "cp .env.example .env")}
{h2("loading", "Loading the variables")}
<p>{c("public/index.php")} loads the file once, before anything else runs:</p>
{code("php", '''use Dotenv\\Dotenv as dotSetup;

$dEnv = dotSetup::createImmutable(__DIR__ . '/../');
$dEnv->safeLoad();''')}
<p>After that every value is available through {c("$_ENV")}, for example {c("$_ENV['JWT_SECRET']")}. {c("safeLoad()")} doesn't fail when the file is missing, which is handy on servers that set variables another way.</p>
{h2("variables", "What each variable is for")}
<div class="tbl"><table>
<thead><tr><th>Variables</th><th>Used for</th></tr></thead>
<tbody>
<tr><td>{c("DB_DRIVER")} {c("DB_HOST")} {c("DB_USER")} {c("DB_PASSWORD")} {c("DB_NAME")} {c("DB_CHARSET")}</td><td>The database connection, opened by {c("DatabaseController")}</td></tr>
<tr><td>{c("EMAIL_HOST")} {c("EMAIL_PORT")} {c("EMAIL_SMTP_SECURE")} {c("EMAIL_USERNAME")} {c("EMAIL_PASSWORD")} {c("EMAIL_FROM")} {c("EMAIL_FROM_USR")}</td><td>Sending account activation, password reset and task emails with PHPMailer</td></tr>
<tr><td>{c("JWT_SECRET")}</td><td>Signing and checking login tokens</td></tr>
<tr><td>{c("MAIN_URL_BE")} {c("MAIN_URL_FE")}</td><td>The backend and frontend addresses, used for CORS and as the server URL in Swagger</td></tr>
<tr><td>{c("IS_DEV")}</td><td>When true, errors return the full exception message, file and line</td></tr>
<tr><td>{c("BUCKET_URL")} {c("PROJECT_ID")} {c("LOCAL_STORAGE_URL")}</td><td>Firebase Storage and the local folder for uploads</td></tr>
</tbody></table></div>
{note(f"Never commit {c('.env')} or {c('firebase.json')}. If a secret does get pushed, change it, because it stays in the Git history.", "warn")}
''', ("img/dotenv.png", "phpdotenv by Vance Lucas and Graham Campbell"))

M = "ua1"
SYSTEM_DIAGRAM = uml(M, "0 0 1200 636", "UML deployment diagram of the inventory system", "".join([
    # where people use it
    u_node(20, 100, 240, 184, "device", "User's device", "browser", "workers and employers", top=True),
    u_env(36, 170, 208, 98, "Web browser", top=True),
    u_art(48, 214, 184, 44, "InSystem app", "react"),
    u_node(20, 400, 240, 172, "device", "Admin's computer", "browser", top=True),
    u_env(36, 454, 208, 100, "Web browser", top=True),
    u_art(48, 498, 184, 44, "Admin panel", "layout"),
    # the React app is downloaded from its own host
    u_node(420, 40, 240, 110, "device", "Frontend host", "server", top=True),
    u_art(436, 92, 208, 46, "React build", "react"),
    u_line([(232, 226), (300, 226), (300, 115), (418, 115)], M, "HTTPS", (359, 107)),
    # the app and the admin panel call the API
    u_line([(232, 246), (330, 246), (330, 520), (232, 520)], M, arrow=False),
    u_line([(330, 356), (420, 356)], M, "HTTPS + JWT", (375, 376), arrow=False),
    u_node(420, 190, 520, 420, "device", "API server", "ubuntu", "a VPS with Docker", top=True),
    u_port(420, 356, ":443"),
    u_env(450, 326, 150, 60, "Caddy", "caddy"),
    u_env(450, 456, 150, 60, "cron", "clock"),
    u_line([(426, 356), (448, 356)], M),
    u_line([(525, 456), (525, 388)], M, "reminders", (535, 428), anchor="start"),
    u_env(632, 272, 284, 314, "Docker Compose", "docker", top=True),
    u_env(650, 326, 248, 64, "nginx", "nginx", "serves the admin panel", "u-cont"),
    u_env(650, 416, 248, 64, "PHP-FPM", "php", "the Slim REST API", "u-cont"),
    u_env(650, 506, 248, 64, "MariaDB", "mariadb", "data in a Docker volume", "u-cont"),
    u_line([(600, 356), (648, 356)], M),
    u_line([(774, 390), (774, 414)], M),
    u_line([(774, 480), (774, 504)], M),
    # services run by others
    u_node(1000, 400, 186, 64, "external", "SMTP server", "mail"),
    u_node(1000, 496, 186, 64, "external", "Firebase Storage", "firebase"),
    u_line([(898, 432), (998, 432)], M, "emails", (970, 424)),
    u_line([(898, 462), (966, 462), (966, 528), (998, 528)], M, "files", (982, 520)),
]), "The whole system. Arrows point from the side that opens the connection.")

M = "ua2"
DEV_DIAGRAM = uml(M, "0 0 1200 420", "UML deployment diagram of the system on a developer's computer", "".join([
    u_node(20, 40, 920, 360, "device", "Your computer", "terminal", top=True),
    u_env(44, 100, 208, 160, "Web browser", top=True),
    u_art(56, 144, 184, 46, "InSystem app", "react"),
    u_art(56, 200, 184, 46, "Admin panel", "layout"),
    u_env(44, 300, 208, 76, "React dev server", "react", "localhost:3000"),
    u_line([(148, 260), (148, 298)], M, "loads the app", (158, 284), anchor="start"),
    u_line([(240, 167), (282, 167), (282, 223), (240, 223)], M, arrow=False),
    u_line([(282, 182), (330, 182)], M),
    u_env(306, 100, 614, 280, "Docker Compose", "docker", top=True),
    u_env(332, 150, 180, 64, "nginx", "nginx", "localhost:8000", "u-cont"),
    u_env(560, 150, 170, 64, "PHP-FPM", "php", "Slim REST API", "u-cont"),
    u_env(778, 150, 124, 64, "MariaDB", None, "localhost:3306", "u-cont"),
    u_line([(512, 182), (558, 182)], M, "FastCGI", (535, 174)),
    u_line([(730, 182), (776, 182)], M, "PDO", (753, 174)),
    u_art(332, 300, 570, 52, "Project folder: public/ served by nginx, the rest built into PHP", "folder"),
    u_line([(422, 214), (422, 298)], M, dashed=True),
    u_line([(645, 214), (645, 298)], M, dashed=True),
    u_node(1000, 204, 186, 64, "external", "SMTP server", "mail"),
    u_node(1000, 290, 186, 64, "external", "Firebase Storage", "firebase"),
    u_line([(700, 214), (700, 236), (998, 236)], M, "emails", (850, 228)),
    u_line([(675, 214), (675, 266), (970, 266), (970, 322), (998, 322)], M, "files", (850, 258)),
]), "The same system on one computer, for development. Arrows point from the side that opens the connection.")

VIRTUALMIN_DIAGRAM = uml("ua3", "0 0 1200 646", "UML deployment diagram of the inventory system on a server managed with Virtualmin", "".join([
    # where people use it: the same as with Docker
    u_node(20, 100, 240, 184, "device", "User's device", "browser", "workers and employers", top=True),
    u_env(36, 170, 208, 98, "Web browser", top=True),
    u_art(48, 214, 184, 44, "InSystem app", "react"),
    u_node(20, 400, 240, 172, "device", "Admin's computer", "browser", top=True),
    u_env(36, 454, 208, 100, "Web browser", top=True),
    u_art(48, 498, 184, 44, "Admin panel", "layout"),
    # the React app comes from Vercel
    u_node(420, 40, 240, 110, "external", "Vercel", "server", top=True),
    u_art(436, 92, 208, 46, "React build", "react"),
    u_line([(232, 226), (300, 226), (300, 115), (418, 115)], "ua3", "HTTPS", (359, 107)),
    # the app and the admin panel call the API
    u_line([(232, 246), (330, 246), (330, 520), (232, 520)], "ua3", arrow=False),
    u_line([(330, 370), (420, 370)], "ua3", "HTTPS + JWT", (375, 390), arrow=False),
    u_node(420, 190, 520, 430, "device", "Server", "ubuntu", "Ubuntu, Debian or Rocky Linux", top=True),
    u_port(420, 370, ":443"),
    u_env(440, 262, 480, 340, "Virtualmin", "cog", "admin UI on port 10000", top=True),
    u_env(460, 340, 150, 60, "Apache", "apache", None, "u-cont"),
    u_env(460, 450, 150, 60, "cron", "clock", None, "u-cont"),
    u_line([(426, 370), (458, 370)], "ua3"),
    u_line([(535, 450), (535, 402)], "ua3", "reminders", (545, 430), anchor="start"),
    u_env(640, 340, 260, 60, "PHP-FPM", "php", "the Slim REST API", "u-cont"),
    u_env(640, 430, 260, 60, "MariaDB", "mariadb", "system service, no open port", "u-cont"),
    u_art(640, 520, 260, 56, "Code in public_html", "folder"),
    u_line([(610, 370), (638, 370)], "ua3"),
    u_line([(770, 400), (770, 428)], "ua3"),
    # services run by others, and the developer who uploads the code
    u_node(1000, 338, 186, 64, "external", "SMTP server", "mail"),
    u_node(1000, 428, 186, 64, "external", "Firebase Storage", "firebase"),
    u_node(1000, 516, 186, 64, "device", "Your computer", "terminal", "FileZilla"),
    u_line([(900, 362), (998, 362)], "ua3", "emails", (970, 354)),
    u_line([(900, 386), (962, 386), (962, 460), (998, 460)], "ua3", "files", (980, 452)),
    u_line([(998, 548), (902, 548)], "ua3", "SFTP", (970, 568), dashed=True),
    u_port(940, 548, ":22", 16, "start"),
]), "The same system on one server managed with Virtualmin, without Docker. Arrows point from the side that opens the connection.")

page("architecture.html", f'''
<p>This chapter shows the system as a whole: where it is used, which machines it runs on, and how they talk to each other. How the PHP code is organised inside the API is covered in <a href="layers.html">Controllers, services and repositories</a>.</p>
<p>The same code can be hosted in different ways. Two are drawn here, so you can compare them: one server running Docker, and one server where the programs are installed directly and managed with Virtualmin.</p>
{chapter([("architecture-docker.html","docker","The API in Docker containers behind Caddy, and the same stack on your own computer."),("architecture-virtualmin.html","cog","One Linux server with Apache, PHP and MariaDB installed directly, managed with Virtualmin.")])}
{h2("reading-the-diagrams", "Reading the diagrams")}
<p>The diagrams are UML <i>deployment diagrams</i>. They use these shapes:</p>
<div class="tbl"><table><tbody>
<tr><td><b>Node</b></td><td>A 3D box is a machine: a phone, a computer, a server, or a service run by someone else, marked {c("«external»")}.</td></tr>
<tr><td><b>Execution environment</b></td><td>A rounded box inside a node runs software: a browser, a Docker container, a system service.</td></tr>
<tr><td><b>Artifact</b></td><td>A box with a page in its corner is a set of files deployed there, like the React app.</td></tr>
<tr><td><b>Communication path</b></td><td>A line between them. The arrow points away from the side that opens the connection. A small square on a node's edge is an open port.</td></tr>
</tbody></table></div>
<p>Every diagram has a round button in its bottom right corner that opens it full screen, which helps on a phone.</p>
{h2("the-system", "The system")}
<p>Whatever runs on the server, the system has the same parts:</p>
<ul>
<li><b>Workers and employers</b> use the InSystem app, a React frontend that runs in their browser. Its files come from a static host such as Vercel. The frontend lives in its <a href="https://github.com/cofi333/inventory-system-frontend">own repository</a>.</li>
<li><b>The API server</b> runs this project: the Slim REST API and its database. The app talks only to the API, by sending JSON over HTTPS with the JWT from login in the {c("Authorization")} header.</li>
<li><b>Admins</b> use the <a href="dashboard.html">admin panel</a>, a page served from {c("public/")} on the API server, next to Swagger UI.</li>
<li><b>Two outside services</b> help the API: an <b>SMTP server</b> delivers its emails (activation, password reset, new tasks), and <b>Firebase Storage</b> keeps uploaded pictures and QR codes.</li>
<li><b>A daily timer</b> (cron) on the server calls {c("POST /api/tasks/reminders")}, and the API emails reminders about tasks that are due.</li>
</ul>
<p>The two pages differ only in what happens inside the API server.</p>
{h2("where-data-lives", "Where data lives")}
<ul>
<li><b>Records</b> (companies, rooms, items, teams, tasks, scans) are in MariaDB, so the database is the one thing to back up. With Docker its files are in the {c("mariadb-data")} volume. With Virtualmin they are in the database server's own data folder, and Virtualmin's backups can include it.</li>
<li><b>Files</b> (item pictures, QR codes, profile pictures) are in Firebase Storage. The API writes them to {c("public/tmp/")} only on the way there.</li>
<li><b>Login</b> state isn't stored on the server at all. The JWT carries it and the browser keeps it.</li>
<li><b>Settings and keys</b> come from {c(".env")} and {c("firebase.json")} next to the code.</li>
</ul>
''')

page("architecture-docker.html", f'''
<p>Here the API server is a Linux VPS with Docker. nginx, PHP and MariaDB run in containers, the same ones you run at home, and Caddy in front of them takes care of HTTPS. If the shapes are new to you, read <a href="architecture.html#reading-the-diagrams">Reading the diagrams</a> first.</p>
{h2("the-system", "The system")}
{SYSTEM_DIAGRAM}
<p>Follow a worker who scans an item:</p>
<ol class="steps">
<li>They open the InSystem app. The browser downloads the React app from the <b>frontend host</b>, which only serves static files.</li>
<li>From then on the app talks only to the <b>API server</b>: it sends JSON over HTTPS, with the JWT from login in the {c("Authorization")} header.</li>
<li>On the server, <b>Caddy</b> handles HTTPS and passes the request to <b>nginx</b>, nginx hands it to <b>PHP-FPM</b>, where the Slim app runs, and the Slim app reads and writes <b>MariaDB</b>.</li>
<li>When needed, the API sends emails through an <b>SMTP server</b> and stores pictures and QR codes in <b>Firebase Storage</b>.</li>
</ol>
<p>Admins work in the <a href="dashboard.html">admin panel</a>. It isn't a separate app: nginx serves it from {c("public/")} on the API server, next to Swagger UI. Once a day, <b>cron</b> on the server calls {c("POST /api/tasks/reminders")}, and the API emails reminders about tasks that are due.</p>
{h2("parts", "What each part does")}
<div class="tbl"><table>
<thead><tr><th>Part</th><th>Job</th></tr></thead>
<tbody>
<tr><td>InSystem app</td><td>The React frontend workers and employers use. Runs in their browser</td></tr>
<tr><td>Frontend host</td><td>Serves the built React files. Any static hosting works</td></tr>
<tr><td>Caddy</td><td>The only program facing the internet: gets the HTTPS certificate from Let's Encrypt and forwards requests to nginx</td></tr>
<tr><td>nginx</td><td>Serves the files in {c("public/")} (admin panel, Swagger UI) and passes every other request to PHP</td></tr>
<tr><td>PHP-FPM</td><td>Runs {c("public/index.php")}, the Slim app: checks the JWT, applies the rules, talks to the database</td></tr>
<tr><td>MariaDB</td><td>The database. Its files live in the {c("mariadb-data")} volume, so they survive restarts. No port is open to the internet</td></tr>
<tr><td>cron</td><td>Starts the daily task reminders</td></tr>
<tr><td>SMTP server</td><td>Delivers the emails the API sends with PHPMailer ({c("EMAIL_*")} settings)</td></tr>
<tr><td>Firebase Storage</td><td>Keeps uploaded pictures and QR codes ({c("BUCKET_URL")})</td></tr>
</tbody></table></div>
<p>How to set up the server is described in <a href="deploy-docker.html">With Docker on a VPS</a>.</p>
{h2("on-your-computer", "On your computer")}
{DEV_DIAGRAM}
<p>For development everything runs on one machine, with the same containers. The differences:</p>
<ul>
<li>There is no Caddy and no HTTPS: the API answers on <a href="http://localhost:8000">localhost:8000</a>, and the React app runs from its own dev server.</li>
<li>nginx serves {c("public/")} straight from the project folder. PHP runs the copy built into its image, so a PHP change needs {c("docker compose up -d --build")}; reading code through a shared folder is slow on Windows and macOS.</li>
<li>MariaDB is published on port 3306 (or {c("DB_HOST_PORT")}) so you can connect with a database client. Like phpMyAdmin, it listens on {c("127.0.0.1")} only, so other computers on the network can't reach it.</li>
</ul>
{note(f"The local stack also starts phpMyAdmin on <a href='http://localhost:8080'>localhost:8080</a>, for looking at the database while you work. It's a tool, not part of the system, so the diagrams leave it out.", "tip")}
''', wide=True)

page("architecture-virtualmin.html", f'''
<p>Not every server runs Docker. Many hosting companies and schools give you a plain Linux server with <a href="https://www.virtualmin.com/">Virtualmin</a>, a web control panel built on top of Webmin. Apache, PHP and MariaDB are then installed directly on the operating system (on <i>bare metal</i>, people say, even when the server is a VPS), and you manage them from your browser instead of the command line.</p>
<p>The outside of the system stays the same as on the <a href="architecture-docker.html">Docker page</a>. Only the inside of the API server changes.</p>
{h2("the-system", "The system")}
{VIRTUALMIN_DIAGRAM}
<p>Follow the same worker who scans an item:</p>
<ol class="steps">
<li>They open the InSystem app. The browser downloads the React app from <b>Vercel</b>, which hosts the built frontend.</li>
<li>The app sends its requests over HTTPS to the <b>server</b>, with the JWT in the {c("Authorization")} header.</li>
<li><b>Apache</b> receives them. It handles HTTPS itself, with a certificate Virtualmin got from Let's Encrypt, and finds the site by its domain name. The {c(".htaccess")} files send the request to {c("public/index.php")}.</li>
<li>Apache hands the request to <b>PHP-FPM</b>, where the Slim app runs. The app reads and writes <b>MariaDB</b>, which runs on the same machine and can't be reached from outside.</li>
<li>As before, emails go out through an <b>SMTP server</b> and files go to <b>Firebase Storage</b>.</li>
</ol>
<p>Admins open the admin panel from {c("public/")}, served by Apache this time. <b>cron</b> calls {c("POST /api/tasks/reminders")} once a day. The code gets onto the server when you upload it from <b>your computer</b> with FileZilla over SFTP.</p>
{h2("parts", "What each part does")}
<div class="tbl"><table>
<thead><tr><th>Part</th><th>Job</th></tr></thead>
<tbody>
<tr><td>Vercel</td><td>Hosts the built React app, the InSystem frontend</td></tr>
<tr><td>Virtualmin</td><td>The control panel, at {c("https://your-server:10000")}. It creates <i>virtual servers</i> (one per domain, each with its own Linux user, home folder, website and database) and sets up Apache, PHP, MariaDB and certificates for them</td></tr>
<tr><td>Apache</td><td>The web server facing the internet on port 443. It serves the files in {c("public/")} (admin panel, Swagger UI) and passes every other request to PHP</td></tr>
<tr><td>PHP-FPM</td><td>Runs {c("public/index.php")}, the Slim app. Virtualmin gives every virtual server its own PHP-FPM pool, so one site can't read another's files</td></tr>
<tr><td>MariaDB</td><td>The database, installed as a system service. Virtualmin creates the database and its user. No port is open to the internet</td></tr>
<tr><td>Code in public_html</td><td>The project files, uploaded into the virtual server's {c("public_html")} folder</td></tr>
<tr><td>cron</td><td>Starts the daily task reminders</td></tr>
<tr><td>SMTP server</td><td>An outside mail service that delivers the emails the API sends ({c("EMAIL_*")} settings). Virtualmin can run its own mail server too, but the API doesn't use it</td></tr>
<tr><td>Firebase Storage</td><td>Keeps uploaded pictures and QR codes ({c("BUCKET_URL")})</td></tr>
<tr><td>Your computer</td><td>Where you build the project and upload it with FileZilla</td></tr>
</tbody></table></div>
{h2("setting-it-up", "Setting it up")}
<p>Virtualmin supports, among others, Ubuntu 24.04 LTS, Debian 12 and Rocky Linux or AlmaLinux 8 to 10 (see its <a href="https://www.virtualmin.com/docs/os-support/">OS support</a> page). Once it is installed, the steps are:</p>
<ol class="steps">
<li><b>Create a virtual server</b> for the API's domain, for example {c("api.example.com")}. Virtualmin makes a Linux user, a home folder such as {c("/home/example")} with a {c("public_html")} folder inside, an Apache site and, if you tick it, a database.</li>
<li><b>Choose PHP 8.2</b> for the site under <i>Web Configuration › PHP Options</i>. PHP-FPM is Virtualmin's default way of running PHP. The app needs the {c("gd")} and {c("pdo_mysql")} extensions.</li>
<li><b>Get a certificate</b>: <i>Manage Virtual Server › Setup SSL Certificate › SSL Providers</i>, pick Let's Encrypt, click <i>Request Certificate</i> and turn on automatic renewal. Certificates are valid for 90 days, so renewal matters.</li>
<li><b>Build and upload the code.</b> Run {c("bin/build.sh")} as described in <a href="deploy-build-script.html">With the build script</a>, then connect with FileZilla over SFTP (port 22, the virtual server's user and password) and upload the contents of {c("build/")} into {c("public_html")}.</li>
<li><b>Import the database</b>: upload your SQL dump and import it into the database Virtualmin created.</li>
<li><b>Add the reminder job</b> in <i>Webmin › System › Scheduled Cron Jobs</i>: once a day, as the virtual server's user, a command such as {c("curl -s -X POST https://api.example.com/api/tasks/reminders")}.</li>
</ol>
<p>The uploaded {c(".env")} needs the production values: the database name, user and password from Virtualmin, {c("MAIN_URL_BE")} and {c("MAIN_URL_FE")} (the Vercel address, used for CORS), {c("IS_DEV=false")}, and {c("LOCAL_STORAGE_URL")} pointing at the real {c("public/")} folder, for example {c("/home/example/public_html/public/")}. {c("firebase.json")} goes next to it.</p>
{note(f"The site works only if Apache reads the two {c('.htaccess')} files (<a href='local-setup.html#apache'>shown here</a>): the root one forwards everything into {c('public/')}, so the rest of the code stays out of reach, and both pass the {c('Authorization')} header on to PHP. If every route returns 404, or every protected route returns 401, check that first.", "warn")}
{h2("compared-with-docker", "Compared with Docker")}
<div class="tbl"><table>
<thead><tr><th></th><th>With Docker</th><th>With Virtualmin</th></tr></thead>
<tbody>
<tr><td>Web server and HTTPS</td><td>Caddy in front, nginx inside the stack</td><td>Apache does both</td></tr>
<tr><td>How PHP, MariaDB and the web server get there</td><td>Containers, described in {c("compose.yaml")}, built from the {c("Dockerfile")}</td><td>Installed on the system, set up through Virtualmin</td></tr>
<tr><td>How code gets there</td><td>The server pulls it with Git</td><td>You build it and upload it with FileZilla</td></tr>
<tr><td>Same as on your computer?</td><td>Yes, the same containers</td><td>Close, but the versions are whatever the server has installed</td></tr>
<tr><td>Managing it</td><td>The command line over SSH</td><td>Mostly clicks in a web panel</td></tr>
<tr><td>Several sites on one server</td><td>Possible, but you wire it up yourself</td><td>What it's made for: one virtual server per domain</td></tr>
</tbody></table></div>
<p>Neither is better in general. Docker gives you exactly what you tested at home, while Virtualmin is friendlier if you don't want to learn Docker, or if the server already hosts other sites.</p>
''', wide=True)

page("basic-slim-setup.html", f'''
<img class="inline-logo" src="img/slim.png" alt="Slim, a micro framework for PHP">
<p>Slim is a small framework that does two things well: it routes HTTP requests to your code and runs middleware around them. Everything else, like the database or email, we add ourselves.</p>
{h2("what-this-covers", "What this covers")}
{chapter([("slimphp-installation.html","slim","Install Slim and write the first route."),("project-structure.html","box","Where each kind of file lives."),("decoupling.html","php","Move middleware and routes out of index.php."),("layers.html","braces","Controllers, services, repositories and the DI container.")])}
''')

page("slimphp-installation.html", f'''
{h2("1-install", "1. Install dependencies")}
<p>Install Slim and a PSR-7 implementation (the objects that represent requests and responses) with Composer:</p>
{code("bash", "composer require slim/slim:\"4.*\"\ncomposer require slim/psr7")}
{h2("2-htaccess", "2. Send every request to index.php")}
<p>A Slim app has a single entry point, {c("public/index.php")}. On Apache two small {c(".htaccess")} files take care of that; they are shown in <a href="local-setup.html#apache">Running without Docker</a>. With Docker, nginx does the same job.</p>
{h2("3-first-route", "3. Write the first lines")}
<p>In {c("public/index.php")}, load Composer's autoloader, create the app, add the basic middleware and one route:</p>
{code("php", '''<?php
use Psr\\Http\\Message\\ResponseInterface as Response;
use Psr\\Http\\Message\\ServerRequestInterface as Request;
use Slim\\Factory\\AppFactory;
use Selective\\BasePath\\BasePathMiddleware;

require __DIR__ . '/../vendor/autoload.php';

$app = AppFactory::create();

$app->addBodyParsingMiddleware();
$app->add(new BasePathMiddleware($app));
$app->addRoutingMiddleware();
$app->addErrorMiddleware(true, false, false);

$app->get('/', function (Request $request, Response $response) {
    $response->getBody()->write('Hello World');
    return $response;
});

$app->run();''')}
<p>Open the site and you'll see Hello World. That's a complete Slim app.</p>
{h2("4-why-split", "4. Why we don't stop here")}
<p>This works, but a real API has many middleware and dozens of routes (this project has more than sixty). Kept in one file, it quickly becomes hard to read. The next pages show how we split it up.</p>
''')

TREE = '''root/
├── app/
│   ├── config/         routes.php, config.php, error handlers
│   └── middleware/     base, cors, authorization, error; role, company, throttle (per route)
├── bin/                build.sh for deployment
├── docker/             nginx config, MariaDB init folder
├── docs/               this documentation
├── public/             the only folder visible on the web
│   ├── dash/           admin panel: sign-in, dashboard, their assets
│   ├── swagger/        Swagger UI
│   ├── .htaccess
│   └── index.php
├── src/
│   ├── Controllers/
│   ├── Interfaces/
│   ├── Models/
│   ├── Providers/
│   ├── Repositories/
│   ├── Services/
│   └── Utilities/
├── templates/          email and PDF templates
├── tests/              PHPUnit tests
├── vendor/             installed by Composer
├── .env.example
├── compose.yaml        production Docker stack
├── compose.dev.yaml    development Docker stack
├── Dockerfile
└── composer.json'''
page("project-structure.html", f'''
{code("text", TREE, "Project tree")}
{h2("breakdown", "Breakdown")}
<div class="tbl"><table><tbody>
<tr><td>{c("app/")}</td><td>Application setup: routes, settings and middleware, each in its own PHP file</td></tr>
<tr><td>{c("bin/")}</td><td>Command line scripts, such as the deployment build</td></tr>
<tr><td>{c("docker/")}</td><td>Configuration for the Docker containers</td></tr>
<tr><td>{c("public/")}</td><td>Everything a browser may load directly. The web server points here</td></tr>
<tr><td>{c("src/")}</td><td>All the PHP classes: the actual application code</td></tr>
<tr><td>{c("templates/")}</td><td>HTML for emails and the task report PDF</td></tr>
<tr><td>{c("tests/")}</td><td>Unit tests</td></tr>
<tr><td>{c("vendor/")}</td><td>Packages installed by Composer. Not committed</td></tr>
</tbody></table></div>
{note(f"Only {c('public/')} should be reachable from the web. Keeping {c('src/')}, {c('.env')} and the rest outside of it means nobody can download your code or secrets.")}
{h2("autoloading", "Autoloading")}
<p>Each folder in {c("src/")} is a namespace. {c("composer.json")} maps them, so Composer can find any class without a {c("require")}:</p>
{code("json", '''"autoload": {
    "psr-4": {
        "Controllers\\\\": "./src/Controllers",
        "Services\\\\": "./src/Services",
        "Repositories\\\\": "./src/Repositories",
        "Utilities\\\\": "./src/Utilities"
    }
}''', "composer.json")}
<p>After adding a new folder, run {c("composer dump-autoload")}.</p>
''')

page("decoupling.html", f'''
<p>Let's split the single {c("index.php")} from the installation page into small files with one job each.</p>
{h2("1-middleware", "1. Middleware in its own files")}
<p>Create {c("app/middleware/")} and give each middleware a file that returns a function. This is {c("base.php")}:</p>
{code("php", src("app/middleware/base.php"), "app/middleware/base.php")}
<p>The project has three more: {c("cors.php")} allows requests only from the frontend address, {c("authorization.php")} checks the JWT, and {c("error.php")} turns errors into JSON responses.</p>
{h2("2-routes", "2. Routes in their own file")}
<p>Routes go to {c("app/config/routes.php")}. Instead of functions, each route now points to a method of a controller class:</p>
{code("php", '''use Slim\\App as Slim;
use Controllers\\WebAPIController as API;

return function (Slim $app) {
    $app->get('/api/rooms/{room_id}/items', [API::class, 'getItemsByRoom']);
    $app->post('/api/auth/login', [API::class, 'loginUser']);
    // ...
};''', "app/config/routes.php")}
{h2("3-index", "3. What's left in index.php")}
<p>{c("index.php")} now only loads things and wires them together:</p>
{code("php", '''$app = AppFactory::create();

$base = require '../app/middleware/base.php';
$base($app);

$cors = require '../app/middleware/cors.php';
$cors($app);

$jwtAuth = require '../app/middleware/authorization.php';
$jwtAuth($app);

$errorHandler = require '../app/middleware/error.php';
$errorHandler($app);

$routes = require '../app/config/routes.php';
$routes($app);

$app->run();''', "public/index.php")}
{h2("4-order", "4. The order matters")}
<p>Slim runs middleware like layers of an onion: the one added last is the outermost and sees the request first. So a request passes them in reverse order:</p>
{pipe([("browser","Request",""),("shield","Error handler","catches everything below"),("jsonwebtokens","JWT check","rejects missing tokens"),("browser","CORS","checks the origin"),("slim","Routing","picks the controller")])}
<p>You can read more in Slim's guide to the <a href="https://www.slimframework.com/docs/v4/concepts/life-cycle.html">application life cycle</a> and <a href="https://www.slimframework.com/docs/v4/concepts/middleware.html">middleware</a>.</p>
''')

page("layers.html", f'''
<p>A route could talk to the database directly, but then validation, SQL and response formatting would all be mixed together. We split the work into layers, and every domain (users, companies, rooms, items, teams, tasks and so on) follows the same pattern.</p>
{pipe([("slim","Route","routes.php"),("braces","Controller","reads the request"),("cog","Service","validates, decides"),("table","Repository","runs the SQL"),("mariadb","Database","MariaDB")])}
{h2("controller", "Controller")}
<p>{c("WebAPIController")} has one method per route. It takes what it needs from the request and passes it on, nothing more:</p>
{code("php", '''public function getItemsByRoom(Request $request, Response $response, array $args): Response
{
    $room_id = (int)$args['room_id'];
    $resp = $this->itemServices->getItemsByRoom($room_id);
    $response->getBody()->write(json_encode($resp));
    return $response->withHeader('Content-type', 'application/json');
}''', "src/Controllers/WebAPIController.php")}
{h2("service", "Service")}
<p>Services hold the rules: they validate input with {c("ValidatorUtility")}, combine several repositories when needed and build the response array with {c("status")}, {c("message")} and {c("description")}.</p>
{h2("repository", "Repository")}
<p>Repositories contain only SQL, one method per query, using PDO prepared statements:</p>
{code("php", '''public function getItemsByRoom(int $room_id): ?array
{
    $dbConn = $this->dbController->openConnection();
    $sql = "SELECT item_id, item_name, serial_no FROM items WHERE room_id = :room_id";
    $stmt = $dbConn->prepare($sql);
    $stmt->bindParam(':room_id', $room_id, PDO::PARAM_INT);
    $stmt->execute();
    return $stmt->fetchAll(PDO::FETCH_ASSOC);
}''', "src/Repositories/ItemsRepository.php")}
{note(f"The tasks repository is spelled {c('TaksRepository')}. Use that name instead of creating a second one.", "tip")}
{h2("di-container", "Dependency injection")}
<p>Nobody writes {c("new ItemsServices(new ItemsRepository(...))")} by hand. The PHP-DI container reads the type hints in each constructor and builds the objects for us. Only classes that need special setup, like Firebase, get a provider in {c("src/Providers/")}.</p>
{h2("authorization", "Who needs a token")}
<p>Every route under {c("/api")} needs a JWT, sent as {c("Authorization: Bearer <token>")}. You get one from {c("POST /api/auth/login")}, or {c("POST /api/auth/admin/login")} for admins. The exceptions are listed in {c("app/config/config.php")}:</p>
{code("php", '''$ignorePath = [
    "/api/auth",
    "/api/tasks/reminders"
];''', "app/config/config.php")}
<p>A valid token is not enough for every route. The token also carries a {c("role")}: {c("admin")}, {c("employer")} or {c("worker")}. Routes that only some roles may use get a role check from {c("app/middleware/role.php")} in {c("routes.php")}, which answers 403 to everyone else. Admins may call everything.</p>
{code("php", '''$role = require __DIR__ . '/../middleware/role.php';
$admin = $role('admin');
$employer = $role('admin', 'employer');

$app->get('/api/logs', [API::class, 'getAllLogs'])->add($admin);
$app->post('/api/rooms', [API::class, 'addRoom'])->add($employer);''', "app/config/routes.php")}
<p>The role alone isn't enough either: an employer of one company must not touch another company's rooms by changing an id in the URL. The company check in {c("app/middleware/company.php")} looks up the company of every id in the request (path, query string and body) and answers 403 unless it is the caller's own company. Admins skip this check.</p>
{code("php", '''$companyAccess = require __DIR__ . '/../middleware/company.php';
$company = $companyAccess($app->getContainer()->get(AccessRepository::class));

$app->delete('/api/rooms/{room_id}', [API::class, 'deleteRoom'])->add($company)->add($employer);''', "app/config/routes.php")}
<p>The two login routes also carry {c("app/middleware/throttle.php")}, which slows down password guessing. After 5 wrong passwords for one e-mail from one IP address, or 20 failed logins from one IP address, within 15 minutes, the API answers {c("429 Too Many Requests")} with a {c("Retry-After")} header. It counts per IP address on purpose: a lock on the account alone would let anyone lock a real user out just by typing wrong passwords for them.</p>
{note("Hiding a page in the frontend doesn't protect anything: anyone can send the request to the API directly. The check has to happen on the server, and the role must come from the token, never from a parameter in the request.", "warn")}
{h2("new-endpoint", "Adding an endpoint")}
<ol class="steps">
<li>Add the route to {c("routes.php")}. Paths are lowercase, kebab-case and plural, with ids in the path, like {c("/api/rooms/{room_id}/items")}.</li>
<li>Add the method to {c("WebAPIController")}, with its Swagger annotation (see <a href="swagger-php.html">SwaggerPHP step by step</a>).</li>
<li>Put the logic in the service and the query in the repository.</li>
<li>If only some roles may call it, add {c("->add($admin)")} or {c("->add($employer)")} to the route. If it reads or changes company data, add {c("->add($company)")} before that.</li>
<li>Only if the route must work without logging in, add it to {c("$ignorePath")}.</li>
</ol>
''')

page("api-documentation.html", f'''
<p>An API is only as useful as its documentation. Ours is written as annotations next to the code and shown in Swagger UI, where you can also try every request.</p>
{pipe([("php","Annotations","in WebAPIController"),("openapiinitiative","OpenAPI spec","GET /openapi.json"),("swagger","Swagger UI","/swagger/")])}
{h2("what-this-covers", "What this covers")}
{chapter([("swagger-php.html","openapiinitiative","Write annotations and serve the spec from Slim."),("swagger-ui.html","swagger","Log in, try requests and search endpoints.")])}
<p>The complete list of routes, and how old route names map to the new ones, is in the <a href="{README_API}">README</a>.</p>
''')

page("swagger-php.html", f'''
{h2("1-install", "1. Install dependencies")}
{code("bash", "composer require zircote/swagger-php\ncomposer require doctrine/annotations")}
<p>swagger-php reads PHPDoc comments and builds an OpenAPI document from them. It needs {c("doctrine/annotations")} to understand the {c("@OA")} tags; without it the scan finds nothing, even when everything else is right.</p>
{h2("2-describe-api", "2. Describe the API")}
<p>Above the {c("WebAPIController")} class we describe the API as a whole: its name and version, the server address and how to log in:</p>
{code("php", '''use OpenApi\\Annotations as OA;

/**
 * @OA\\Info(title="Inventory management system API", version="1.1.0")
 * @OA\\Server(url=MAIN_URL, description="API server")
 * @OA\\SecurityScheme(
 *     securityScheme="bearerAuth",
 *     type="http",
 *     scheme="bearer",
 *     bearerFormat="JWT"
 * )
 */
class WebAPIController { /* ... */ }''')}
{h2("3-annotate", "3. Annotate each endpoint")}
<p>Every controller method gets an annotation right above it. Always fill in both {c("summary")} (a short title) and {c("description")} (what it does):</p>
{code("php", '''/**
 * @OA\\Get(
 *     path="/api/rooms/{room_id}/items",
 *     operationId="getItemsByRoom",
 *     summary="List items in a room",
 *     description="Returns all items in the given room.",
 *     tags={"Items"},
 *     @OA\\Parameter(name="room_id", in="path", required=true, @OA\\Schema(type="string")),
 *     @OA\\Response(response="200", description="Items in the room"),
 *     security={{"bearerAuth": {}}}
 * )
 */
public function getItemsByRoom(Request $request, Response $response, array $args): Response''')}
{note("Keep each annotation next to its method. When they live in a separate file, they drift apart from the code.", "tip")}
{h2("4-serve", "4. Serve the spec from Slim")}
<p>One route turns the annotations into JSON:</p>
{code("php", '''$app->get('/openapi.json', [API::class, 'getOpenApiSpec']);   // live spec for Swagger UI''')}
<p>{c("/openapi.json")} calls {c("OpenApi\\Generator::scan()")} on {c("src/")}. A scan takes a couple of seconds, so the result is saved to {c("public/swagger/openapi.json")} and rebuilt only when a PHP file in {c("src/")} is newer than that file. That way Swagger UI always shows the code as it is now, and the copy in the repository stays up to date without a separate step.</p>
{code("php", '''$openapi = Generator::scan([$srcDir])->toJson();
file_put_contents($specFile, $openapi, LOCK_EX);''')}
{note("Don't add a public route that forces a rebuild. Anyone could call it over and over, and each call makes the server scan the code and write a file. Rebuilding only when the code changed gives the same result without that risk.", "warn")}
{h2("5-swagger-ui", "5. Point Swagger UI to the spec")}
<p>Swagger UI's files live in {c("public/swagger/")}. In {c("swagger-initializer.js")}, the {c("url")} option points to our route instead of the example Petstore API:</p>
{code("php", '''window.ui = SwaggerUIBundle({
    url: new URL("../openapi.json", window.location.href).href,
    dom_id: "#swagger-ui",
    displayRequestDuration: true,
    filter: true,
});''', "public/swagger/swagger-initializer.js")}
{h2("possible-errors", "Possible errors")}
<p><b>Required @OA\\Info() not found.</b> The scan didn't reach the controller, or the class can't be autoloaded. Check the namespace and run {c("composer dump-autoload")}.</p>
<p><b>Unable to merge @OA\\Get.</b> Two annotations use the same path and method. Check their {c("path")}.</p>
<p><b>Skipping unknown \\SomeClass.</b> A class used in an annotation can't be found. See the <a href="https://zircote.github.io/swagger-php/guide/faq.html">swagger-php FAQ</a>.</p>
{h2("references", "References")}
<p><a href="https://zircote.github.io/swagger-php/">swagger-php guide</a>, <a href="https://zircote.github.io/swagger-php/reference/annotations.html">annotation reference</a>, <a href="https://swagger.io/tools/swagger-ui/">Swagger UI</a>.</p>
''')

page("swagger-ui.html", f'''
<p>With the stack running, open <a href="http://localhost:8000/swagger/">localhost:8000/swagger/</a>. Every endpoint is listed by topic, with its parameters, request body and possible responses.</p>
{h2("1-log-in", "1. Log in")}
<p>Most endpoints need a token. Open {c("POST /api/auth/login")}, click <b>Try it out</b>, enter an email and password and click <b>Execute</b>. Copy the token from the response, click <b>Authorize</b> at the top of the page and paste it. From now on Swagger sends it with every request.</p>
{h2("2-try", "2. Try a request")}
<p>Open any endpoint, click <b>Try it out</b>, fill in the parameters and <b>Execute</b>. Below the response you'll see how long the request took, for errors too.</p>
{h2("3-search", "3. Find an endpoint")}
<p>The search box at the top matches paths, methods, summaries and descriptions. Several words narrow it down: {c("post users")} shows the POST endpoints for users.</p>
{h2("upgrading", "Upgrading Swagger UI")}
<p>Download a new release from <a href="https://github.com/swagger-api/swagger-ui/releases">GitHub</a> and copy the files from its {c("dist/")} folder into {c("public/swagger/")}, but keep our {c("swagger-initializer.js")}: it contains the search and timing additions. Then raise the {c("?v=")} numbers in {c("index.html")} so browsers load the new files. The project currently uses version 5.36.0.</p>
''')

def shot(src_, alt, caption, width=None):
    w = f' style="max-width:{width}px"' if width else ""
    return f'<figure class="shot"><img src="img/{src_}" alt="{E(alt)}" loading="lazy"{w}><figcaption>{caption}</figcaption></figure>'

page("dashboard.html", f'''
<p>The API comes with a small control panel for admins. It is a small static site in {c("public/dash/")}, served by the same nginx or Apache as the API, so it needs no build step and no extra server. In one place, an admin gets their API token, tries the endpoints in Swagger UI and opens the docs, the database and the app.</p>
{pipe([("lock","Sign in","/dash/login/"),("jsonwebtokens","Admin JWT","POST /api/auth/admin/login"),("browser","sessionStorage","kept for this tab"),("layout","Dashboard","/dash/")])}
{h2("signing-in", "Signing in")}
{shot("dashboard-login.webp", "The admin sign-in page: an isometric warehouse illustration on the left and the sign-in form on the right", "The sign-in page at <code>/login</code>.")}
<p>Open <a href="http://localhost:8000/dash/login/">localhost:8000/dash/login/</a> (or just <a href="http://localhost:8000/">localhost:8000</a>, which redirects there) and sign in with an admin account. Admins are stored in the {c("admins")} table, separately from workers, so a worker's email and password won't work here; workers use the InSystem app.</p>
<p>The page sends the form to {c("POST /api/auth/admin/login")} and keeps the returned JWT in the browser's {c("sessionStorage")} under {c("token")}. That storage belongs to one tab: closing the tab signs you out, and a second tab asks you to sign in again. If you open {c("/login")} while still signed in, it takes you straight to the dashboard.</p>
<p>The token is valid for 8 hours. The dashboard checks it once a minute and sends you back to the sign-in page when it runs out.</p>
{h2("layout", "Layout")}
<p>The sidebar on the left stays put; the area to its right shows the page you picked. The sidebar is grouped by what the links open:</p>
<div class="tbl"><table>
<thead><tr><th>Group</th><th>Item</th><th>Opens</th></tr></thead>
<tbody>
<tr><td>Main</td><td>Overview</td><td>Your token and shortcuts, inside the panel</td></tr>
<tr><td></td><td>API reference</td><td>Swagger UI, inside the panel</td></tr>
<tr><td>Docs</td><td>Project docs</td><td>This site on GitHub Pages, in a new tab</td></tr>
<tr><td></td><td>Legacy docs</td><td>The older Writerside docs in {c("public/docs/")}</td></tr>
<tr><td>Infrastructure</td><td>phpMyAdmin</td><td>The phpMyAdmin container on port 8080</td></tr>
<tr><td>Apps</td><td>InSystem app</td><td>The React frontend, at the address in the token's {c("aud")} claim ({c("MAIN_URL_FE")})</td></tr>
</tbody></table></div>
<p>Items that leave the panel open in a new tab and show a small arrow when you point at them. The address bar remembers the current page ({c("#overview")} or {c("#swagger")}), so reloading keeps you where you were. Your email and the sign-out button are at the bottom of the sidebar.</p>
{h2("overview", "Overview")}
{shot("dashboard-overview.webp", "The Overview page: the sidebar on the left, the API token card with a Copy button, and three shortcut cards", "Overview, the page the panel opens on.")}
<p>The <b>API token</b> card shows your JWT with its middle hidden. <b>Copy</b> puts the whole token on the clipboard, also on plain HTTP servers where the browser's clipboard API isn't allowed. Below it you see when the token was issued and how long it has left; the dot turns amber in the last 30 minutes.</p>
<p>The three cards underneath are shortcuts to the API reference, these docs and the InSystem app.</p>
{h2("api-reference", "API reference")}
{shot("dashboard-api-reference.webp", "The API reference page: Swagger UI inside the control panel, with the endpoint search box and the FirebaseStorage endpoints", "Swagger UI inside the panel.")}
<p>This is the same Swagger UI as at {c("/swagger/")} (see <a href="swagger-ui.html">Using Swagger UI</a>), shown inside the panel. It loads the live spec from {c("/openapi.json")}, so it always matches the code. That route keeps {c("public/swagger/openapi.json")} up to date as its cache: in the repository when the API runs from your folder, inside the container when it runs in Docker.</p>
<p>To call protected endpoints, copy your token on the Overview, click <b>Authorize</b> in Swagger UI and paste it.</p>
{h2("signing-out", "Signing out")}
{shot("dashboard-sign-out.webp", "The sign-out dialog with Cancel and Sign out buttons", "Signing out asks first.", 400)}
<p>The button next to your email asks before signing you out. <b>Cancel</b>, {c("Esc")} or a click outside the dialog closes it. <b>Sign out</b> removes the token from the tab and goes back to {c("/dash/login/")}.</p>
{note("A JWT can't be withdrawn: signing out only forgets it in this browser. Anyone who copied the token can use it until it expires, so treat it like a password.", "warn")}
{h2("files", "Files")}
<div class="tbl"><table><tbody>
<tr><td>{c("public/dash/login/index.html")}</td><td>The sign-in page, including the warehouse illustration, which is drawn by a small script</td></tr>
<tr><td>{c("public/dash/index.html")}</td><td>The sidebar, the sign-out dialog and the frame the pages load into</td></tr>
<tr><td>{c("public/dash/homepage.html")}</td><td>The Overview page</td></tr>
<tr><td>{c("public/dash/assets/admin.css")}</td><td>Colours, fonts and buttons shared by all of them</td></tr>
<tr><td>{c("public/dash/assets/admin.js")}</td><td>{c("AdminSession")}: reads, saves and clears the token, and decodes its payload</td></tr>
<tr><td>{c("public/dash/assets/login.*")}, {c("dashboard.*")}, {c("homepage.*")}</td><td>Each page's own script and styles; the icon is here too</td></tr>
<tr><td>{c("public/dash/.htaccess")}</td><td>The Content-Security-Policy header on Apache (on Docker it is in {c("docker/nginx/default.conf")})</td></tr>
</tbody></table></div>
{h2("csp", "Content-Security-Policy")}
<p>The panel holds the admin token, so a script injected into it could steal it. The server sends a Content-Security-Policy with the panel's pages that lets the browser run only scripts and styles from this site (plus Google Fonts), load frames only from this site, and refuses to show the panel inside another site's frame. Scripts typed straight into the HTML ({c("<script>...</script>")}, {c('onclick="..."')}) are blocked too.</p>
<p>That is why no page has inline code: each one loads its own {c(".js")} and {c(".css")} from {c("public/dash/assets/")}. Keep it that way. A new page gets its own files there, and a new outside source (another font service, a script from a CDN) must be added to the policy in {c("docker/nginx/default.conf")} and in {c("public/dash/.htaccess")}, or the browser blocks it and reports it in the console.</p>
{h2("changing-it", "Adding a page or a link")}
<p>Two objects at the top of {c("public/dash/assets/dashboard.js")} decide what the sidebar does:</p>
{code("js", '''const LINKS = {
    docs: "https://bxstefan.github.io/inventory-system-backend/",
    legacy: "/docs/",
    pma: `${location.protocol}//${location.hostname}:8080/`,
    app: session?.aud || "http://localhost:3000",
};
const VIEWS = {
    overview: { src: "homepage.html", title: "Overview" },
    swagger: { src: "/swagger/", title: "API reference" },
};''', "public/dash/assets/dashboard.js")}
<ul>
<li><b>A link to another site:</b> add an {c('<a class="nav-item">')} to the sidebar and set its {c("href")} from a new {c("LINKS")} entry, like the existing ones.</li>
<li><b>A page inside the panel:</b> add an HTML file next to {c("homepage.html")} with its script and styles in {c("public/dash/assets/")}, a {c("VIEWS")} entry pointing to it, and a sidebar button with a matching {c("data-view")}.</li>
<li><b>phpMyAdmin on another port:</b> if you set {c("PMA_HOST_PORT")} in {c(".env")}, change {c("8080")} in the {c("pma")} link too.</li>
</ul>
''')

page("deployment.html", f'''
<p>There are two ways to put the API on a server. Pick the one that matches the server you have.</p>
{h2("what-this-covers", "What this covers")}
{chapter([("deploy-build-script.html","apache","Shared hosting with PHP and Apache: build a clean copy and upload it."),("build-script.html","box","Every line of bin/build.sh explained."),("deploy-docker.html","docker","Your own Linux server: pull with Git and run the same containers as at home.")])}
{h2("which-one", "Which one should I use?")}
<div class="tbl"><table>
<thead><tr><th></th><th>With the build script</th><th>With Docker on a VPS</th></tr></thead>
<tbody>
<tr><td>Server</td><td>Shared hosting with PHP 8.2, Apache and MySQL</td><td>Any Linux server you can SSH into</td></tr>
<tr><td>How code gets there</td><td>You build {c("build/")} and upload it by FTP or SFTP</td><td>The server pulls it with Git</td></tr>
<tr><td>Database</td><td>The host's MySQL or MariaDB</td><td>The MariaDB container</td></tr>
<tr><td>Updating</td><td>Build and upload again</td><td>{c("git pull")} and rebuild the containers</td></tr>
</tbody></table></div>
<p>If your school or host gives you a hosting account with a control panel, use the build script. If you rent a small VPS, Docker is simpler in the long run, because the server runs exactly what you tested locally.</p>
''')

page("deploy-build-script.html", f'''
<p>You don't want to upload your whole development folder to a server: tests, Docker files and dev packages don't belong there. {c("bin/build.sh")} packs a clean copy into {c("build/")}, ready to upload to shared hosting.</p>
{pipe([("file","Copy files","app, public, src…"),("composer","composer install","without dev packages"),("cog","Rewrite .env","production values"),("upload","Upload","FTP, SFTP…")])}
{h2("1-build-vars", "1. Set the production values")}
<p>The server has a different database and different addresses. Copy {c("bin/example.build-vars.sh")} to {c("bin/build-vars.sh")} (it's ignored by Git) and fill it in:</p>
{code("bash", """ENV_DB_USER="DB_USER"            # name of the variable in .env
NEW_DB_USER="production_user"    # value for the server

ENV_URL_FE="MAIN_URL_FE"
NEW_URL_FE="https://your-frontend.example\"""", "bin/build-vars.sh")}
{note(f"The {c('ENV_')} names must match the names in {c('.env')} exactly, or the value won't be replaced.")}
{h2("2-run", "2. Run the build")}
<p>Run the script from inside {c("bin/")}, because it moves one folder up before copying:</p>
{code("bash", "cd bin" + chr(10) + "./build.sh")}
{h2("3-upload", "3. Upload")}
<p>When the script prints <i>Project is ready for deployment</i>, {c("build/")} holds everything the server needs. Upload its contents into your site's folder (often {c("public_html")}) with FTP or SFTP. The root {c(".htaccess")} forwards every request into {c("public/")}, so the rest of the code stays out of reach.</p>
{h2("4-database", "4. Create the database")}
<p>Create a database and a user in the hosting control panel, use the same names and password you put in {c("build-vars.sh")}, and import your SQL dump with phpMyAdmin. Open {c("/swagger/")} on your domain to check that everything works.</p>
{note(f"Want to know what every line of the script does, or write one like it yourself? Read <a href='build-script.html'>Build script step by step</a>.", "tip")}
''')

page("deploy-docker.html", f'''
<p>On a VPS you run the same Docker stack as on your own machine. The server pulls the code with Git, Docker runs nginx, PHP and MariaDB, and Caddy in front of it takes care of HTTPS. No CI pipelines, no extra services: a plain Linux server.</p>
{pipe([("git","Git","pulls the code"),("ubuntu","Ubuntu server","your VPS"),("docker","Docker Compose","nginx, PHP, MariaDB"),("caddy","Caddy","HTTPS on port 443"),("browser","Users","api.example.com")])}
<p>The examples use Ubuntu 24.04 and the address {c("api.example.com")}; replace it with your own domain.</p>
{h2("1-server", "1. Prepare the server")}
<p>Rent a small VPS (1 CPU and 2 GB of RAM are plenty) and point your domain at it: add an {c("A")} record for {c("api.example.com")} with the server's IP address. Then log in:</p>
{code("bash", "ssh your-user@api.example.com")}
{h2("2-install", "2. Install Docker, Git and Caddy")}
{code("bash", """sudo apt update
sudo apt install -y git caddy
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER""")}
<p>The last line lets you run {c("docker")} without {c("sudo")}. Log out and back in for it to take effect.</p>
{h2("3-clone", "3. Get the code")}
{code("bash", """git clone https://github.com/bxStefan/inventory-system-backend.git
cd inventory-system-backend""")}
{h2("4-configure", "4. Add the settings and secrets")}
<p>Create {c(".env")} on the server, the same way as <a href="docker.html#2-create-env">locally</a>, but with production values:</p>
{code("ini", """IS_DEV=false
MAIN_URL_BE=https://api.example.com
MAIN_URL_FE=https://app.example.com
DB_HOST=mariadb
DB_USER=inventory
DB_PASSWORD=a-long-random-password""")}
<p>Leave out the {c("COMPOSE_FILE")} line from {c(".env.example")}: without it Docker Compose uses {c("compose.yaml")}, the production stack. {c("firebase.json")} and the database dump are not in Git, so copy them from your computer:</p>
{code("bash", """scp firebase.json your-user@api.example.com:inventory-system-backend/
scp dump.sql your-user@api.example.com:inventory-system-backend/docker/mariadb/init/""")}
{note(f"Set {c('IS_DEV=false')}. Otherwise error responses show file paths and code details to anyone.", "warn")}
{h2("5-stack", "5. What the production stack does")}
<p>{c("compose.yaml")} is made for a public server. Compared with the development stack:</p>
<ul>
<li>nginx and PHP run from images built from the repository. The only files they read from the server's folder are {c(".env")} and {c("firebase.json")}.</li>
<li>The API is published on {c("127.0.0.1:8000")} only, so it is reachable just through Caddy, which adds HTTPS. Docker opens published ports past the firewall, so this address matters.</li>
<li>The database is not published at all, and phpMyAdmin only starts when you ask for it (see below).</li>
<li>Development packages such as PHPUnit are left out, PHP uses its recommended production settings, and every container starts again after a crash or a reboot.</li>
</ul>
{h2("6-start", "6. Start the stack")}
<p>The first build takes a few minutes while Docker downloads PHP and Composer installs the packages:</p>
{code("bash", """docker compose up -d --build
docker compose ps""")}
<p>All three containers should show as running. {c("curl -I http://127.0.0.1:8000/swagger/")} on the server should answer with {c("200 OK")}.</p>
{h2("7-https", "7. Turn on HTTPS")}
<p>Caddy gets and renews a free certificate from Let's Encrypt by itself. Replace the contents of {c("/etc/caddy/Caddyfile")} with:</p>
{code("text", """api.example.com {
    reverse_proxy 127.0.0.1:8000
}""", "/etc/caddy/Caddyfile")}
{code("bash", "sudo systemctl reload caddy")}
<p>Open {c("https://api.example.com/swagger/")} in your browser. The padlock means it worked.</p>
{h2("8-firewall", "8. Close everything else")}
{code("bash", """sudo ufw allow OpenSSH
sudo ufw allow 80,443/tcp
sudo ufw enable""")}
<p>Only SSH and the web ports stay open. Port 80 is needed for Caddy to get its certificate and to redirect visitors to HTTPS.</p>
{h2("phpmyadmin", "Using phpMyAdmin")}
<p>phpMyAdmin is not started with the stack. Start it when you need it, and stop it afterwards:</p>
{code("bash", """docker compose --profile tools up -d\ndocker compose --profile tools stop phpmyadmin""")}
<p>It listens only on the server itself. To open it, forward the port over SSH from your computer:</p>
{code("bash", "ssh -L 8080:127.0.0.1:8080 your-user@api.example.com")}
<p>While that connection is open, <a href="http://localhost:8080">localhost:8080</a> on your computer shows the server's phpMyAdmin, so the admin dashboard's link works too.</p>
{h2("updating", "Updating")}
<p>When there is new code, pull it and rebuild. The images are rebuilt with the new code, and the packages are installed again only if {c("composer.lock")} changed:</p>
{code("bash", """git pull
docker compose up -d --build""")}
{h2("backups-and-cron", "Backups and scheduled jobs")}
<p>Save a copy of the database regularly. This writes a dump with the credentials the container already knows:</p>
{code("bash", """docker compose exec -T mariadb sh -c 'mariadb-dump -u"$MARIADB_USER" -p"$MARIADB_PASSWORD" "$MARIADB_DATABASE"' > backup-$(date +%F).sql""")}
<p>Task reminder emails are sent when something calls {c("POST /api/tasks/reminders")}. Add it to the server's crontab ({c("crontab -e")}) to run every morning at 8:</p>
{code("bash", "0 8 * * * curl -fsS -X POST https://api.example.com/api/tasks/reminders > /dev/null")}
''')

page("phpunit.html", f'''
{h2("1-install", "1. Install PHPUnit")}
{code("bash", "composer require --dev phpunit/phpunit")}
<p>We install it as a dev dependency, because the app doesn't need it to run and the deployment build leaves it out.</p>
{h2("2-configure", "2. Configure it")}
<p>{c("phpunit.xml")} in the project root tells PHPUnit where the tests are:</p>
{code("xml", src("phpunit.xml"), "phpunit.xml")}
{h2("3-write", "3. Write a test")}
<p>A test class is named after the class it tests, plus {c("Test")}: tests for {c("TokenUtility")} live in {c("TokenUtilityTest")}. Each test method starts with {c("test")} and checks one thing with an assertion:</p>
{code("php", '''<?php
namespace Unit;

use PHPUnit\\Framework\\TestCase;
use Utilities\\TokenUtility;

class TokenUtilityTest extends TestCase
{
    public function testGenerateToken(): void
    {
        $tokenUtility = new TokenUtility();

        $token = $tokenUtility->GenerateBasicToken(16);

        $this->assertIsString($token);
        $this->assertEquals(32, strlen($token));
    }
}''', "tests/Unit/TokenUtilityTest.php")}
<p>16 random bytes written as hexadecimal give a 32 character string, and that's exactly what we assert.</p>
{h2("4-run", "4. Run the tests")}
{code("bash", "vendor/bin/phpunit\nvendor/bin/phpunit --filter testGenerateToken\ndocker compose exec php vendor/bin/phpunit")}
{code("text", '''PHPUnit 11.5.2 by Sebastian Bergmann and contributors.

Runtime:       PHP 8.2.36
Configuration: /var/www/html/phpunit.xml

..                                                  2 / 2 (100%)

Time: 00:00.338, Memory: 8.00 MB

OK (2 tests, 10 assertions)''', "Output")}
{note("Repositories talk to a real database and aren't covered by tests yet. A good next step is testing services with a fake repository.", "tip")}
{h2("references", "References")}
<p><a href="https://phptherightway.com/#testing">PHP The Right Way: testing</a> and the <a href="https://docs.phpunit.de/en/11.5/">PHPUnit 11 documentation</a>.</p>
''')

BUILD_SH = src("bin/build.sh")
BUILD_VARS = src("bin/example.build-vars.sh")
SED_LINE = next(l for l in BUILD_SH.splitlines() if l.startswith("sed "))
INNER = next(l for l in BUILD_SH.splitlines() if l.startswith("sed ")).split("$(", 1)[1].rsplit(")'", 1)[0]
SKELETON = """#!/bin/bash

start=$(date +%s)

# ... the build ...

end=$(date +%s)

echo "Build done in $((end-start)) seconds"
echo 'Project is ready for deployment'"""
DEST = """DEST_DIR='build'

cd ../

mkdir -p "$DEST_DIR\""""
COMPOSER = """cd "$DEST_DIR/" || exit

composer install --no-dev --prefer-dist --no-interaction --no-progress  --optimize-autoloader
composer dump-autoload --optimize"""

page("build-script.html", f'''
<p>Let's go through {c("bin/build.sh")} from the first line to the last, and see why each line is there. By the end you'll be able to write a build script like this for any PHP project.</p>
{pipe([("box","Start the timer","date +%s"),("cog","Load values","build-vars.sh"),("file","Copy files","into build/"),("composer","Install packages","without dev"),("table","Rewrite .env","with sed"),("check","Done","print the time")])}
{h2("1-skeleton", "1. The skeleton")}
<p>Every Bash script starts with a <i>shebang</i>: the line that tells the system which program runs the file. We also wrap the whole script in a timer, so we can see how long a build takes:</p>
{code("bash", SKELETON)}
<p>{c("date +%s")} prints the current time in seconds, and {c("$(...)")} stores a command's output in a variable. {c("$((end-start))")} is Bash arithmetic: the difference is the build time.</p>
{h2("2-load-values", "2. Load the production values")}
{code("bash", 'source "$(dirname "$0")/build-vars.sh"')}
<p>{c("source")} runs another file inside the current script, so every variable defined in {c("build-vars.sh")} becomes available here. {c("$0")} is the path of the script itself and {c("dirname")} cuts off the file name, so the line finds {c("build-vars.sh")} right next to {c("build.sh")}.</p>
<p>{c("build-vars.sh")} is a plain list of pairs: the name of a variable in {c(".env")}, and the value it should have on the server.</p>
{code("bash", BUILD_VARS, "bin/example.build-vars.sh")}
{note(f"{c('build-vars.sh')} holds production passwords, so it is in {c('.gitignore')}. Only the example file is committed.", "warn")}
{h2("3-destination", "3. Create the destination folder")}
{code("bash", DEST)}
<p>The build goes into {c("build/")} in the project root. The script lives in {c("bin/")}, so {c("cd ../")} first moves up to the root. That's also why you must start it from inside {c("bin/")}. {c("mkdir -p")} creates the folder and doesn't complain if it already exists.</p>
{h2("4-copy", "4. Copy what the server needs")}
{code("bash", 'cp -rpv app public src templates .env .htaccess composer.json composer.lock firebase.json "$DEST_DIR/"')}
<p>The flags: {c("-r")} copies folders with everything inside them, {c("-p")} keeps file permissions and dates, and {c("-v")} prints every file as it is copied, so you can follow along.</p>
<div class="tbl"><table>
<thead><tr><th>Copied</th><th>Left out</th></tr></thead>
<tbody><tr>
<td>{c("app")} {c("public")} {c("src")} {c("templates")}: the application<br>{c(".env")} {c("firebase.json")}: settings and keys<br>{c(".htaccess")}: Apache rewrites<br>{c("composer.json")} {c("composer.lock")}: the package list</td>
<td>{c("vendor")}: installed fresh in the next step<br>{c("tests")} {c("phpunit.xml")}: only needed during development<br>{c("docker")} {c("compose.yaml")} {c("compose.dev.yaml")} {c("Dockerfile")}: the Docker stacks<br>{c("bin")} {c("docs")} {c(".git")}: tools and history</td>
</tr></tbody></table></div>
{h2("5-composer", "5. Install production packages")}
{code("bash", COMPOSER)}
<p>{c("|| exit")} stops the script if the folder can't be entered, so it never installs packages in the wrong place. Then Composer installs exactly the versions in {c("composer.lock")}:</p>
<div class="tbl"><table><tbody>
<tr><td>{c("--no-dev")}</td><td>skips development packages such as PHPUnit</td></tr>
<tr><td>{c("--prefer-dist")}</td><td>downloads release archives instead of cloning Git repositories, which is faster</td></tr>
<tr><td>{c("--no-interaction")} {c("--no-progress")}</td><td>never stops to ask a question and keeps the output short</td></tr>
<tr><td>{c("--optimize-autoloader")}</td><td>builds a map of every class, so PHP finds classes without searching folders</td></tr>
</tbody></table></div>
{h2("6-rewrite-env", "6. Rewrite the .env file")}
<p>The copied {c(".env")} still has your local values. One {c("sed")} command per setting swaps them for the production ones. Here is the first:</p>
{code("bash", SED_LINE)}
<p>It looks scary, so let's take it apart:</p>
<ol class="steps">
<li>{c("sed -i")} edits {c("./.env")} in place instead of printing the result.</li>
<li>{c("s/OLD/NEW/")} is a search and replace.</li>
<li>{c("^${ENV_DB_USER}=.*")} finds the line that starts with {c("DB_USER=")} and matches the rest of it, whatever the old value was.</li>
<li>{c("${ENV_DB_USER}='...'")} writes the line again, with the new value in quotes.</li>
<li>The inner {c(INNER)} puts a backslash before every {c("/")} and {c("&")} in the new value. Both mean something special to {c("sed")}, and URLs are full of slashes.</li>
</ol>
<p>The same line repeats for the database password, both URLs and the storage path.</p>
{h2("full-script", "The whole script")}
{code("bash", BUILD_SH, "bin/build.sh")}
{h2("running-it", "Running it")}
{code("bash", "cd bin" + chr(10) + "./build.sh")}
<p>On Windows, run it from Git Bash or WSL. On macOS, the built-in {c("sed")} needs {c("-i ''")} instead of {c("-i")}. The {c("build/")} folder is ignored by Git and you can delete it any time; the next build creates it again.</p>
''')

LINKS = [("php","PHP manual","https://www.php.net/manual/en/"),("slim","Slim 4","https://www.slimframework.com/docs/v4/"),("composer","Composer","https://getcomposer.org/doc/"),
         ("docker","Docker Compose","https://docs.docker.com/compose/"),("nginx","nginx","https://nginx.org/en/docs/"),("mariadb","MariaDB","https://mariadb.com/kb/en/documentation/"),
         ("openapiinitiative","swagger-php","https://zircote.github.io/swagger-php/"),("swagger","Swagger UI","https://swagger.io/tools/swagger-ui/"),("jsonwebtokens","php-jwt","https://github.com/firebase/php-jwt"),
         ("firebase","Firebase PHP","https://firebase-php.readthedocs.io/"),("php","PHP exceptions","https://www.php.net/manual/en/language.exceptions.php"),("github","Slim skeleton","https://github.com/slimphp/Slim-Skeleton")]
page("read-more.html", f'''
<p>Official documentation for the packages and tools used in this project.</p>
<ul class="links">{"".join(f'<li><a href="{u}">{logo(l)}<span>{n}</span></a></li>' for l, n, u in LINKS)}</ul>
''')
print("pages:", len(ORDER))

(OUT / "assets" / "search-index.js").write_text("window.DOCS_INDEX=" + json.dumps(SEARCH, ensure_ascii=False, separators=(",", ":")) + ";" + chr(10), encoding="utf-8", newline=chr(10))
print("search entries:", len(SEARCH))
