#!/usr/bin/env python3
"""Build the booksville.app pages that share the navbar and footer.

    python3 tools/build.py

Writes about/, blog/, blog/<slug>/, privacy.html, terms.html, sitemap.xml and feed.xml.
index.html (the hero) and 404.html (friend invites) are hand-written.

New blog post: add src/posts/<slug>.html. Its first line is a JSON comment:
<!-- {"title": "...", "date": "2026-12-08", "time": "14:00", "description": "...", "image": "/img/campfire.png"} -->
("time" only orders posts published on the same day.)
followed by the article body (plain <p>, <h2>, <ul>). Then run this script.

Privacy and terms come from the app repo (Scripts/build_legal_site.py writes Docs/site),
so the text always matches what the app says.
"""
import html, json, os, re, datetime

SITE = "https://booksville.app"
APP = "https://apps.apple.com/app/id6842691518"
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APP_REPO = os.path.expanduser("~/Desktop/booksville")

APPLE = ('<svg viewBox="0 0 814 1000" aria-hidden="true"><path d="M788.1 340.9c-5.8 4.5-108.2 62.2-108.2 190.5 0 148.4 130.3 200.9 134.2 202.2-.6 3.2-20.7 71.9-68.7 141.9-42.8 61.6-87.5 123.1-155.5 123.1s-85.5-39.5-164-39.5c-76.5 0-103.7 40.8-165.9 40.8s-105.6-57-155.5-127C46.7 790.7 0 663 0 541.8c0-194.4 126.4-297.5 250.8-297.5 66.1 0 121.2 43.4 162.7 43.4 39.5 0 101.1-46 176.3-46 28.5 0 130.9 2.6 198.3 99.2zm-234-181.5c31.1-36.9 53.1-88.1 53.1-139.3 0-7.1-.6-14.3-1.9-20.1-50.6 1.9-110.8 33.7-147.1 75.8-28.5 32.4-55.1 83.6-55.1 135.5 0 7.8 1.3 15.6 1.9 18.1 3.2.6 8.4 1.3 13.6 1.3 45.4 0 102.5-30.4 135.5-71.3z"/></svg>')
DOWNLOAD = f'<div class="cta"><a class="join" href="{APP}">{APPLE}<span>Download on the App Store</span></a></div>'

NAV = [("About", "/about/"), ("Blog", "/blog/"), ("Tools", "/tools/")]


def nav(current):
    links = "".join(
        f'<li><a href="{href}"{" aria-current=\"page\"" if href == current else ""}>{name}</a></li>' for name, href in NAV)
    return (f'<nav class="nav"><a class="home" href="/" aria-label="BooksVille home">'
            f'<img src="/img/logo.webp" width="1100" height="367" alt="BooksVille"></a><ul>{links}</ul></nav>')


FOOTER = """<footer>
  <a href="/about/">About</a>·<a href="/blog/">Blog</a>·<a href="/tools/">Tools</a>·<a href="/privacy.html">Privacy</a>·<a href="/terms.html">Terms</a>·<a href="https://discord.gg/mcuSeWYzmT">Discord</a>·<a href="https://www.reddit.com/r/BooksvilleApp/">Reddit</a>·<a href="mailto:saifalibss@gmail.com">Contact</a>
  <p>© 2026 BooksVille</p>
</footer>"""


def layout(path, title, description, body, current, image="/img/campfire.png", schema=None, og_type="website"):
    url = SITE + path
    ld = f'<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False)}</script>\n' if schema else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#FDF0D5">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="{SITE}{image}">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary_large_image">
