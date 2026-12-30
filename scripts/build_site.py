#!/usr/bin/env python3
"""Builds novaterra.scsoftwarehq.com into this folder. The frame (head, menu, footer, moving background) is taken from the Quibbo page, so the sites stay one family.
python scripts/build_site.py [--live]   without --live every page tells search engines to stay away."""
import json, re, sys
from pathlib import Path
from html import escape
HERE = Path(__file__).resolve().parent.parent; URL = "https://novaterra.scsoftwarehq.com/"; LIVE = "--live" in sys.argv; DAY = "2026-12-30"
frame = Path("C:/dev/quibbo-site/index.html").read_text(encoding="utf-8")
MENU = [("index.html", "Home"), ("whats-included.html", "What's included"), ("windows-apps.html", "Windows apps"), ("guides.html", "How-tos"), ("compatibility.html", "Compatibility")]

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
.nt-hero h1 { font-size: clamp(2.2rem, 1.4rem + 3.6vw, 4.2rem); letter-spacing: -.035em; max-width: 24ch; margin: 0; }
.nt-hero .lead { max-width: 58ch; } .nt-hero .nt-shot { margin-top: var(--sp-3); }
.nt-state a { color: var(--brand); } .nt-state { display: inline-block; margin: var(--sp-2) 0 0; padding: 10px 14px; border-left: 3px solid var(--brand); background: var(--surface); color: var(--text-2); }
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
    return f'<figure class="nt-shot"><img src="assets/img/{name}.webp?v=2" alt="{escape(alt)}" width="1600" height="900"{" fetchpriority=high" if first else " loading=lazy"}>{f"<figcaption>{text}</figcaption>" if text else ""}</figure>'
def rows(items): return '<ul class="nt-list">' + "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in items) + "</ul>"
def keys(items): return "<table><thead><tr><th>Press</th><th>What it does</th></tr></thead><tbody>" + "".join("<tr><td>" + " + ".join(f"<kbd>{k}</kbd>" for k in a.split("+")) + f"</td><td>{b}</td></tr>" for a, b in items) + "</tbody></table>"
STATE = '<p class="nt-state">Novaterra 27 is being tested now. <a href="https://scsoftwarehq.com/follow/">Follow us</a> to hear when the download opens.</p>'

PAGES = {}
PAGES["index.html"] = ("Novaterra: a free desktop system that opens Windows apps", "Novaterra is a free operating system for desktops and laptops. It looks and works the way you're used to, and opens Windows, Linux and Android apps with a double click.", f"""
<section class="nt-hero"><div class="wrap"><div class="p-id"><img src="favicon.svg" alt="" width="56" height="56"><div><p class="p-name">Novaterra</p><p class="p-eyebrow">Free desktop operating system</p></div></div>
<h1>A fresh start for your PC.</h1><p class="lead">Novaterra looks good, feels familiar and runs most of the apps you already have. Open Windows, Linux and Android apps with a double click and use them side by side. It's free, and your PC stays yours.</p>
<p class="p-ctas"><a class="btn btn--primary" href="whats-included.html">See what's included</a> <a class="btn btn--ghost" href="windows-apps.html">Your Windows apps</a></p>{STATE}
{shot("two-windows", "The Novaterra desktop with the file manager and a photo side by side, and the taskbar below", first=True)}</div></section>
<section class="section"><div class="wrap">
<div class="nt-row"><div><h2>Your apps come with you</h2><p>Download the installer from the maker's website and double-click it, the same as always. We tried 250 popular Windows apps, and 229 of them installed and opened.</p><p><a href="windows-apps.html">Windows apps on Novaterra</a></p></div>{shot("start", "The Start menu open above the taskbar")}</div>
<div class="nt-row"><div><h2>You already know how to use it</h2><p>Press the Windows key and type. Snap windows side by side, flip between them with Alt and Tab, and right-click where you always did. Your hands will find everything.</p><p><a href="keyboard-shortcuts.html">All shortcuts</a></p></div>{shot("search", "Typing in the Start menu finds an app at once")}</div>
<div class="nt-row"><div><h2>Make it look like yours</h2><p>Go light, dark, or let it follow the time of day. Choose your own colours and a wallpaper that suits you. Text stays crisp on every screen, from a small laptop to a 4K monitor.</p></div>{shot("settings", "Settings in the light look")}</div>
<div class="nt-row"><div><h2>Updates look after themselves</h2><p>New versions arrive in the background and are ready the next time you start. Novaterra keeps the version you had, and returns to it by itself if the new one doesn't start.</p></div>{shot("desktop", "The Novaterra desktop with its taskbar")}</div>
<div class="nt-row"><div><h2>Ready in minutes</h2><p>Try it from a USB stick first. When you like it, install it next to Windows or on its own, type your name, and you're on the desktop.</p><p><a href="install-from-usb.html">How installing works</a></p></div>{shot("installing", "The Novaterra installer at work")}</div>
</div></section>
<section class="section"><div class="wrap"><h2>Good to have</h2>{rows([("Free", "The whole system, with its updates."), ("Private", "Your files and what you do with them stay on your PC. Error reports are anonymous, with a switch to turn them off."), ("No account", "Your name is all it asks for."), ("Calm", "The Start menu, the lock screen and Settings are free of advertising."), ("Secure", "Drive encryption with a recovery key, Secure Boot and automatic updates.")])}</div></section>""")

