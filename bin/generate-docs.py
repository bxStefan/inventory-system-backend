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
MODIFIED = "4 December 2026"  # "Last modified" on every page; update when the content changes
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
         "firebase": "#DD2C00", "apache": "#D22128", "phpunit": "#3C9CD7", "git": "#F05032", "ubuntu": "#E95420", "caddy": "#1F88C0", "jsonwebtokens": "#000000", "github": "#181717", "openapiinitiative": "#6BA539", "react": "#087EA4"}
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
    ("architecture.html", "Architecture", []),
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
def page(fname, body, lead_img=None):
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
<body>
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
def u_icon(name, x, y, s=24):
    if name in ICONS:
        return (f'<rect class="u-tile-i" x="{x}" y="{y}" width="{s}" height="{s}" rx="6"/>'
                f'<svg x="{x}" y="{y}" width="{s}" height="{s}" viewBox="-5 -5 34 34"><path class="u-ico" d="{ICONS[name]}"/></svg>')
    p = round(s * .17)
    return (f'<rect class="u-tile" x="{x}" y="{y}" width="{s}" height="{s}" rx="6"/>'
            f'<use href="img/logos.svg#{name}" x="{x+p}" y="{y+p}" width="{s-2*p}" height="{s-2*p}" fill="{BRAND[name]}"/>')

def u_head(x, y, stereo, name, icon, sub=None):
    tx = x + (38 if icon else 12)
    out = u_icon(icon, x + 10, y + 11) if icon else ""
    out += f'<text class="u-st" x="{tx}" y="{y+20}">«{E(stereo)}»</text><text class="u-nm" x="{tx}" y="{y+35}">{E(name)}</text>'
    if sub:
        out += f'<text class="u-sub" x="{tx}" y="{y+50}">{E(sub)}</text>'
    return out

def u_node(x, y, w, h, stereo, name, icon=None, sub=None):
    """A UML node (a machine): a 3D box."""
    d = 8
    return (f'<g><polygon class="u-dev3" points="{x},{y} {x+d},{y-d} {x+w+d},{y-d} {x+w},{y}"/>'
            f'<polygon class="u-dev3" points="{x+w},{y} {x+w+d},{y-d} {x+w+d},{y+h-d} {x+w},{y+h}"/>'
            f'<rect class="u-dev" x="{x}" y="{y}" width="{w}" height="{h}"/>{u_head(x, y, stereo, name, icon, sub)}</g>')

def u_env(x, y, w, h, stereo, name, icon=None, sub=None, cls="u-env"):
    """An execution environment (a container, a browser, a service) inside a node."""
    return f'<g><rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="8"/>{u_head(x, y, stereo, name, icon, sub)}</g>'

def u_art(x, y, w, h, name, sub=None, icon=None):
    """An artifact (files deployed on a node): a box with the UML document mark."""
    tx = x + (40 if icon else 12)
    cy = y + h / 2
    out = f'<g><rect class="u-art" x="{x}" y="{y}" width="{w}" height="{h}" rx="4"/>'
    out += f'<path class="u-doc" d="M{x+w-18} {y+7}h7l4 4v10h-11z M{x+w-11} {y+7}v4h4"/>'
    if icon:
        out += u_icon(icon, x + 9, cy - 12)
    if sub:
        out += f'<text class="u-nm s" x="{tx}" y="{cy-3}">{E(name)}</text><text class="u-sub" x="{tx}" y="{cy+12}">{E(sub)}</text>'
    else:
        out += f'<text class="u-nm s" x="{tx}" y="{cy+4}">{E(name)}</text>'
    return out + "</g>"

def u_line(pts, mid, label=None, at=None, dashed=False, arrow=True, anchor="middle"):
    d = " ".join(f"{a},{b}" for a, b in pts)
    m = f' marker-end="url(#{mid})"' if arrow else ""
    out = f'<polyline class="u-ln{" dash" if dashed else ""}" points="{d}"{m}/>'
    if label:
        lx, ly = at
        out += f'<text class="u-lbl" x="{lx}" y="{ly}" text-anchor="{anchor}">{E(label)}</text>'
    return out

