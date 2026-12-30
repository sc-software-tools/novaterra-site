#!/usr/bin/env python3
"""Builds novaterra.scsoftwarehq.com into this folder. The frame (head, menu, footer, moving background) is taken from the Quibbo page, so the sites stay one family.
python scripts/build_site.py [--live]   without --live every page tells search engines to stay away."""
import json, re, sys
from pathlib import Path
from html import escape
HERE = Path(__file__).resolve().parent.parent; URL = "https://novaterra.scsoftwarehq.com/"; LIVE = "--live" in sys.argv; DAY = "2026-12-30"
frame = Path("C:/dev/quibbo-site/index.html").read_text(encoding="utf-8")
MENU = [("index.html", "Home"), ("whats-included.html", "What's included"), ("windows-apps.html", "Windows apps"), ("guides.html", "How-tos"), ("known-problems.html", "Known problems")]

CSS = """/* Novaterra's own part: its blue, teal and violet, plain rows and real screenshots. Everything else comes from the shared sc.css and site.css */
.nt { --brand: #22b8e6; --brand-2: #2f6bff; --brand-ink: #03121a; }
.nt .eyebrow { background: none; color: var(--brand); -webkit-text-fill-color: currentColor; }
.nt .btn--primary { background: #2f6bff; color: #fff; }
.nt .btn--primary:hover { background: #1f58e6; }
.nt .aurora span:nth-child(1) { background: #0a4fae; } .nt .aurora span:nth-child(2) { background: #1ba6a6; } .nt .aurora span:nth-child(3) { background: #5b45d6; }
.nt .logo img { border-radius: 0; box-shadow: none; }
.nt .p-id img { border-radius: 0; box-shadow: none; }
.nt-shot { margin: 0; } .nt-shot img { display: block; width: 100%; height: auto; border-radius: 10px; border: 1px solid var(--line-2); box-shadow: var(--shadow); }
.nt-shot figcaption { margin-top: 10px; color: var(--muted); font-size: 15px; }
.nt-hero { padding-block: clamp(40px, 6vw, 88px) var(--sp-3); }
.nt-hero h1 { font-size: clamp(2.2rem, 1.4rem + 3.6vw, 4.2rem); letter-spacing: -.035em; max-width: 17ch; margin: 0; }
.nt-hero .lead { max-width: 58ch; } .nt-hero .nt-shot { margin-top: var(--sp-3); }
.nt-state { display: inline-block; margin: var(--sp-2) 0 0; padding: 10px 14px; border-left: 3px solid var(--brand); background: var(--surface); color: var(--text-2); }
.nt-row { display: grid; grid-template-columns: 5fr 7fr; gap: clamp(24px, 5vw, 72px); align-items: center; padding-block: var(--sp-3); }
.nt-row + .nt-row { border-top: 1px solid var(--line); } .nt-row:nth-of-type(even) { grid-template-columns: 7fr 5fr; } .nt-row:nth-of-type(even) > div { order: 2; }
.nt-row h2 { margin: 0 0 12px; } .nt-row p { color: var(--text-2); max-width: 52ch; }
.nt-list { list-style: none; margin: var(--sp-2) 0 0; padding: 0; border-top: 1px solid var(--line); }
.nt-list li { display: grid; grid-template-columns: minmax(150px, 3fr) 9fr; gap: 20px; padding: 16px 0; border-bottom: 1px solid var(--line); } .nt-list b { color: var(--text); } .nt-list span { color: var(--text-2); }
.nt-body .nt-list { padding-left: 0; } .nt-body .nt-list li { margin: 0; }
.nt-list a { color: var(--text); } .nt-page { padding-block: clamp(36px, 5vw, 72px); } .nt-page h1 { font-size: clamp(2rem, 1.4rem + 2.4vw, 3.2rem); letter-spacing: -.03em; margin: 0; max-width: 22ch; }
.nt-body { max-width: 780px; } .nt-body h2 { margin: var(--sp-3) 0 10px; font-size: var(--fs-3); } .nt-body p, .nt-body li { color: var(--text-2); line-height: 1.65; } .nt-body ol, .nt-body ul { padding-left: 1.3em; } .nt-body li { margin: 8px 0; } .nt-body strong { color: var(--text); } .nt-body p a { color: var(--brand); }
.nt-body .nt-shot { margin: var(--sp-2) 0; } .nt-body kbd { display: inline-block; padding: 1px 8px; border: 1px solid var(--line-2); border-bottom-width: 2px; border-radius: 5px; background: var(--surface); color: var(--text); font: 600 .9em/1.6 inherit; }
.nt-body table { width: 100%; border-collapse: collapse; margin: 12px 0; } .nt-body td, .nt-body th { padding: 10px 12px 10px 0; text-align: left; border-bottom: 1px solid var(--line); color: var(--text-2); vertical-align: top; } .nt-body th { color: var(--text); }
.nt-crumb { margin: 0 0 14px; color: var(--muted); font-size: 15px; } .nt-crumb a { color: var(--muted); }
@media (max-width: 860px) { .nt-row, .nt-row:nth-of-type(even) { grid-template-columns: 1fr; } .nt-row:nth-of-type(even) > div { order: 0; } .nt-list li { grid-template-columns: 1fr; gap: 4px; } }
"""
def shot(name, alt, text="", first=False):
    return f'<figure class="nt-shot"><img src="assets/img/{name}.webp" alt="{escape(alt)}" width="1600" height="900"{" fetchpriority=high" if first else " loading=lazy"}>{f"<figcaption>{text}</figcaption>" if text else ""}</figure>'