PAGES["whats-included.html"] = ("What's included in Novaterra", "The apps, tools and settings that come with Novaterra: files, browser, photos, video, documents, Task Manager, light and dark look, graphics drivers and more.", f"""
<p class="lead">Everything you need on day one is already there: browse, watch, read, sort your photos and get to work.</p>{shot("start", "The Start menu with the apps that come with Novaterra", first=True)}
<h2>Apps</h2>{rows([("Files", "Folders, network drives, USB sticks and archives, with undo."), ("Web browser", "A private browser that blocks ads and trackers."), ("Photos, videos and music", "Opens the usual formats, and photos and videos from a phone."), ("Documents", "Reads PDFs. The Store has free office apps."), ("Task Manager", "See what's running and choose which apps start with the PC."), ("Store", "Thousands of free apps. They update by themselves every day."), ("Screenshot, calculator, text editor, terminal", "In the Start menu, ready to use.")])}
<h2>Looks</h2>{shot("settings", "Settings in the light look")}{rows([("Light or dark", "Or automatic, by the time of day."), ("Colours", "Pick the colour of buttons and highlights."), ("Wallpapers", "Several to choose from. One changes slowly through the day."), ("Sharp on any screen", "Text and icons are drawn at your screen's own size, also with two screens.")])}
<h2>The technical side</h2>{shot("taskmanager", "Task Manager in Novaterra")}{rows([("Graphics drivers", "Drivers for AMD and Intel are included. The right NVIDIA driver is an add-on you switch on."), ("Drive encryption", "Optional. The PC's security chip opens the drive, and you get a recovery key."), ("Secure Boot", "Novaterra starts with it switched on."), ("For developers", "Git, Python, Node and PowerShell commands are there. Larger tools are fetched from their makers the first time you use them.")])}""")

