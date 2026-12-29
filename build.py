"""Build the static site into ``public/``.

    python build.py            # write the pages
    python build.py --check    # fail if the committed pages are stale

No dependencies. Cloudflare Pages serves ``public/`` as it is, with no build step.
"""
from __future__ import annotations

import hashlib
import html
import sys
from pathlib import Path

import content as c

OUT = Path(__file__).resolve().parent / "public"


def e(text: str) -> str:
    return html.escape(text, quote=True)


def ext(url: str, label: str, cls: str = "") -> str:
    """A link that leaves this page: opens in a new tab so the lab site stays open."""
    c_ = f' class="{cls}"' if cls else ""
    return f'<a{c_} href="{e(url)}" target="_blank" rel="noopener">{label}</a>'


def go(url: str, label: str) -> str:
    return f'<a class="more" href="{e(url)}">{e(label)} ↓</a>' if url.startswith("#") else ext(url, e(label) + " ↗", "more")


def dom(p: dict) -> str:
    return f'{e(p["name"])}<b>.ai</b>'


def asset(name: str, up: str) -> str:
    """Address of an asset with a short content hash, so a browser never pairs a new page with an old file."""
    return f"{up}assets/{name}?v={hashlib.sha256((OUT / 'assets' / name).read_bytes()).hexdigest()[:10]}"


HOME = [("latest", "Latest result"), ("record", "Track record"), ("reviewers", "For reviewers"),
        ("principles", "How we work"), ("open-source", "Open source"), ("contact", "Contact")]
SECTIONS = [("question", "Research question"), ("approach", "Scientific approach"), ("offers", "What it offers"),
            ("check", "Check it yourself")]
SEE = [("/demo.html", "Live demo"), ("/results.html", "Results"), ("/progress.html", "Progress")]


def sidebar(here: str, up: str) -> str:
    def now(target: str) -> str:
        return ' aria-current="page"' if target == here else ""
    out = f'<h2>The lab</h2><a href="{up}index.html"{now("index.html")}><span>Home</span></a><div class="side-sub">'
    out += "".join(f'<a href="{"" if here == "index.html" else up + "index.html"}#{i}">{e(t)}</a>' for i, t in HOME) + "</div>"
    out += "<h2>Platforms</h2>"
    for p in c.PLATFORMS:
        target = f'platforms/{p["slug"]}.html'
        out += f'<a href="{up}{target}"{now(target)}><span>{e(p["name"])}.ai</span><small>{e(p["field"])}</small></a>'
        if target == here:
            out += '<div class="side-sub">' + "".join(f'<a href="#{i}">{e(t)}</a>' for i, t in SECTIONS) + "</div>"
    out += "<h2>See it working</h2>" + "".join(ext(c.AGENTS + u, f"<span>{e(t)}</span><small>↗</small>") for u, t in SEE)
    return out


def tabs(here: str, up: str) -> str:
    items = [("index.html", "Home")] + [(f'platforms/{p["slug"]}.html', p["name"] + ".ai") for p in c.PLATFORMS]
    items += [("index.html#record", "Track record"), ("index.html#contact", "Contact")]
    return "".join(f'<a href="{up}{t}"{" class=on" if t == here else ""}>{e(label)}</a>' for t, label in items)


def page(title: str, description: str, body: str, here: str = "", up: str | None = None) -> str:
    up = "../" * here.count("/") if up is None else up
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<meta name="theme-color" content="#12284c">
<link rel="icon" type="image/png" href="{asset("favicon.png", up)}">
<link rel="apple-touch-icon" href="{asset("apple-touch-icon.png", up)}">
<link rel="stylesheet" href="{asset("site.css", up)}">
</head>
<body>
<a class="skip" href="#top">Skip to the content</a>
<input type="checkbox" id="menu" class="menu-toggle" aria-label="Open the menu">
<label for="menu" class="shade" aria-hidden="true"></label>
<aside class="side">
  <a class="brand" href="{up}index.html" aria-label="Robustemix Lab home"><img src="{asset("emblem.png", up)}" alt="">
    <span class="brand-text"><span class="brand-name">Robustemix <b>Lab</b></span>
    <span class="brand-tag">Build · Secure · Innovate</span></span></a>
  <nav aria-label="All pages">{sidebar(here, up)}</nav>
  <div class="side-foot">{ext(c.GITHUB, "GitHub ↗")}</div>
</aside>
<div class="page">
<header>
  <div class="bar">
    <a class="brand" href="{up}index.html" aria-label="Robustemix Lab home"><img class="lab" src="{asset("logo.png", up)}" alt="Robustemix Lab"></a>
    <nav class="tabs" aria-label="Main">{tabs(here, up)}</nav>
    <span class="menu-btn" aria-hidden="true"><span></span><span></span><span></span></span>
  </div>