def rows(items): return '<ul class="nt-list">' + "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in items) + "</ul>"
def keys(items): return "<table><thead><tr><th>Press</th><th>What it does</th></tr></thead><tbody>" + "".join("<tr><td>" + " + ".join(f"<kbd>{k}</kbd>" for k in a.split("+")) + f"</td><td>{b}</td></tr>" for a, b in items) + "</tbody></table>"
STATE = '<p class="nt-state">Novaterra 27 is in testing. There is no public download yet.</p>'

PAGES = {}
PAGES["index.html"] = ("Novaterra: a desktop system that opens Windows installers", "Novaterra is a free desktop operating system. It feels familiar if you come from Windows, opens Windows installers with a double click, and has no ads or tracking.", f"""
<section class="nt-hero"><div class="wrap"><div class="p-id"><img src="favicon.svg" alt="" width="56" height="56"><div><p class="p-name">Novaterra</p><p class="p-eyebrow">Desktop operating system</p></div></div>
<h1>Your PC, without the nagging.</h1><p class="lead">Novaterra is a free operating system for desktops and laptops. The Start menu, the taskbar and the shortcuts are where your hands expect them, and most Windows installers open with a double click.</p>{STATE}
<p class="p-ctas"><a class="btn btn--primary" href="whats-included.html">See what's included</a> <a class="btn btn--ghost" href="https://scsoftwarehq.com/follow/">Follow the progress</a></p>
{shot("search", "Searching for an app in Novaterra's Start menu", first=True)}</div></section>
<section class="section"><div class="wrap">
<div class="nt-row"><div><h2>Download it, double-click it</h2><p>Windows installers, Linux packages and Android apps all open the same way. Novaterra works out what the file is, fetches what it needs and puts the app in your Start menu.</p><p><a href="windows-apps.html">Which Windows apps work</a></p></div>{shot("files", "The file manager in Novaterra")}</div>
<div class="nt-row"><div><h2>The keys you already know</h2><p>Press the Windows key and type. Snap windows to the sides, switch with Alt and Tab, open the clipboard history or take a screenshot. The shortcuts are the ones you use now.</p><p><a href="keyboard-shortcuts.html">All shortcuts</a></p></div>{shot("snap", "Choosing a window layout in Novaterra")}</div>
<div class="nt-row"><div><h2>Set up with a name</h2><p>The installer asks where to put Novaterra, and the first start asks what to call you. No account and no sign-up. You decide whether the PC wants a password.</p><p><a href="install-from-usb.html">How installing works</a></p></div>{shot("installing", "The Novaterra installer at 26 percent")}</div>
<div class="nt-row"><div><h2>A bad update undoes itself</h2><p>Each update is a complete new copy of the system, next to the one you use. If the PC doesn't start properly afterwards, it goes back to the copy that worked. Your files stay as they are.</p></div>{shot("taskmanager", "Task Manager in Novaterra")}</div>
</div></section>
<section class="section"><div class="wrap"><h2>What you won't find in it</h2>{rows([("Ads", "None in the Start menu, on the lock screen or in Settings."), ("Tracking", "Novaterra doesn't collect information about you or how you use your PC."), ("A price", "Novaterra is free."), ("Promises we can't keep", "Some apps and games don't work. They're on the <a href='known-problems.html'>list of known problems</a>." )])}</div></section>""")