PAGES["windows-apps.html"] = ("Your Windows apps on Novaterra", "Run Windows apps on Novaterra: double-click the installer and go. 229 of the 250 popular apps we tried installed and opened.", f"""
<p class="lead">Keep the apps you like. Double-click a Windows installer, follow its steps, and the app is in your Start menu.</p>{shot("search", "Finding an app by typing in the Start menu", first=True)}
<h2>229 of 250 popular apps, and counting</h2><p>We took 250 widely used Windows apps, downloaded each one from its maker, installed it as you would and opened it. <strong>229 installed and opened, which is 92%.</strong> We keep fixing what's left and have started on a second list of over 200 apps.</p>
<h2>What makes it work</h2><ul><li><strong>Nothing to set up.</strong> Novaterra sees what an app needs and gets it for you.</li><li><strong>Old and new.</strong> It runs .exe and .msi installers, and programs that come in a .zip.</li><li><strong>Tidy.</strong> Each app has a space of its own, so removing one leaves the others alone.</li><li><strong>Built on solid ground.</strong> The Windows support is based on Wine, a free project started in 1993, with our own improvements on top.</li></ul>
<h2>Check your favourites first</h2><p>Our test opens each app; it doesn't try every feature. For an app you rely on, look at the <a href="compatibility.html">compatibility page</a> before you switch.</p><p>Ready to go? Here's <a href="open-windows-installers.html">how to open a Windows installer</a>.</p>""")

PAGES["guides.html"] = ("Novaterra how-tos", "Short guides to Novaterra: installing from a USB stick, opening Windows installers and keyboard shortcuts.", '<p class="lead">Short guides, one job each.</p>' + rows([
    ('<a href="install-from-usb.html">Install from a USB stick</a>', "Make the stick, try Novaterra without changing anything, then install it."), ('<a href="open-windows-installers.html">Open a Windows installer</a>', "Install a Windows app, open it and remove it again."), ('<a href="keyboard-shortcuts.html">Keyboard shortcuts</a>', "The Windows key, snapping, screenshots and the rest.")]))

PAGES["install-from-usb.html"] = ("How to install Novaterra from a USB stick", "Make a Novaterra USB stick, try the system without changing your PC, then install it beside Windows or on the whole drive.", f"""
<p class="lead">Take Novaterra for a spin straight from the stick. Your PC stays as it is until you choose to install.</p>{STATE}
<h2>What you need</h2><ul><li>A 64-bit PC with at least 24 GB of free space on its drive</li><li>A USB stick of 8 GB or more. Everything on it will be erased.</li><li>A copy of your important files on another drive</li></ul>
<h2>Make the stick</h2><ol><li>Get the Novaterra file, which ends in <strong>.iso</strong>.</li><li>Open a USB writing tool, such as our own <a href="https://apps.scsoftwarehq.com/">SC USB Flasher</a>.</li><li>Choose the file, then the stick. Check its name and size twice.</li><li>Start, and wait until the tool says it's finished.</li></ol>
<h2>Try it</h2><ol><li>Leave the stick in and restart the PC.</li><li>Open the start-up menu as the PC switches on. The key is often <kbd>F12</kbd>, <kbd>F9</kbd>, <kbd>F8</kbd> or <kbd>Esc</kbd>.</li><li>Pick the stick, then <strong>Try</strong>.</li><li>Check Wi-Fi, sound and the screen brightness. On a laptop, close and open the lid.</li></ol>
<h2>Install it</h2><ol><li>Start from the stick again and pick <strong>Install</strong>.</li><li>Choose the drive. The installer shows what's on each one.</li><li>Keep Windows next to Novaterra, or give Novaterra the whole drive. <strong>Using the whole drive erases it for good.</strong></li><li>Wait a few minutes, then restart without the stick and enter your name.</li></ol>{shot("installing", "The installer while it copies Novaterra")}""")

PAGES["open-windows-installers.html"] = ("How to open a Windows installer on Novaterra", "Install a Windows .exe or .msi on Novaterra, find it in the Start menu, and remove it again.", f"""
<p class="lead">It's the same as before: download, double-click, follow the steps.</p>
<h2>Install an app</h2><ol><li>Download the Windows version from the maker's own website.</li><li>Double-click the file. It can be an <strong>.exe</strong>, an <strong>.msi</strong> or a <strong>.zip</strong> with a program in it.</li><li>Novaterra asks if you trust the file. Carry on if you know where it came from.</li><li>Follow the app's own installer. The first Windows app takes a little longer, because Novaterra gets its Windows support ready once.</li><li>The app is now in your Start menu.</li></ol>
{shot("files", "The file manager with documents and folders")}<h2>Remove an app</h2><p>Right-click the app in the Start menu and choose to remove it, or open <strong>Apps and services</strong>.</p>
<h2>If it doesn't open</h2><ul><li>Look for a Linux version. It opens with a double click too.</li><li>Try a slightly older version of the app.</li><li>Look it up on the <a href="compatibility.html">compatibility page</a>.</li></ul>""")