def u_port(x, y, label, dx=10, anchor="start"):
    return f'<rect class="u-port" x="{x-5}" y="{y-5}" width="10" height="10"/><text class="u-pt" x="{x+dx}" y="{y-8}" text-anchor="{anchor}">{E(label)}</text>'

def uml(mid, vb, title, body, caption):
    defs = f'<defs><marker id="{mid}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path class="u-head" d="M0 0L10 5L0 10z"/></marker></defs>'
    return (f'<figure class="uml"><div class="uml-scroll"><svg viewBox="{vb}" role="img" aria-label="{E(title)}">{defs}{body}</svg></div>'
            f'<figcaption>{caption}</figcaption></figure>')

# ================================================================== pages
page("index.html", f'''
{h2("overview", "Overview")}
<p>This is the documentation for the backend of a web based inventory system: a REST API written in PHP with the Slim framework. Companies store their equipment in rooms, workers are grouped into teams, and teams run stocktaking tasks where every item is checked by scanning its QR code.</p>
<div class="stack">
{"".join(f'<div>{logo(l)}<span>{n}</span></div>' for l, n in [("php","PHP 8.2"),("slim","Slim 4"),("mariadb","MariaDB 11.4"),("docker","Docker"),("nginx","nginx"),("composer","Composer"),("swagger","Swagger UI"),("jsonwebtokens","JWT"),("firebase","Firebase"),("phpunit","PHPUnit")])}
</div>
{h2("about", "About")}
<p>Here you can find how the project is put together and how to run it yourself: starting the stack with Docker, configuring it, how a Slim app is structured and split into layers, documenting an API with swagger-php, writing unit tests and preparing a build for deployment.</p>
<p>Every chapter explains the why as well as the how, so you can read it from the start or jump to the topic you need.</p>
{chapter([("getting-started.html","docker","Run the project with Docker or on your own PHP install."),("architecture.html","layout","The machines and containers the system runs on, as UML diagrams."),("basic-slim-setup.html","slim","From a single index.php to a layered Slim app."),("api-documentation.html","swagger","Annotations, the live OpenAPI spec and Swagger UI."),("dashboard.html","lock","The control panel for admins: token, API reference, links."),("deployment.html","box","Put the API on a server, with the build script or with Docker."),("phpunit.html","phpunit","Write and run unit tests."),("read-more.html","book","Official docs of the tools we use.")])}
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
<p>Docker runs everything the API needs in three containers, so you don't have to install PHP, a web server or a database on your machine. Your project folder is shared with the PHP container, which means every change you save is live right away.</p>
{pipe([("browser","Browser","localhost:8000"),("nginx","nginx","serves public/"),("php","PHP-FPM 8.2","runs index.php"),("mariadb","MariaDB 11.4","the database")])}
{h2("1-install-docker", "1. Install Docker")}
<p>Install <a href="https://docs.docker.com/get-started/get-docker/">Docker Desktop</a> and make sure it is running. Everything below is described in {c("compose.yaml")} in the project root.</p>
{h2("2-create-env", "2. Create the .env file")}
<p>Copy {c(".env.example")} to {c(".env")} and fill it in (see <a href="environment-variables.html">Environment variables</a>). For Docker, the database settings must point to the MariaDB container:</p>
{code("ini", "DB_DRIVER=mysql\nDB_HOST=mariadb\nDB_CHARSET=utf8mb4\nDB_USER=inventory\nLOCAL_STORAGE_URL=/var/www/html/public/")}
<p>Compose reads the same {c("DB_NAME")}, {c("DB_USER")} and {c("DB_PASSWORD")} values to create the database and its user, so you only set them once. Don't use {c("root")} as the user. Put the Firebase service account file {c("firebase.json")} next to {c(".env")}.</p>
{h2("3-database", "3. Add the database")}
<p>The repository doesn't contain a schema. Put a {c(".sql")} dump into {c("docker/mariadb/init/")} and MariaDB imports it the first time it starts.</p>
{note(f"The dump is imported only into an empty database volume. To import it again, remove the volume with {c('docker compose down -v')}.")}
{h2("4-start", "4. Install dependencies and start")}
{code("bash", "docker compose run --rm php composer install\ndocker compose up -d --build")}
<p>Composer runs inside the container so packages are installed for the same PHP version the app uses. Open <a href="http://localhost:8000/swagger/">localhost:8000/swagger/</a> and you should see the API documentation.</p>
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
DEV_DIAGRAM = uml(M, "0 0 1000 556", "UML deployment diagram of the local Docker stack", "".join([
    # the user's machine
    u_node(16, 30, 220, 400, "device", "User's computer", "browser"),
    u_env(30, 78, 192, 326, "execution environment", "Web browser"),
    u_art(42, 126, 168, 52, "phpMyAdmin", "database admin", "database"),
    u_art(42, 200, 168, 52, "InSystem app", "React frontend", "react"),
    u_art(42, 268, 168, 52, "Admin panel", "/login, /dashboard", "layout"),
    u_art(42, 336, 168, 52, "Swagger UI", "/swagger/", "swagger"),
    u_node(16, 462, 220, 74, "device", "Scheduler", "clock", "cron, every morning"),
    # requests into the host
    u_line([(210, 152), (320, 152)], M, "HTTP", (262, 167), arrow=False),
    u_line([(210, 226), (262, 226), (262, 499), (236, 499)], M, arrow=False),
    u_line([(210, 294), (262, 294)], M, arrow=False),
    u_line([(210, 362), (262, 362)], M, arrow=False),
    u_line([(262, 294), (320, 294)], M, "HTTP", (290, 309), arrow=False),
    # the Docker host
    u_node(320, 30, 460, 506, "device", "Docker host", "docker", "docker compose up"),
    u_port(320, 152, ":8080", -9, "end"), u_port(320, 294, ":8000", -9, "end"),
    u_port(680, 30, ""), '<text class="u-pt" x="690" y="66">:3306 (DB_HOST_PORT)</text>',
    u_line([(680, 36), (680, 98)], M),
    u_env(360, 100, 170, 84, "container", "phpMyAdmin 5", "database", "PMA_HOST=mariadb", "u-cont"),
    u_env(590, 100, 170, 156, "container", "MariaDB 11.4", "mariadb", None, "u-cont"),
    u_art(602, 146, 146, 44, "mariadb-data", "named volume"),
    u_art(602, 198, 146, 44, "init/*.sql", "imported once"),
    u_env(360, 246, 170, 146, "container", "nginx 1.27", "nginx", None, "u-cont"),
    u_art(372, 292, 146, 44, "public/", "read-only mount"),
    u_art(372, 340, 146, 40, "default.conf"),
    u_env(590, 290, 170, 150, "container", "PHP-FPM 8.2", "php", None, "u-cont"),
    u_art(602, 336, 146, 44, "Slim app", "./ → /var/www/html"),
    u_art(602, 386, 146, 44, ".env, firebase.json", "settings and keys"),
    u_line([(325, 152), (358, 152)], M), u_line([(325, 294), (358, 294)], M),
    u_line([(530, 152), (588, 152)], M, "TCP 3306", (559, 145)),
    u_line([(530, 330), (588, 330)], M, "FastCGI", (559, 323)),
    u_line([(680, 290), (680, 258)], M, "PDO", (688, 278), anchor="start"),
    u_art(360, 470, 400, 48, "Project folder on the host", "bind-mounted into nginx (public/ only) and PHP (all of it)", "folder"),
    u_line([(445, 392), (445, 468)], M, "mount", (453, 434), dashed=True, anchor="start"),
    u_line([(675, 440), (675, 468)], M, dashed=True),
    # outside services
    u_node(822, 300, 160, 64, "external", "SMTP server", "mail"),
    u_node(822, 390, 160, 64, "external", "Firebase Storage", "firebase"),
    u_line([(760, 332), (820, 332)], M, "SMTP", (801, 325)),
    u_line([(760, 422), (820, 422)], M, "HTTPS", (801, 415)),
]), "The local Docker stack from <code>compose.yaml</code>. Arrows point from the side that opens the connection.")

M = "ua2"
PROD_DIAGRAM = uml(M, "0 0 1000 456", "UML deployment diagram of a production VPS", "".join([
    u_node(16, 30, 210, 410, "device", "Your computer", "browser"),
    u_env(28, 76, 186, 170, "execution environment", "Web browser"),
    u_art(40, 122, 162, 48, "InSystem app", "app.example.com", "react"),
    u_art(40, 182, 162, 48, "Admin panel", "/login, /dashboard", "layout"),
    u_env(28, 266, 186, 156, "execution environment", "Terminal", "terminal"),
    u_art(40, 312, 162, 44, "ssh", "deploy and update"),
    u_art(40, 364, 162, 44, "SSH tunnel", "localhost:8080"),
    u_line([(202, 146), (254, 146), (254, 206), (202, 206)], M, arrow=False),
    u_line([(254, 176), (300, 176)], M, "HTTPS", (277, 192), arrow=False),
    u_line([(202, 334), (254, 334), (254, 386), (202, 386)], M, arrow=False),
    u_line([(254, 363), (300, 363)], M, "SSH", (277, 379), arrow=False),
    u_node(300, 30, 480, 410, "device", "VPS", "ubuntu", "Ubuntu 24.04 with ufw"),
    u_port(300, 176, ":443 :80"), u_port(300, 363, ":22"),
    u_env(360, 130, 140, 92, "service", "Caddy", "caddy", "Let's Encrypt TLS"),
    u_env(360, 250, 140, 62, "service", "cron", "clock", "daily reminders"),
    u_env(360, 333, 140, 62, "service", "sshd", "lock"),
    u_line([(305, 176), (358, 176)], M), u_line([(305, 363), (358, 363)], M),
    u_line([(430, 250), (430, 224)], M, "HTTPS", (438, 241), anchor="start"),
    u_env(524, 76, 248, 350, "execution environment", "Docker Compose", "docker", "+ compose.override.yaml"),
    u_env(536, 136, 104, 80, "container", "nginx", None, "127.0.0.1:8000", "u-cont"),
    u_env(668, 136, 92, 80, "container", "PHP-FPM", None, "Slim app", "u-cont"),
    u_env(536, 250, 104, 80, "container", "phpMyAdmin", None, "127.0.0.1:8080", "u-cont"),
    u_env(668, 250, 92, 80, "container", "MariaDB", None, "not published", "u-cont"),
    u_line([(500, 176), (534, 176)], M), u_line([(640, 176), (666, 176)], M),
    u_line([(714, 216), (714, 248)], M), u_line([(640, 290), (666, 290)], M),
    u_line([(500, 375), (588, 375), (588, 332)], M, "tunnel", (544, 368), dashed=True),
    u_node(822, 120, 160, 60, "external", "SMTP server", "mail"),
    u_node(822, 210, 160, 60, "external", "Firebase Storage", "firebase"),
    u_line([(760, 150), (820, 150)], M),
    u_line([(760, 200), (796, 200), (796, 240), (820, 240)], M),
]), "The same containers on a VPS, as set up in <a href='deploy-docker.html'>With Docker on a VPS</a>. Only Caddy and SSH face the internet.")

page("architecture.html", f'''
<p>This page shows the infrastructure: the machines and containers the system runs on, what is deployed on each of them and how they talk to each other. How the PHP code is organised inside the API is covered in <a href="layers.html">Controllers, services and repositories</a>.</p>
{h2("reading-the-diagrams", "Reading the diagrams")}
<p>The diagrams are UML <i>deployment diagrams</i>. They use four kinds of shapes:</p>
<div class="tbl"><table><tbody>
<tr><td><b>Node</b></td><td>A 3D box is a machine: your computer, the server, or a service run by someone else, marked {c("«external»")}.</td></tr>
<tr><td><b>Execution environment</b></td><td>A rounded box inside a node is something that runs software: a browser, a Docker container, a system service.</td></tr>
<tr><td><b>Artifact</b></td><td>A box with a page in its corner is a file or a set of files deployed there, like the code or the database volume.</td></tr>
<tr><td><b>Communication path</b></td><td>A line with its protocol. The arrow points away from the side that opens the connection. A small square on a node's edge is a published port.</td></tr>
</tbody></table></div>
{h2("local-stack", "The local Docker stack")}
{DEV_DIAGRAM}
<p>Everything in the middle box is started by {c("docker compose up")}. The browser sees only two ports: <b>8000</b> for everything the API serves (the API itself, Swagger UI and the admin panel) and <b>8080</b> for phpMyAdmin. The React app lives in its <a href="https://github.com/cofi333/inventory-system-frontend">own repository</a> and calls the API on port 8000 from the browser.</p>
{h2("nodes", "What each part does")}
<div class="tbl"><table>
<thead><tr><th>Part</th><th>Job</th><th>Reached at</th></tr></thead>
<tbody>
<tr><td>nginx</td><td>Serves the files in {c("public/")} directly and passes every other request to PHP</td><td>{c("localhost:8000")}</td></tr>
<tr><td>PHP-FPM</td><td>Runs {c("public/index.php")}, the Slim app. Built from the project's {c("Dockerfile")} with the {c("gd")} and {c("pdo_mysql")} extensions</td><td>Only from nginx, port 9000</td></tr>
<tr><td>MariaDB</td><td>The database. Its files live in the {c("mariadb-data")} volume, so they survive restarts</td><td>{c("mariadb:3306")} inside Docker, {c("localhost:3306")} from your machine</td></tr>
<tr><td>phpMyAdmin</td><td>A web interface for the database, linked from the <a href="dashboard.html">admin dashboard</a></td><td>{c("localhost:8080")}</td></tr>
<tr><td>SMTP server</td><td>Delivers activation, password reset and task emails sent with PHPMailer</td><td>{c("EMAIL_HOST")}:{c("EMAIL_PORT")}</td></tr>
<tr><td>Firebase Storage</td><td>Keeps uploaded pictures and QR codes. Files are written to {c("public/tmp/")} first, then uploaded</td><td>{c("BUCKET_URL")}</td></tr>
<tr><td>Scheduler</td><td>Calls {c("POST /api/tasks/reminders")} once a day so workers get reminder emails</td><td>Any cron, see <a href="deploy-docker.html#backups-and-cron">Backups and scheduled jobs</a></td></tr>
</tbody></table></div>
{h2("where-data-lives", "Where data lives")}
<ul>
<li><b>Database rows</b> are in the {c("mariadb-data")} Docker volume. {c("docker compose down")} keeps it; {c("docker compose down -v")} deletes it, and the next start imports {c("docker/mariadb/init/*.sql")} again.</li>
<li><b>Code</b> is not copied into the containers during development. The project folder is mounted into them, so a saved file is live at once.</li>
<li><b>Uploaded files</b> end up in Firebase Storage. Nothing in the containers needs a backup apart from the database.</li>
<li><b>Settings and keys</b> come from {c(".env")} and {c("firebase.json")} in the project folder, read by PHP at startup.</li>
</ul>
{h2("production", "In production")}
{PROD_DIAGRAM}
<p>A server runs the same containers, with three differences:</p>
<ol class="steps">
<li><b>Caddy</b> sits in front and is the only thing on ports 80 and 443. It gets the HTTPS certificate and forwards requests to nginx.</li>
<li><b>No container port faces the internet.</b> {c("compose.override.yaml")} binds nginx and phpMyAdmin to {c("127.0.0.1")} and doesn't publish MariaDB at all. You reach phpMyAdmin through an SSH tunnel.</li>
<li><b>cron</b> on the server calls the reminders endpoint through the public address, like any other client.</li>
</ol>
<p>On shared hosting there is no Docker: the host's Apache and MySQL take the place of nginx, PHP-FPM and MariaDB, and you upload a build instead (see <a href="deploy-build-script.html">With the build script</a>).</p>
''')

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
│   └── middleware/     base, cors, authorization, error
├── bin/                build.sh for deployment
├── docker/             nginx config, MariaDB init folder
├── docs/               this documentation
├── public/             the only folder visible on the web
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
├── compose.yaml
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
    "/api/logs/access",
    "/api/tasks/reminders",
    "/api/tasks/[0-9]+/report"
];''', "app/config/config.php")}
{h2("new-endpoint", "Adding an endpoint")}
<ol class="steps">
<li>Add the route to {c("routes.php")}. Paths are lowercase, kebab-case and plural, with ids in the path, like {c("/api/rooms/{room_id}/items")}.</li>
<li>Add the method to {c("WebAPIController")}, with its Swagger annotation (see <a href="swagger-php.html">SwaggerPHP step by step</a>).</li>
<li>Put the logic in the service and the query in the repository.</li>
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
<p>Two routes turn the annotations into JSON:</p>
{code("php", '''$app->get('/openapi.json', [API::class, 'getOpenApiSpec']);   // live spec for Swagger UI
$app->get('/generate-docs', [API::class, 'generateDocs']);     // saves it to public/swagger/openapi.json''')}
<p>{c("/openapi.json")} calls {c("OpenApi\\Generator::scan()")} on {c("src/")}. A scan takes a couple of seconds, so the result is cached in the system's temp folder and rebuilt only when a PHP file in {c("src/")} changes. That way Swagger UI always shows the code as it is now.</p>
{code("php", '''$openapi = Generator::scan([$srcDir])->toJson();
file_put_contents($cacheFile, $openapi, LOCK_EX);''')}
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
<p>The API comes with a small control panel for admins. It is a plain HTML site in {c("public/login/")} and {c("public/dashboard/")}, served by the same nginx or Apache as the API, so it needs no build step and no extra server. In one place, an admin gets their API token, tries the endpoints in Swagger UI and opens the docs, the database and the app.</p>
{pipe([("lock","Sign in","/login"),("jsonwebtokens","Admin JWT","POST /api/auth/admin/login"),("browser","sessionStorage","kept for this tab"),("layout","Dashboard","/dashboard")])}
{h2("signing-in", "Signing in")}
{shot("dashboard-login.webp", "The admin sign-in page: an isometric warehouse illustration on the left and the sign-in form on the right", "The sign-in page at <code>/login</code>.")}
<p>Open <a href="http://localhost:8000/login">localhost:8000/login</a> and sign in with an admin account. Admins are stored in the {c("admins")} table, separately from workers, so a worker's email and password won't work here; workers use the InSystem app.</p>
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
<p>This is the same Swagger UI as at {c("/swagger/")} (see <a href="swagger-ui.html">Using Swagger UI</a>), shown inside the panel. It loads the live spec from {c("/openapi.json")}, so it always matches the code. Opening it also calls {c("GET /generate-docs")}, which saves the spec to {c("public/swagger/openapi.json")} in the repository.</p>
<p>To call protected endpoints, copy your token on the Overview, click <b>Authorize</b> in Swagger UI and paste it.</p>
{h2("signing-out", "Signing out")}
{shot("dashboard-sign-out.webp", "The sign-out dialog with Cancel and Sign out buttons", "Signing out asks first.", 400)}
<p>The button next to your email asks before signing you out. <b>Cancel</b>, {c("Esc")} or a click outside the dialog closes it. <b>Sign out</b> removes the token from the tab and goes back to {c("/login")}.</p>
{note("A JWT can't be withdrawn: signing out only forgets it in this browser. Anyone who copied the token can use it until it expires, so treat it like a password.", "warn")}
{h2("files", "Files")}
<div class="tbl"><table><tbody>
<tr><td>{c("public/login/index.html")}</td><td>The sign-in page, including the warehouse illustration, which is drawn by a small script</td></tr>
<tr><td>{c("public/dashboard/index.html")}</td><td>The sidebar, the sign-out dialog and the frame the pages load into</td></tr>
<tr><td>{c("public/dashboard/homepage.html")}</td><td>The Overview page</td></tr>
<tr><td>{c("public/assets/admin.css")}</td><td>Colours, fonts and buttons shared by all of them</td></tr>
<tr><td>{c("public/assets/admin.js")}</td><td>{c("AdminSession")}: reads, saves and clears the token, and decodes its payload</td></tr>
</tbody></table></div>
{h2("changing-it", "Adding a page or a link")}
<p>Two objects at the bottom of {c("public/dashboard/index.html")} decide what the sidebar does:</p>
{code("js", '''const LINKS = {
    docs: "https://bxstefan.github.io/inventory-system-backend/",
    legacy: "/docs/",
    pma: `${location.protocol}//${location.hostname}:8080/`,
    app: session?.aud || "http://localhost:3000",
};
const VIEWS = {
    overview: { src: "homepage.html", title: "Overview" },
    swagger: { src: "/swagger/", title: "API reference" },
};''', "public/dashboard/index.html")}
<ul>
<li><b>A link to another site:</b> add an {c('<a class="nav-item">')} to the sidebar and set its {c("href")} from a new {c("LINKS")} entry, like the existing ones.</li>
<li><b>A page inside the panel:</b> add an HTML file next to {c("homepage.html")}, a {c("VIEWS")} entry pointing to it, and a sidebar button with a matching {c("data-view")}.</li>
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
<tr><td>Updating</td><td>Build and upload again</td><td>{c("git pull")} and restart the containers</td></tr>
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