PAGES["whats-included.html"] = ("What's included in Novaterra", "The apps, tools and settings that come with Novaterra: files, browser, photos, video, documents, Task Manager, light and dark look, graphics drivers and more.", f"""
<p class="lead">You can start working straight after setting up. Everything here is part of the system.</p>{shot("settings", "Settings in the light look", first=True)}
<h2>Apps</h2>{rows([("Files", "Folders, network drives, USB sticks and archives, with undo."), ("Web browser", "A private browser that blocks ads and trackers."), ("Photos, videos and music", "Opens the usual formats, and photos and videos from a phone."), ("Documents", "Reads PDFs. The Store has free office apps."), ("Task Manager", "What's running, what it uses, and which apps start with the PC."), ("Store", "Thousands of free apps. They update by themselves every day."), ("Screenshot, calculator, text editor, terminal", "In the Start menu, ready to use.")])}
<h2>Looks</h2>{rows([("Light or dark", "Or automatic, by the time of day."), ("Colours", "Pick the colour of buttons and highlights."), ("Wallpapers", "Several to choose from. One changes slowly through the day."), ("Sharp on any screen", "Text and icons are drawn at your screen's own size, also with two screens.")])}
<h2>The technical side</h2>{rows([("Graphics drivers", "Drivers for AMD and Intel are included. The right NVIDIA driver is an add-on you switch on."), ("Drive encryption", "Optional. The PC's security chip opens the drive, and you get a recovery key."), ("Secure Boot", "Novaterra starts with it switched on."), ("For developers", "Git, Python, Node and PowerShell commands are there. Larger tools are fetched from their makers the first time you use them.")])}""")

PAGES["windows-apps.html"] = ("Windows apps on Novaterra: what works", "How Novaterra opens Windows installers, how many apps worked in our tests, and which kinds don't work.", f"""
<p class="lead">Most ordinary Windows apps install and open. Some don't, and it's better to know that before you switch.</p>
<h2>What we tested</h2><p>We took 250 widely used Windows apps. A test program downloaded each one from its maker, installed it as a person would, opened it and took a picture. <strong>229 of the 250 installed and opened.</strong> These tests ran in virtual PCs on 30 December 2026. Opening isn't the same as every feature working, so try the apps you depend on.</p>
<h2>How it works</h2><p>Windows apps run through a compatibility layer based on Wine, a free project that has been going since 1993. We add our own changes to it. Each app gets a space of its own, so removing one doesn't disturb the others.</p>
<h2>What doesn't work</h2><ul><li><strong>Apps that bring their own Windows driver</strong>, such as some hardware monitors, virtual drives and PDF printers.</li><li><strong>Games whose anti-cheat blocks Linux.</strong> Only their makers can change that.</li><li><strong>Mac apps.</strong></li></ul>
<p>Microsoft Office and Adobe Photoshop haven't been tested.</p><p>See also <a href="open-windows-installers.html">how to open a Windows installer</a> and the <a href="known-problems.html">known problems</a>.</p>""")