PAGES["keyboard-shortcuts.html"] = ("Novaterra keyboard shortcuts", "Every main keyboard shortcut in Novaterra: Windows key, snapping, screenshots, clipboard history, Task Manager and more.", """
<p class="lead">If you know them from Windows, you know them here.</p>""" + shot("overview", "All open windows after pressing Windows and Tab", first=True) + "<h2>Windows and desktop</h2>" + keys([("Windows", "Start menu. Type to search."), ("Windows+Left", "Snap the window to the left half. Right, Up and Down work too."), ("Windows+Z", "Choose a window layout"), ("Alt+Tab", "Switch between apps"), ("Windows+Tab", "All open windows"), ("Windows+D", "Show the desktop"), ("Windows+M", "Minimise everything"), ("Alt+F4", "Close the window"), ("Windows+1", "Open the first app on the taskbar")])
+ "<h2>Tools</h2>" + keys([("Windows+E", "Files"), ("Windows+I", "Settings"), ("Windows+L", "Lock the PC"), ("Windows+V", "Clipboard history"), ("Windows+.", "Emoji"), ("Windows+Shift+S", "Take a picture of part of the screen"), ("Windows+P", "Choose what a second screen shows"), ("Windows+R", "Run a command"), ("Ctrl+Shift+Esc", "Task Manager")])
+ "<h2>Files</h2>" + keys([("Ctrl+C", "Copy. Ctrl + V pastes."), ("Ctrl+Z", "Undo, also for moved and deleted files"), ("Ctrl+Shift+N", "New folder"), ("Alt+Up", "One folder up")]))

PAGES["compatibility.html"] = ("Novaterra compatibility", "Which PCs, apps and games suit Novaterra, and what to check before you switch.", """
<p class="lead">Most everyday PCs and apps suit Novaterra. This page helps you check yours.</p>
<h2>Your PC</h2>""" + rows([("What you need", "A 64-bit PC with at least 24 GB of free space on its drive."), ("Graphics", "Drivers for AMD and Intel are built in. The right NVIDIA driver is one switch away. Most NVIDIA cards from before 2014 get the basic driver, which suits office work better than games."), ("Fingerprint readers", "Supported on some laptops. Your password works on all of them."), ("Tested on", "Virtual PCs so far. Real models are next, and we'll list them here.")])
+ "<h2>Your apps</h2>" + rows([("Windows apps", "229 of the 250 popular apps we tried installed and opened."), ("Linux apps", "The Store has thousands, and downloaded packages open with a double click."), ("Android apps", "Available once Novaterra is installed on the drive."), ("Office and Photoshop", "We haven't tried these two. The Store has free office apps that open Office files."), ("Apps with a Windows driver", "Some hardware monitors, virtual drives and PDF printers bring a Windows driver of their own. Those need Windows. Printing to PDF is built in.")])
+ "<h2>Your games</h2>" + rows([("Anti-cheat", "Some online games only allow Windows. Their makers decide that, so check your game first.")])
+ '<p>Not sure about something? <a href="mailto:support@scsoftwarehq.com">Ask us by email.</a></p>')