COMPOSE_OVERRIDE = """services:
  nginx:
    ports: !override
      - "127.0.0.1:8000:80"   # only Caddy on this server can reach the API
  phpmyadmin:
    ports: !override
      - "127.0.0.1:8080:80"   # reach it through an SSH tunnel
  mariadb:
    ports: !reset []          # the database is never published"""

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
<p>{c("firebase.json")} and the database dump are not in Git, so copy them from your computer:</p>
{code("bash", """scp firebase.json your-user@api.example.com:inventory-system-backend/
scp dump.sql your-user@api.example.com:inventory-system-backend/docker/mariadb/init/""")}
{note(f"Set {c('IS_DEV=false')}. Otherwise error responses show file paths and code details to anyone.", "warn")}
{h2("5-override", "5. Adjust Docker for production")}
<p>{c("compose.yaml")} is made for development: it publishes the API on port 8000, phpMyAdmin on 8080 and the database on 3306 to the whole network. Docker opens those ports past the firewall, so on a public server we close them. Create {c("compose.override.yaml")} next to it; Docker Compose reads it automatically:</p>
{code("text", COMPOSE_OVERRIDE, "compose.override.yaml")}
<p>{c("!override")} and {c("!reset")} replace the port lists from {c("compose.yaml")} instead of adding to them. They need Docker Compose 2.24 or newer, which the install script above gives you.</p>
{h2("6-start", "6. Start the stack")}
<p>On Linux the PHP container runs as the {c("www-data")} user (id 33), so give it the upload folder first. Then install packages without dev dependencies and start:</p>
{code("bash", """mkdir -p public/tmp && sudo chown -R 33:33 public/tmp
docker compose run --rm php composer install --no-dev --optimize-autoloader
docker compose up -d --build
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
<p>phpMyAdmin listens only on the server itself. To open it, forward the port over SSH from your computer:</p>
{code("bash", "ssh -L 8080:127.0.0.1:8080 your-user@api.example.com")}
<p>While that connection is open, <a href="http://localhost:8080">localhost:8080</a> on your computer shows the server's phpMyAdmin, so the admin dashboard's link works too.</p>
{h2("updating", "Updating")}
<p>When there is new code, pull it and rebuild:</p>
{code("bash", """git pull
docker compose run --rm php composer install --no-dev --optimize-autoloader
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
<td>{c("vendor")}: installed fresh in the next step<br>{c("tests")} {c("phpunit.xml")}: only needed during development<br>{c("docker")} {c("compose.yaml")} {c("Dockerfile")}: the local stack<br>{c("bin")} {c("docs")} {c(".git")}: tools and history</td>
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