PAGES["guides.html"] = ("Novaterra how-tos", "Short guides to Novaterra: installing from a USB stick, opening Windows installers and keyboard shortcuts.", '<p class="lead">Short guides, one job each.</p>' + rows([
    ('<a href="install-from-usb.html">Install from a USB stick</a>', "Make the stick, try Novaterra without changing anything, then install it."), ('<a href="open-windows-installers.html">Open a Windows installer</a>', "Install a Windows app, open it and remove it again."), ('<a href="keyboard-shortcuts.html">Keyboard shortcuts</a>', "The Windows key, snapping, screenshots and the rest.")]))

PAGES["install-from-usb.html"] = ("How to install Novaterra from a USB stick", "Make a Novaterra USB stick, try the system without changing your PC, then install it beside Windows or on the whole drive.", f"""
<p class="lead">You can try Novaterra from the stick first. Nothing on the PC changes until you choose to install.</p>{STATE}
<h2>What you need</h2><ul><li>A 64-bit PC with at least 24 GB of free space on its drive</li><li>A USB stick of 8 GB or more. Everything on it will be erased.</li><li>A copy of your important files on another drive</li></ul>
<h2>Make the stick</h2><ol><li>Get the Novaterra file, which ends in <strong>.iso</strong>.</li><li>Open a USB writing tool, such as our own <a href="https://apps.scsoftwarehq.com/">SC USB Flasher</a>.</li><li>Choose the file, then the stick. Check its name and size twice.</li><li>Start, and wait until the tool says it's finished.</li></ol>
<h2>Try it</h2><ol><li>Leave the stick in and restart the PC.</li><li>Open the start-up menu as the PC switches on. The key is often <kbd>F12</kbd>, <kbd>F9</kbd>, <kbd>F8</kbd> or <kbd>Esc</kbd>.</li><li>Pick the stick, then <strong>Try</strong>.</li><li>Check Wi-Fi, sound and the screen brightness. On a laptop, close and open the lid.</li></ol>
<h2>Install it</h2><ol><li>Start from the stick again and pick <strong>Install</strong>.</li><li>Choose the drive. The installer shows what's on each one.</li><li>Choose whether to keep Windows next to Novaterra or erase the drive. <strong>Erasing can't be undone.</strong></li><li>Wait a few minutes, then restart without the stick and enter your name.</li></ol>{shot("installing", "The installer while it copies Novaterra")}""")

PAGES["open-windows-installers.html"] = ("How to open a Windows installer on Novaterra", "Install a Windows .exe or .msi on Novaterra, find it in the Start menu, and remove it again.", f"""
<p class="lead">It's the same as before: download, double-click, follow the steps.</p>
<h2>Install an app</h2><ol><li>Download the Windows version from the maker's own website.</li><li>Double-click the file. It can be an <strong>.exe</strong>, an <strong>.msi</strong> or a <strong>.zip</strong> with a program in it.</li><li>Novaterra asks if you trust the file. Carry on if you know where it came from.</li><li>Follow the app's own installer. The first Windows app takes a little longer, because Novaterra gets its Windows support ready once.</li><li>The app is now in your Start menu.</li></ol>
<h2>Remove an app</h2><p>Right-click the app in the Start menu and choose to remove it, or open <strong>Apps and services</strong>.</p>
<h2>If it doesn't open</h2><ul><li>Look for a Linux version. It opens with a double click too.</li><li>Try a slightly older version of the app.</li><li>Check the <a href="known-problems.html">known problems</a>.</li></ul>""")