PAGES["privacy.html"] = ("Novaterra privacy", "What Novaterra and this website do with your information: no account, no ads, anonymous error reports you can turn off, and which connections your PC makes by itself.", """
<p class="lead">Novaterra needs no account and shows no ads. It can send us anonymous error reports and a weekly count, and each has its own switch.</p>
<h2>What we never receive</h2><p>Your name, your files or their names, passwords, what you type, the websites you visit, which apps you install, serial numbers, or anything that tells your computer apart from others.</p>
<h2>Anonymous error reports</h2><p>When a part of Novaterra crashes, a driver or service fails, an update has to be undone, or the computer stops without being shut down, it sends us a short report so we can fix the cause. It holds the Novaterra version, the PC's model, which part failed, the error message and where in the program it happened. Before anything leaves your PC, names, file and folder names, email and network addresses and serial numbers are removed from it. Crashes of apps you installed are not reported.</p>
<h2>The weekly count</h2><p>Once a week your PC tells us that one more computer uses Novaterra: the version, whether it's a new installation, the PC's model, processor and amount of memory, and which graphics, sound and network parts it has and whether they have a driver. That tells us how many people use it and what hardware to work on. There is no number or name in it, so we can't link one week to the next.</p>
<h2>Where it goes, and how to turn it off</h2><p>Both go to our own service, run on Cloudflare, Inc. Your internet address is used only to stop floods of messages and we don't store it. Error reports are kept for 180 days and the count for a year, and only we can read them. This is our legitimate interest in making Novaterra work. Both are on by default. You can turn them off while setting up, or at any time in Apps and services, under Privacy. That also deletes reports not yet sent.</p>
<h2>Other connections</h2><ul><li>Your PC checks for updates, updates apps, sets the clock and tests whether the connection works. As with any website, the servers that answer can see your internet address.</li><li>When a file you open needs an extra part, that part is fetched from its maker.</li><li>Apps and websites you use have their own privacy rules.</li></ul>
<h2>This website</h2><p>Like our other sites, it's hosted by GitHub and uses Cloudflare Web Analytics to count visits, without cookies. Details are in the <a href="https://scsoftwarehq.com/privacy/">SC Software privacy policy</a>.</p>
<p>Questions? <a href="mailto:support@scsoftwarehq.com">support@scsoftwarehq.com</a></p><p>Last changed on 30 December 2026.</p>""")