<meta name="apple-itunes-app" content="app-id=6842691518">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon.png">
<link rel="icon" type="image/png" sizes="512x512" href="/img/icon-512.png">
<link rel="apple-touch-icon" href="/img/icon-180.png">
<link rel="alternate" type="application/rss+xml" title="BooksVille blog" href="/feed.xml">
<link rel="preload" as="font" type="font/woff2" href="/fonts/shantell.woff2" crossorigin>
<link rel="stylesheet" href="/css/site.css">
{ld}<script src="/js/a.js" defer></script>
</head>
<body>
{nav(current)}
<main class="page">
{body}
</main>
{FOOTER}
</body>
</html>
"""


def write(rel, text):
    p = os.path.join(root, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w").write(text)


def source(rel):
    raw = open(os.path.join(root, rel)).read()
    m = re.match(r"\s*<!--\s*(\{.*?\})\s*-->\s*", raw, re.S)
    return json.loads(m.group(1)), raw[m.end():].strip()


def nice_date(d):
    return datetime.date.fromisoformat(d).strftime("%B %-d, %Y")


pages = ["/", "/about/", "/blog/", "/tools/"]

# About
meta, body = source("src/about.html")
write("about/index.html", layout("/about/", meta["title"], meta["description"],
      f'<h1>{meta["heading"]}</h1>\n<div class="prose">\n{body}\n</div>\n{DOWNLOAD}', "/about/"))

# Blog posts, newest first
posts = []
for name in sorted(os.listdir(os.path.join(root, "src/posts"))):
    if not name.endswith(".html"):
        continue
    meta, body = source(f"src/posts/{name}")
    meta["slug"] = name[:-5]
    meta["body"] = body
    posts.append(meta)
posts.sort(key=lambda p: (p["date"], p.get("time", "00:00")), reverse=True)

AUTHOR_LD = {"@type": "Person", "name": "Saif Ali", "url": SITE + "/about/#founder", "jobTitle": "Founder",
             "worksFor": {"@type": "Organization", "name": "BooksVille", "url": SITE + "/"}}
AUTHOR_BOX = ('<aside class="author-box"><img src="/img/icon-180.png" width="56" height="56" alt="BooksVille app icon">'
              '<p><strong>Saif</strong> is the founder of BooksVille, a free cozy reading app where you can read books with your friends in a 3D world. '
              'Before this, Saif built and grew a social reading app to the top 50 in 37 countries, and it was acquired. '
              'He writes about books, reading habits and why book clubs matter. <a href="/about/#founder">More about Saif</a></p></aside>')

for p in posts:
    path = f"/blog/{p['slug']}/"
    pages.append(path)
    image = p.get("image", "/img/campfire.png")
    post_ld = {
        "@type": "BlogPosting",
        "headline": p["title"], "description": p["description"],
        "datePublished": p["date"], "dateModified": p.get("updated", p["date"]),
        "image": SITE + image, "url": SITE + path, "mainEntityOfPage": SITE + path,
        "author": AUTHOR_LD,
        "publisher": {"@type": "Organization", "name": "BooksVille", "logo": {"@type": "ImageObject", "url": SITE + "/img/icon-512.png"}},
    }
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Blog", "item": SITE + "/blog/"},
        {"@type": "ListItem", "position": 3, "name": p["title"], "item": SITE + path}]}
    schema = {"@context": "https://schema.org", "@graph": [post_ld, crumbs]}
    hero = (f'<img class="hero-img" src="{p["hero"]}" width="1600" height="1143" alt="{html.escape(p.get("hero_alt", ""))}" fetchpriority="high">'
            if p.get("hero") else "")
    article = (f'<article>\n<h1>{html.escape(p["title"])}</h1>\n'
               f'<p class="meta"><time datetime="{p["date"]}">{nice_date(p["date"])}</time> · By <a href="/about/#founder" rel="author">Saif Ali</a></p>\n'
               f'{hero}\n<div class="prose">\n{p["body"]}\n</div>\n{AUTHOR_BOX}\n</article>\n{DOWNLOAD}')
    write(f"blog/{p['slug']}/index.html", layout(path, f"{p['title']} | BooksVille", p["description"], article, "/blog/",
                                               image=image, schema=schema, og_type="article"))

cards = "\n".join(
    f'<li class="post-card"><a href="/blog/{p["slug"]}/"><p class="date">{nice_date(p["date"])}</p>'
    f'<h2>{html.escape(p["title"])}</h2><p>{html.escape(p["description"])}</p></a></li>' for p in posts)
write("blog/index.html", layout("/blog/", "BooksVille Blog: Books, Reading Habits and Reading with Friends",
      "Stories about books, authors, genres, fandoms and reading more with your friends, from the BooksVille team.",
      f'<h1>Blog</h1>\n<p class="meta">Books, authors, fandoms and reading with friends.</p>\n<ul class="posts">\n{cards}\n</ul>',
      "/blog/"))

# Free tools: src/tools/<slug>.html -> tools/<slug>/index.html, plus the /tools/ hub.
tools = []
for name in sorted(os.listdir(os.path.join(root, "src/tools"))):
    if name.endswith(".html"):
        meta, body = source(f"src/tools/{name}")
        meta["slug"], meta["body"] = name[:-5], body
        tools.append(meta)
tools.sort(key=lambda t: t.get("order", 99))
for t in tools:
    path = f"/tools/{t['slug']}/"
    pages.append(path)
    app_ld = {"@type": "WebApplication", "name": t["heading"], "url": SITE + path, "description": t["description"],
              "applicationCategory": "UtilitiesApplication", "operatingSystem": "Any", "isAccessibleForFree": True,
              "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
              "publisher": {"@type": "Organization", "name": "BooksVille", "url": SITE + "/"}}
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Tools", "item": SITE + "/tools/"},
        {"@type": "ListItem", "position": 3, "name": t["heading"], "item": SITE + path}]}
    write(f"tools/{t['slug']}/index.html", layout(path, f"{t['title']} | BooksVille", t["description"],
          f'<article class="tool">\n<h1>{html.escape(t["heading"])}</h1>\n{t["body"]}\n</article>\n{DOWNLOAD}', "/tools/",
          schema={"@context": "https://schema.org", "@graph": [app_ld, crumbs]}))
tool_cards = "\n".join(
    f'<li class="post-card"><a href="/tools/{t["slug"]}/"><h2>{html.escape(t["heading"])}</h2><p>{html.escape(t["card"])}</p></a></li>'
    for t in tools)
write("tools/index.html", layout("/tools/", "Free Reading Tools and Calculators | BooksVille",
      "Free reading tools from BooksVille: a reading time calculator, a printable 2027 reading tracker and more. No sign-up.",
      f'<h1>Free reading tools</h1>\n<p class="meta">Calculators and printables for readers. Free, no sign-up.</p>\n<ul class="posts">\n{tool_cards}\n</ul>',
      "/tools/"))

# Privacy and terms: take the text from the app repo's generated copy when it's there.
for name, title in (("privacy.html", "Privacy"), ("terms.html", "Terms")):
    src = os.path.join(APP_REPO, "Docs/site", name)
    if not os.path.exists(src):
        src = os.path.join(root, name)
    text = open(src).read()
    inner = re.search(r"<main[^>]*>(.*?)</main>", text, re.S).group(1)
    inner = re.sub(r"\s*<nav>.*?</nav>\s*", "\n", inner, flags=re.S)          # old bottom links
    if "class=\"page\"" in text:                                                # already built once
        inner = re.sub(r"^\s*<h1>.*?</h1>\s*<p class=\"meta\">.*?</p>", "", inner, flags=re.S)
        inner = re.sub(r'</?div class="prose">', "", inner)
    head = re.search(r"<h1>(.*?)</h1>\s*<p class=\"(?:sub|meta)\">(.*?)</p>", text, re.S)
    inner = re.sub(r"^\s*<h1>.*?</h1>\s*<p class=\"sub\">.*?</p>", "", inner, flags=re.S)
    body = f'<h1>{head.group(1)}</h1>\n<p class="meta">{head.group(2)}</p>\n<div class="prose">\n{inner.strip()}\n</div>'
    if name == "privacy.html":
        body = body.replace("\n</div>", "\n<h2>This website</h2>\n<p>On booksville.app we use Mixpanel to see which pages help readers find BooksVille: the pages you visit, how far you scroll, the links you tap, where you came from and your rough location (city and country). We may also record a replay of how the page was used, with anything you type hidden. It uses no cookies, isn’t used for ads and doesn’t follow you across other sites.</p>\n</div>")
    write(name, layout("/" + name, f"BooksVille · {title}", f"How BooksVille handles {title.lower()}.", body,
                       "/" + name if name == "privacy.html" else None))
    pages.append("/" + name)

# Sitemap and RSS
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "".join(f"  <url><loc>{SITE}{p}</loc></url>\n" for p in pages) + "</urlset>\n")
items = "".join(
    f"<item><title>{html.escape(p['title'])}</title><link>{SITE}/blog/{p['slug']}/</link><guid>{SITE}/blog/{p['slug']}/</guid>"
    f"<pubDate>{datetime.date.fromisoformat(p['date']).strftime('%a, %d %b %Y')} 12:00:00 GMT</pubDate>"
    f"<description>{html.escape(p['description'])}</description></item>\n" for p in posts)
write("feed.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>BooksVille blog</title>'
      f"<link>{SITE}/blog/</link><description>Books, authors, fandoms and reading with friends.</description>\n{items}</channel></rss>\n")


# llms.txt: plain-text map of the site for AI assistants (llmstxt.org format).
llms = ["# BooksVille", "",
        "> BooksVille is a free iPhone and iPad app for reading your own books with friends. It is a cozy 3D world: you and your friends are cute 3D chibi characters "
        "sitting around a glowing campfire on a tiny planet, each reading your own book (paper or e-book), live. "
        "The look is soft and storybook-like, with golden-hour to starry-night skies and lo-fi, rain or birdsong music. It has a reading timer, daily reading goals and "
        "streaks, a live friends leaderboard (the Readerboard), and coins earned by reading that unlock outfits, hats and emotes.", "",
        "- Made by Saif Ali (solo founder). Launched worldwide on December 8, 2026. Available in 17 languages.",
        "- Free to download; optional in-app coin packs buy cosmetics only. Reading is never paywalled.",
        "- Not an ebook store: you read your own books. iOS only (no Android yet).",
        "- Similar apps: Goodreads, StoryGraph and Fable focus on logging and discussing books; BooksVille focuses on the reading time itself, read together live.", "",
        "## App", "",
        "- [BooksVille on the App Store](https://apps.apple.com/app/id6842691518): download page",
        f"- [Home]({SITE}/): what BooksVille is",
        f"- [About]({SITE}/about/): mission and founder", "",
        "## Free tools", ""] + [f"- [{t['heading']}]({SITE}/tools/{t['slug']}/): {t['description']}" for t in tools] + ["",
        "## Blog", ""]
llms += [f"- [{p['title']}]({SITE}/blog/{p['slug']}/): {p['description']}" for p in posts]
llms += ["", "## Community", "",
         "- [Discord](https://discord.gg/mcuSeWYzmT)", "- [Reddit r/BooksvilleApp](https://www.reddit.com/r/BooksvilleApp/)", "",
         "## Optional", "", f"- [Privacy policy]({SITE}/privacy.html)", f"- [Terms of use]({SITE}/terms.html)", ""]
write("llms.txt", "\n".join(llms))
print(f"built about, blog ({len(posts)} posts), tools ({len(tools)}), privacy, terms, sitemap ({len(pages)} urls), feed, llms.txt")