PAGES["keyboard-shortcuts.html"] = ("Novaterra keyboard shortcuts", "Every main keyboard shortcut in Novaterra: Windows key, snapping, screenshots, clipboard history, Task Manager and more.", """
<p class="lead">If you know them from Windows, you know them here.</p><h2>Windows and desktop</h2>""" + keys([("Windows", "Start menu. Type to search."), ("Windows+Left", "Snap the window to the left half. Right, Up and Down work too."), ("Windows+Z", "Choose a window layout"), ("Alt+Tab", "Switch between apps"), ("Windows+Tab", "All open windows"), ("Windows+D", "Show the desktop"), ("Windows+M", "Minimise everything"), ("Alt+F4", "Close the window"), ("Windows+1", "Open the first app on the taskbar")])
+ "<h2>Tools</h2>" + keys([("Windows+E", "Files"), ("Windows+I", "Settings"), ("Windows+L", "Lock the PC"), ("Windows+V", "Clipboard history"), ("Windows+.", "Emoji"), ("Windows+Shift+S", "Take a picture of part of the screen"), ("Windows+P", "Choose what a second screen shows"), ("Windows+R", "Run a command"), ("Ctrl+Shift+Esc", "Task Manager")])
+ "<h2>Files</h2>" + keys([("Ctrl+C", "Copy. Ctrl + V pastes."), ("Ctrl+Z", "Undo, also for moved and deleted files"), ("Ctrl+Shift+N", "New folder"), ("Alt+Up", "One folder up")]))

PAGES["known-problems.html"] = ("Novaterra: known problems", "What doesn't work in Novaterra yet, kept up to date and in plain words.", """
<p class="lead">What doesn't work yet, in plain words.</p>""" + rows([("Real computers", "Testing so far has been in virtual PCs. This page will name the models that have been tried."), ("Anti-cheat", "Games whose anti-cheat blocks Linux don't run."), ("Windows drivers", "Windows apps that need their own Windows driver don't work."), ("Office and Photoshop", "Not tested."), ("Android apps", "They need Novaterra installed. They don't run while you're trying it from the stick."), ("Older NVIDIA cards", "Most cards from before 2014 only get the basic driver, so games are slow."), ("Languages", "The first set-up pages are in English. You pick your language, keyboard and time zone there."), ("Fingerprint readers", "They work on some laptops only.")]) + '<p>Found something else? <a href="mailto:support@scsoftwarehq.com">Tell us by email.</a></p>')

PAGES["privacy.html"] = ("Novaterra privacy", "What Novaterra and this website do with your information: no account, no ads, no tracking, and which connections your PC makes by itself.", """
<p class="lead">Novaterra has no accounts, no ads and no tracking.</p>
<h2>The operating system</h2><ul><li>We don't collect information about you or how you use your PC. Nothing is sent to SC Software.</li><li>Your PC contacts the internet by itself to check for updates, update apps, set the clock and test whether the connection works. As with any website, the servers that answer can see your internet address.</li><li>When a file you open needs an extra part, that part is fetched from its maker.</li><li>Apps and websites you use have their own privacy rules.</li></ul>
<h2>This website</h2><p>Like our other sites, it's hosted by GitHub and uses Cloudflare Web Analytics to count visits, without cookies. Details are in the <a href="https://scsoftwarehq.com/privacy/">SC Software privacy policy</a>.</p>
<p>Questions? <a href="mailto:support@scsoftwarehq.com">support@scsoftwarehq.com</a></p><p>Last changed on 30 December 2026.</p>""")