</header>
<main id="top" tabindex="-1">
{body}
</main>
<footer>
  <div class="wrap row">
    <div>Robustemix Lab · Build · Secure · Innovate</div>
    <div><a href="mailto:{e(c.CONTACT)}">{e(c.CONTACT)}</a> · {ext(c.GITHUB, "GitHub ↗")}</div>
  </div>
</footer>
</div>
<script>(function(){{var m=document.getElementById("menu");document.querySelectorAll(".side a").forEach(function(a){{a.addEventListener("click",function(){{m.checked=false}})}});document.addEventListener("keydown",function(e){{if(e.key==="Escape")m.checked=false}})}})()</script>
</body>
</html>
"""


def home() -> str:
    cards = "".join(
        f'<div class="plat">{ext("platforms/" + p["slug"] + ".html", dom(p), "dom")}'
        f'<span class="field">{e(p["field"])}</span><p>{e(p["summary"])}</p>'
        f'<span class="go">{ext("platforms/" + p["slug"] + ".html", "Scientific overview →", "more")}'
        f'{ext(p["url"], "Open the platform ↗", "more")}</span></div>' for p in c.PLATFORMS)
    guide = "".join(
        f'<tr><td>{ext("platforms/" + p["slug"] + ".html", e(p["name"]) + ".ai")}</td><td>{e(p["question"])}</td>'
        f'<td>{e(p["check"][0])}</td><td>{ext(p["url"], "Platform ↗")}<br>'
        f'{ext(c.GITHUB + "/" + p["repo"], "Code ↗")}</td></tr>' for p in c.PLATFORMS)
    principles = "".join(f'<div class="card"><h3><span class="dot"></span>{e(t)}</h3><p>{e(d)}</p></div>'
                         for t, d in c.PRINCIPLES)
    rows = "".join(
        f'<tr><td>{ext(p["url"], e(p["name"]) + ".ai")}</td><td data-label="Field">{e(p["field"])}</td>'
        f'<td data-label="Repository">{ext(c.GITHUB + "/" + p["repo"], e(p["repo"]))}</td>'
        f'<td data-label="Licence">{e(p["licence"])}</td></tr>'
        for p in c.PLATFORMS)
    readers = "".join(f'<div class="plat"><h3>{e(t)}</h3><p>{e(d)}</p>{go(u, l)}</div>' for t, d, l, u in c.READERS)
    record = "".join(f'<li><span class="when">{e(w)}</span><div><h3>{e(t)}</h3><p>{e(d)}</p>{go(u, l)}</div></li>'
                     for w, t, d, l, u in c.RECORD)
    body = f"""  <div class="hero hero-home">
    <div class="wrap">
      <div class="motto">Build · Secure · Innovate</div>
      <h1>AI systems that stay safe under attack.</h1>
      <p class="lead">Robustemix Lab is a research lab for the security and safety of intelligent systems.
        We build open platforms for networks, uncrewed aircraft and AI agents, and we publish the code
        behind every result.</p>
      <div class="cta">
        {ext(c.AGENTS + "/demo.html", "Attack our defence ↗", "btn btn-primary")}
        <a class="btn btn-ghost" href="#platforms">Our platforms</a>
      </div>
    </div>
  </div>

  <section id="readers"><div class="wrap"><h2>Start where it matters to you</h2>
    <div class="grid cols-4">{readers}</div></div></section>

  <section id="platforms" class="alt">
    <div class="wrap">
      <h2>Three platforms, one question</h2>
      <p class="sub">What can still be guaranteed when someone is actively trying to make the system fail?
        Each platform answers it in a different setting.</p>
      <div class="grid cols-3">{cards}</div>
    </div>
  </section>

  <section id="latest"><div class="wrap">
    <h2>Latest: an AI agent is fooled, and the company keeps running</h2>
    <div class="split"><div>
      <p>An agent that answers security alerts can cut machines off the network. Attackers write some of what it
        reads. Here planted records persuaded it to shut down the company’s own core systems.</p>
      <p>The same calls went to two copies of a simulated company. The filter judges where each call leads, so
        fooling the agent was not enough.</p>
      <p>It does not fix the agent’s judgement: one persuaded to ignore a real attack still ignores it. The results
        page shows that too.</p>
      <div class="links">{ext(c.AGENTS + "/demo.html", "Try it yourself ↗", "btn btn-primary")}
        {ext(c.AGENTS + "/results.html", "All results ↗", "btn btn-ghost")}</div>
    </div>
    <img class="shot" src="{asset("agents-replay.png", "")}" width="964" height="1264" loading="lazy"
      alt="Replay of one recorded attack. Without the filter, nine healthy core systems are cut off. With it, none are.">
  </div></div></section>

  <section id="record" class="alt"><div class="wrap narrow"><h2>Track record</h2>
    <ul class="record">{record}</ul></div></section>

  <section id="reviewers" class="center">
    <div class="wrap">
      <h2>For reviewers and funders</h2>
      <p class="sub">Each platform is built to be checked. The table gives the research question, the quickest
        thing to verify yourself, and where to go. Every link opens in a new tab.</p>
      <table class="repos guide"><thead><tr><th>Platform</th><th>Research question</th><th>Quickest check</th>
        <th>Go to</th></tr></thead><tbody>{guide}</tbody></table>
    </div>
  </section>

  <section id="principles" class="center alt">
    <div class="wrap">
      <h2>How we work</h2>
      <p class="sub">Security research is only as useful as it is checkable. These rules hold across all three
        platforms.</p>
      <div class="grid cols-2">{principles}</div>
    </div>
  </section>

  <section id="open-source">
    <div class="wrap narrow">
      <h2>Open source</h2>
      <p class="sub">Each platform has a public repository under a permissive licence.</p>
      <table class="repos"><thead><tr><th>Platform</th><th>Field</th><th>Repository</th><th>Licence</th></tr></thead>
        <tbody>{rows}</tbody></table>
    </div>
  </section>

  <section id="contact" class="center">
    <div class="wrap narrow">
      <h2>Contact</h2>
      <p class="sub">For research collaboration, pilots, or questions about any of the platforms.</p>
      <p style="text-align:center"><a class="btn btn-primary" href="mailto:{e(c.CONTACT)}">{e(c.CONTACT)}</a></p>
    </div>
  </section>"""
    return page("Robustemix Lab: AI systems that stay safe under attack",
                "Robustemix Lab builds open research platforms for the security and safety of intelligent systems: "
                "RobustIDPS.ai, RobustUAVs.ai and RobustAgents.ai.", body, "index.html")


def platform(p: dict) -> str:
    i = c.PLATFORMS.index(p)
    nxt = c.PLATFORMS[(i + 1) % len(c.PLATFORMS)]
    feats = "".join(f"<li>{e(x)}</li>" for x in p["features"])
    approach = "".join(f'<div class="card"><h3><span class="dot"></span>{e(t)}</h3><p>{e(d)}</p></div>'
                       for t, d in p["approach"])
    check = "".join(f"<li>{e(x)}</li>" for x in p["check"])
    body = f"""  <div class="hero hero-mod">
    <div class="wrap">
      <div class="eyebrow">{e(p["field"])}</div>
      <h1>{dom(p)}</h1>
      <p class="lead">{e(p["headline"])}</p>
      <div class="links">
        {ext(p["url"], "Open " + e(p["name"]) + ".ai ↗", "btn btn-primary")}
        {ext(c.GITHUB + "/" + p["repo"], "Source on GitHub ↗", "btn btn-ghost")}
      </div>
    </div>
  </div>
  <section><div class="wrap narrow">
    <h2 id="question">The research question</h2><p class="question">{e(p["question"])}</p>
    <h2>What it is</h2><p>{e(p["what"])}</p>
    <h2 id="approach">Scientific approach</h2><div class="grid cols-2">{approach}</div>
    <h2 id="offers">What the platform offers</h2><ul class="feat">{feats}</ul>
    <h2 id="check">How to check it yourself</h2><ol class="feat">{check}</ol>
    <p>Exact commands are in the {ext(c.GITHUB + "/" + p["repo"] + "#readme", "repository README ↗")}.</p>
    <h2>Who it is for</h2><p>{e(p["audience"])}</p>
    <h2>Built with</h2><p>{e(p["stack"])} Licence: {e(p["licence"])}.</p>
    <div class="note">This page describes what the public repository contains. Results are reported in the
      repository and in published papers, with the code that produces them.</div>
    <p class="pager"><a href="../index.html#platforms">← All platforms</a>
      <a href="{nxt["slug"]}.html">{e(nxt["name"])}.ai →</a></p>
  </div></section>"""
    return page(f'{p["name"]}.ai · Robustemix Lab', p["summary"], body, f'platforms/{p["slug"]}.html')


def not_found() -> str:
    body = """  <div class="hero hero-home"><div class="wrap"><h1>Page not found.</h1>
    <p class="lead">That address does not exist on this site.</p>
    <div class="cta"><a class="btn btn-primary" href="/">Go to the home page</a></div></div></div>"""
    return page("Page not found · Robustemix Lab", "Page not found.", body, up="/")


def build() -> dict[str, str]:
    out = {"index.html": home(), "404.html": not_found()}
    for p in c.PLATFORMS:
        out[f'platforms/{p["slug"]}.html'] = platform(p)
    return out


if __name__ == "__main__":
    stale = []
    for name, text in build().items():
        target = OUT / name
        if "--check" in sys.argv:
            if not target.exists() or target.read_text(encoding="utf-8") != text:
                stale.append(name)
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        print("wrote", target.relative_to(OUT.parent))
    if stale:
        sys.exit(f"stale pages, run python build.py: {', '.join(stale)}")