NOTE = "Novaterra uses free software by many people, among them Linux, KDE Plasma and Wine. It isn't connected with or approved by Microsoft or any other company named here. Windows is a trademark of the Microsoft group of companies."
def page(name, title, about, body):
    s = frame; url = URL + ("" if name == "index.html" else name); full = f"{title} | SC Software"
    s = re.sub(r"<title>.*?</title>", f"<title>{escape(full, False)}</title>", s)
    s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m[1] + escape(about), s); s = re.sub(r'(<meta property="og:title" content=")[^"]*', lambda m: m[1] + escape(full), s)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*', lambda m: m[1] + escape(about), s); s = s.replace("https://quibbo.scsoftwarehq.com/\">\n<link rel=\"icon\"", f"{url}\">\n<link rel=\"icon\"")
    s = re.sub(r'(<link rel="canonical" href=")[^"]*', lambda m: m[1] + url, s); s = re.sub(r'(<meta property="og:url" content=")[^"]*', lambda m: m[1] + url, s); s = re.sub(r'(<meta property="og:image" content=")[^"]*', lambda m: m[1] + URL + "assets/img/share.jpg?v=3", s)
    if not LIVE: s = s.replace('content="index, follow"', 'content="noindex, nofollow"')
    s = s.replace('<link rel="icon" href="./favicon-32.png"', '<link rel="icon" href="./favicon.svg" type="image/svg+xml">\n<link rel="icon" href="./favicon-32.png"', 1)
    crumbs = [{"@type": "ListItem", "position": 1, "name": "Novaterra", "item": URL}] + ([] if name == "index.html" else [{"@type": "ListItem", "position": 2, "name": title, "item": url}])
    data = {"@context": "https://schema.org", "@graph": [{"@type": "WebPage", "name": title, "description": about, "url": url, "dateModified": DAY, "publisher": {"@type": "Organization", "name": "SC Software", "url": "https://scsoftwarehq.com/"}}, {"@type": "BreadcrumbList", "itemListElement": crumbs}]}
    if name == "index.html": data["@graph"].append({"@type": "SoftwareApplication", "name": "Novaterra", "applicationCategory": "OperatingSystem", "operatingSystem": "Novaterra", "url": URL, "description": about})
    s = s.replace("</head>", f'<link rel="stylesheet" href="assets/novaterra.css?v=3">\n<script type="application/ld+json">{json.dumps(data)}</script>\n</head>', 1)
    s = re.sub(r'<body class="[^"]*" data-field="[^"]*">', '<body class="hq nt" data-field="#2f6bff,#22b8e6,#1ba6a6,#7c5cff">', s)
    s = s.replace('class="sc-family__home" aria-current="page"', 'class="sc-family__home"')
    menu = "".join(f'<a href="{"./" if a == "index.html" else a}"{" aria-current=page" if a == name else ""}>{b}</a>' for a, b in MENU)
    s = re.sub(r'(<header.*?<a class="logo" href=")[^"]*("><img src=")[^"]*(".*?>)SC Software</a>', lambda m: m[1] + "./" + m[2] + "favicon.svg" + m[3] + "Novaterra</a>", s, count=1, flags=re.S)
    s = re.sub(r'(<nav class="nav" aria-label="Main">).*?</nav>', lambda m: m[1] + menu + "</nav>", s, flags=re.S); s = re.sub(r'(<nav class="menu-panel" aria-label="Main">).*?</nav>', lambda m: m[1] + menu + "</nav>", s, flags=re.S)
    if name != "index.html":
        up = '<a href="./">Novaterra</a>' + (' / <a href="guides.html">How-tos</a>' if name in ("install-from-usb.html", "open-windows-installers.html", "keyboard-shortcuts.html") else "")
        body = f'<section class="nt-page"><div class="wrap"><p class="nt-crumb">{up}</p><h1>{title}</h1><div class="nt-body">{body}</div></div></section>'
    s = re.sub(r'<main id="main">.*?</main>', lambda m: f'<main id="main">{body}\n</main>', s, flags=re.S)
    s = s.replace('<p class="legal-line">', f'<p class="legal-line">{NOTE}</p>\n    <p class="legal-line">', 1); s = s.replace('<a href="https://novaterra.scsoftwarehq.com/">Novaterra</a></div></nav>', '<a href="https://novaterra.scsoftwarehq.com/" aria-current="page">Novaterra</a></div></nav>')
    s = s.replace('<h4>Legal</h4><ul>', '<h4>Legal</h4><ul><li><a href="privacy.html">Novaterra privacy</a></li>', 1)
    left = re.findall(r"quibbo(?!\.scsoftwarehq\.com/\" target|</a>)", re.sub(r"<script>.*?</script>", "", s, flags=re.S), re.I); assert not left, (name, left)
    assert "\u2014" not in body and "\u2013" not in body, name
    (HERE / name).write_text(s, encoding="utf-8", newline="\n")
for name, (title, about, body) in PAGES.items(): page(name, title, about, body); assert len(about) < 175, (name, len(about))
(HERE / "known-problems.html").write_text(f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="referrer" content="strict-origin-when-cross-origin"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; base-uri 'none'; form-action 'none'"><title>Novaterra compatibility</title><link rel="canonical" href="{URL}compatibility.html"><meta http-equiv="refresh" content="0; url=compatibility.html"></head><body><a href="compatibility.html">Novaterra compatibility</a></body></html>\n', encoding="utf-8")      # its first address
(HERE / "assets/novaterra.css").write_text(CSS, encoding="utf-8", newline="\n"); (HERE / "CNAME").write_text("novaterra.scsoftwarehq.com\n")
(HERE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {URL}sitemap.xml\n" if LIVE else "User-agent: *\nDisallow: /\n")
(HERE / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{URL}{'' if n == 'index.html' else n}</loc><lastmod>{DAY}</lastmod></url>\n" for n in PAGES) + "</urlset>\n")
print(len(PAGES), "pages,", "live" if LIVE else "draft")