NOTE = "Novaterra uses free software by many people, among them Linux, KDE Plasma and Wine. It isn't connected with or approved by Microsoft or any other company named here. Windows is a trademark of the Microsoft group of companies."
def page(name, title, about, body):
    s = frame; url = URL + ("" if name == "index.html" else name); full = f"{title} | SC Software"
    s = re.sub(r"<title>.*?</title>", f"<title>{escape(full, False)}</title>", s)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + escape(about), s); s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + escape(full), s)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m[1] + escape(about), s); s = s.replace("https://quibbo.scsoftwarehq.com/\">\n<link rel=\"icon\"", f"{url}\">\n<link rel=\"icon\"")
    s = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1] + url, s); s = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m[1] + url, s); s = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m[1] + URL + "assets/img/share.jpg", s)
    if not LIVE: s = s.replace('content="index, follow"', 'content="noindex, nofollow"')
    s = s.replace('<link rel="icon" href="./favicon-32.png"', '<link rel="icon" href="./favicon.svg" type="image/svg+xml">\n<link rel="icon" href="./favicon-32.png"', 1)
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Novaterra", "item": URL}] + ([] if name == "index.html" else [{"@type": "ListItem", "position": 2, "name": title, "item": url}])
    data = {"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "name": title, "description": about, "url": url, "dateModified": DAY, "publisher": {"@type": "Organization", "name": "SC Software", "url": "https://scsoftwarehq.com/"}}, {"@type": "BreadcrumbList", "itemListElement": crumbs}]}
    if name == "index.html": data["@graph"].append({"@type": "SoftwareApplication", "name": "Novaterra", "applicationCategory": "OperatingSystem", "operatingSystem": "Novaterra", "url": URL, "description": about})
    s = s.replace("</head>", f'<link rel="stylesheet" href="assets/novaterra.css?v=1">\n<script type="application/ld+json">{json.dumps(data)}</script>\n</head>', 1)
    s = re.sub(r'<body class="[^"]*" data-field="[^"]*">', '<body class="hq nt" data-field="#2f6bff,#22b8e6,#1ba6a6,#7c5cff">', s)
    s = s.replace('class="sc-family__home" aria-current="page"', 'class="sc-family__home"')
    menu = "".join(f'<a href="{"./" if a == "index.html" else a}"{" aria-current=page" if a == name else ""}>{b}</a>' for a, b in MENU)
    s = re.sub(r'(<header.*?<a class="logo" href=")[^"]*("><img src=")[^"]*(".*?>)SC Software</a>', lambda m: m[1] + "./" + m[2] + "favicon.svg" + m[3] + "Novaterra</a>", s, count=1, flags=re.S)
    s = re.sub(r'(<nav class="nav" aria-label="Main">).*?</nav>', lambda m: m[1] + menu + "</nav>", s, flags=re.S); s = re.sub(r'(<nav class="menu-panel" aria-label="Main">).*?</nav>', lambda m: m[1] + menu + "</nav>", s, flags=re.S)
    if name != "index.html":
        up = '<a href="./">Novaterra</a>' + (' / <a href="guides.html">How-tos</a>' if name in ("install-from-usb.html", "open-windows-installers.html", "keyboard-shortcuts.html") else "")
        body = f'<section class="nt-page"><div class="wrap"><p class="nt-crumb">{up}</p><h1>{title}</h1><div class="nt-body">{body}</div></div></section>'
    s = re.sub(r'<main id="main">.*?</main>', lambda m: f'<main id="main">{body}\n</main>', s, flags=re.S)
    s = s.replace('<p class="legal-line">', f'<p class="legal-line">{NOTE}</p>\n    <p class="legal-line">', 1); s = s.replace("<li><a href=\"https://quibbo.scsoftwarehq.com/\" target=\"_blank\" rel=\"noopener\">Quibbo</a></li>", '<li><a href="https://quibbo.scsoftwarehq.com/" target="_blank" rel="noopener">Quibbo</a></li><li><a href="./">Novaterra</a></li>', 1)
    s = s.replace('<h4>Legal</h4><ul>', '<h4>Legal</h4><ul><li><a href="privacy.html">Novaterra privacy</a></li>', 1)
    left = re.findall(r"quibbo(?!\.scsoftwarehq\.com/\" target|</a>)", re.sub(r"<script>.*?</script>", "", s, flags=re.S), re.I); assert not left, (name, left)
    assert "\u2014" not in body and "\u2013" not in body, name
    (HERE / name).write_text(s, encoding="utf-8", newline="\n")
for name, (title, about, body) in PAGES.items(): page(name, title, about, body); assert len(about) < 175, (name, len(about))
(HERE / "assets/novaterra.css").write_text(CSS, encoding="utf-8", newline="\n"); (HERE / "CNAME").write_text("novaterra.scsoftwarehq.com\n")
(HERE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}sitemap.xml\n" if LIVE else "User-agent: *\nDisallow: /\n")
(HERE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{URL}{'' if n == 'index.html' else n}</loc><lastmod>{DAY}</lastmod></url>\n" for n in PAGES) + "</urlset>\n")
print(len(PAGES), "pages,", "live" if LIVE else "draft")
