#!/usr/bin/env python3
"""Static multi-page generator for tamu.games (Texas A&M Game Lab).
Generates clean, centered, low-text pages with interactive 4-Town RPG overworld,
JSON-LD structured data, sitemap.xml, robots.txt, and llms.txt.
"""
import html, json, os, datetime

ROOT = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(ROOT, "site-data.json"), "r", encoding="utf-8") as f:
    D = json.load(f)

SITE = D["site"]
DIRECTOR = D["director"]
PROJECTS = D["projects"]
PROJ_MAP = {p["id"]: p for p in PROJECTS}
TODAY = datetime.date.today().isoformat()

PLAY_SVG = '<svg viewBox="0 0 9 10" aria-hidden="true"><path d="M0 0l9 5-9 5z" fill="currentColor"/></svg>'

def esc(s):
    return html.escape(str(s or ""), quote=True)

def write_file(rel_path, content):
    full = os.path.join(ROOT, rel_path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(content)

def org_jsonld():
    return {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": ["ResearchOrganization", "EducationalOrganization"],
                "@id": f"{SITE['url']}/#organization",
                "name": SITE["name"],
                "alternateName": ["TAMU Game Lab", "Texas A&M University Game Lab", "TAMU Game Design Lab"],
                "url": f"{SITE['url']}/",
                "logo": f"{SITE['url']}/assets/logo.png",
                "image": SITE["ogImage"],
                "email": f"mailto:{SITE['email']}",
                "description": SITE["tagline"],
                "parentOrganization": {
                    "@type": "CollegeOrUniversity",
                    "name": f"{SITE['university']} — {SITE['college']}",
                    "url": SITE["collegeUrl"]
                },
                "address": {
                    "@type": "PostalAddress",
                    "addressLocality": "College Station",
                    "addressRegion": "TX",
                    "addressCountry": "US"
                },
                "director": {"@id": "https://bryankim.org/#person"},
                "knowsAbout": [
                    "Game Design",
                    "Game Design and Development",
                    "Serious Games",
                    "Therapeutic Games",
                    "Digital Therapeutics",
                    "Educational Games",
                    "XR Game Research",
                    "Extended Reality",
                    "Accessible Gaming",
                    "Brain-Computer Interface Games",
                    "Alzheimer's Cognitive Training Games",
                    "AI in Gaming",
                    "Social AI in Games",
                    "Embodied Interaction"
                ]
            },
            {
                "@type": "Person",
                "@id": "https://bryankim.org/#person",
                "name": "Bryan Kim",
                "honorificPrefix": "Dr.",
                "jobTitle": "Assistant Professor of Game Design",
                "description": "Tenure-track Assistant Professor of Game Design at Texas A&M University (PVFA), Director of the Texas A&M Game Lab, Faculty Fellow at the Institute for Applied Creativity, and Core Faculty in the VCIM Ph.D. program. Ph.D. in Critical Game Design from Rensselaer Polytechnic Institute (first Ph.D.-granting program in Critical Game Design in the United States).",
                "url": DIRECTOR["url"],
                "email": f"mailto:{SITE['email']}",
                "image": "https://bryankim.org/bryankim.png",
                "worksFor": {
                    "@type": "CollegeOrUniversity",
                    "name": "Texas A&M University",
                    "url": SITE["universityUrl"]
                },
                "alumniOf": [
                    {"@type": "CollegeOrUniversity", "name": "Rensselaer Polytechnic Institute"},
                    {"@type": "CollegeOrUniversity", "name": "Carnegie Mellon University"},
                    {"@type": "CollegeOrUniversity", "name": "Purdue University"}
                ],
                "sameAs": [
                    DIRECTOR["url"],
                    DIRECTOR["pvfaUrl"],
                    DIRECTOR["scholarUrl"],
                    DIRECTOR["linkedinUrl"],
                    "https://github.com/tamu-game-lab"
                ]
            },
            {
                "@type": "WebSite",
                "@id": f"{SITE['url']}/#website",
                "url": f"{SITE['url']}/",
                "name": SITE["name"],
                "publisher": {"@id": f"{SITE['url']}/#organization"}
            }
        ]
    }

def courses_jsonld():
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "Texas A&M University Game Design & Visualization Courses taught by Dr. Bryan Kim",
        "itemListElement": [
            {
                "@type": "Course",
                "position": i + 1,
                "courseCode": c["code"],
                "name": c["title"],
                "provider": {"@type": "CollegeOrUniversity", "name": "Texas A&M University", "sameAs": "https://www.tamu.edu/"}
            }
            for i, c in enumerate(D["courses"])
        ]
    }

def faq_jsonld():
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": item["q"],
                "acceptedAnswer": {"@type": "Answer", "text": item["a"]}
            }
            for item in D["faqSchemaOnly"]
        ]
    }

def render_cabinet_dialog():
    return """<dialog class="cab" id="cab" aria-labelledby="cab-title">
  <div class="cab-scroll">
    <div class="screen-shell">
      <div class="cab-top-btns">
        <button class="cab-icon-btn" id="cab-fs" type="button" aria-label="Fullscreen demo" title="Fullscreen">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true"><path d="M2 6V2h4M10 2h4v4M14 10v4h-4M6 14H2v-4"/></svg>
        </button>
        <button class="cab-icon-btn" id="cab-close" type="button" aria-label="Close project" title="Close">
          <svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M3 3l10 10M13 3L3 13"/></svg>
        </button>
      </div>
      <div class="screen" id="cab-screen"><div class="slides" id="cab-slides"></div></div>
    </div>
    <div class="cab-line" id="cab-line" hidden>
      <button class="step" id="cab-prev" type="button" aria-label="Previous slide"><svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 2L4 7l5 5"/></svg></button>
      <div class="line" id="cab-stops" role="tablist" aria-label="Demo and footage"></div>
      <button class="step" id="cab-next" type="button" aria-label="Next slide"><svg viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 2l5 5-5 5"/></svg></button>
      <span class="slide-label" id="cab-label" aria-live="polite"></span>
    </div>
    <div class="cab-body">
      <div class="cab-head-row">
        <h2 id="cab-title"></h2>
        <a class="link-quiet" id="cab-page-link" href="#">Full project page &#8599;</a>
      </div>
      <p class="cab-hook" id="cab-hook"></p>
      <p class="blurb" id="cab-blurb"></p>
      <p class="howto" id="cab-howto" hidden></p>
      <div class="cab-foot">
        <div class="chips" id="cab-chips"></div>
      </div>
    </div>
  </div>
</dialog>"""

def render_rpg_section(heading="Choose Your Path", kicker="Choose Your Interaction Mode", heading_tag="h2"):
    focuses = ["Game Design & Dev", "Social AI in Games", "Serious & Therapeutic Games", "XR & Embodied Interaction", "Think It Rover / BCI"]
    f_html = "".join(
        f'<button type="button" class="rpg-chip" data-rfocus="{esc(f)}" aria-pressed="{"true" if i==0 else "false"}">{esc(f)}</button>'
        for i, f in enumerate(focuses)
    )
    title_cls = "page-title" if heading_tag == "h1" else "section-h"
    return f"""<section class="rpg-section" id="connect-map" aria-labelledby="rpg-title">
  <div class="wrap">
    <div class="rpg-shell">
      <span class="kicker">{esc(kicker)}</span>
      <{heading_tag} class="{title_cls}" id="rpg-title">{esc(heading)}</{heading_tag}>
      <p class="section-sub">Explore via the <strong>RPG</strong> (WASD / tap) or switch to <strong>Spatial AR (Webcam)</strong> to dial your Sector &amp; Interest with both hands.</p>
      <div class="rpg-frame" data-rpg data-rpg-prefix="TAMU Game Lab" data-scene="overworld" data-mode="rpg">
        <div class="rpg-hud">
          <div class="rpg-hud-left">
            <div class="rpg-mode-sw" role="group" aria-label="Interaction mode">
              <button type="button" class="rpg-mode-btn" data-imode="rpg" aria-pressed="true">RPG</button>
              <button type="button" class="rpg-mode-btn" data-imode="ar" aria-pressed="false">Spatial AR (Webcam)</button>
            </div>
            <button type="button" class="rpg-char-btn" title="Switch RPG character">Avatar: Explorer</button>
            <button type="button" class="rpg-exit" hidden>&#8592; Map</button>
            <span class="rpg-loc">OVERWORLD · GAME LAB HUB</span>
          </div>
          <div class="rpg-hud-right">
            <div class="rpg-warps" role="group" aria-label="Enter a town">
              <button type="button" class="rpg-warp" data-warp="highschool" style="--tc:#c94a38"><i></i>High School</button>
              <button type="button" class="rpg-warp" data-warp="tamu" style="--tc:#c43c3c"><i></i>Texas A&amp;M</button>
              <button type="button" class="rpg-warp" data-warp="phd" style="--tc:#38bdf8"><i></i>Ph.D. City</button>
              <button type="button" class="rpg-warp" data-warp="collab" style="--tc:#f59e0b"><i></i>Foundry</button>
            </div>
            <button type="button" class="rpg-cam-stop" hidden>Stop Camera</button>
            <span class="rpg-count" aria-live="polite">0/4</span>
          </div>
        </div>
        <div class="rpg-viewport">
          <canvas class="rpg-canvas" tabindex="0" role="application" aria-label="Interactive Choose Your Path world supporting RPG exploration and Two-Hand Spatial AR webcam tracking"></canvas>
          <div class="rpg-ar-gate" hidden>
            <div class="rpg-ar-card">
              <span class="rpg-ar-kicker">Embodied Interaction · Two-Hand Rhythm Wheel</span>
              <h3>Spatial Hand AR Interface</h3>
              <p>See yourself live in the center. Raise <strong>both hands</strong> (thumb, index &amp; middle) to unlock the rotating <strong>Left Sector</strong> and <strong>Right Interest</strong> wheels. Rotate each hand to choose, then bring both hands together for <strong>3 · 2 · 1</strong> to launch your links. Runs 100% locally in your browser.</p>
              <div class="rpg-ar-btns">
                <button type="button" class="rpg-act-pri rpg-ar-start">Enable Webcam (2-Hand Tracking)</button>
                <button type="button" class="rpg-act-sec rpg-ar-sim">Try Interactive Sim (No Camera)</button>
              </div>
              <p class="rpg-ar-err" hidden></p>
            </div>
          </div>
          <div class="rpg-sim-bar" hidden>
            <div class="rpg-sim-grp">
              <span class="rpg-sim-lbl">Left · Sector</span>
              <button type="button" class="rpg-sim-btn" data-sim-l="-1" aria-label="Previous sector">&#9650;</button>
              <button type="button" class="rpg-sim-btn" data-sim-l="1" aria-label="Next sector">&#9660;</button>
            </div>
            <button type="button" class="rpg-sim-clap">Hold: Close Hands Together (3·2·1)</button>
            <div class="rpg-sim-grp">
              <span class="rpg-sim-lbl">Right · Interest</span>
              <button type="button" class="rpg-sim-btn" data-sim-r="-1" aria-label="Previous interest">&#9650;</button>
              <button type="button" class="rpg-sim-btn" data-sim-r="1" aria-label="Next interest">&#9660;</button>
            </div>
          </div>
          <div class="rpg-ar-launch" hidden>
            <div class="rpg-ar-launch-top">
              <div>
                <span class="rpg-ar-launch-kicker">Locked Combo · Ready to Launch</span>
                <strong class="rpg-ar-launch-title"></strong>
              </div>
              <button type="button" class="rpg-ar-launch-reset">&#8634; Dial Another</button>
            </div>
            <p class="rpg-ar-launch-line"></p>
            <div class="rpg-ar-launch-links"></div>
            <div class="rpg-ar-launch-foot">
              <span class="rpg-ar-launch-subj"></span>
              <div class="rpg-actions">
                <a class="rpg-act-pri rpg-ar-launch-mail" href="mailto:bryankim@tamu.edu">Open Email Draft</a>
                <button type="button" class="rpg-act-sec rpg-ar-launch-copy">Copy Template</button>
              </div>
            </div>
          </div>
          <div class="rpg-dlg" hidden>
            <div class="rpg-dlg-top">
              <div class="rpg-dlg-title">
                <span class="rpg-dlg-kicker"></span>
                <strong class="rpg-dlg-name"></strong>
              </div>
              <div class="rpg-dlg-tabs" role="tablist" aria-label="Town stations">
                <button type="button" class="rpg-tab" data-st="info" aria-selected="true">Guide</button>
                <button type="button" class="rpg-tab" data-st="focus" aria-selected="false">Focus</button>
                <button type="button" class="rpg-tab" data-st="mail" aria-selected="false">Email</button>
              </div>
            </div>
            <div class="rpg-dlg-body">
              <div class="rpg-pane" data-pane="info">
                <p class="rpg-c-line"></p>
                <div class="rpg-c-links"></div>
              </div>
              <div class="rpg-pane" data-pane="focus" hidden>
                <div class="rpg-focus" role="group" aria-label="Select focus area">{f_html}</div>
              </div>
              <div class="rpg-pane" data-pane="mail" hidden>
                <div class="rpg-mail-row">
                  <span class="rpg-c-subj"></span>
                  <div class="rpg-actions">
                    <a class="rpg-act-pri rpg-c-mail" href="mailto:bryankim@tamu.edu">Open Email Draft</a>
                    <button type="button" class="rpg-act-sec rpg-c-copy">Copy Template</button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
      <div class="rpg-direct">
        <span><a href="mailto:bryankim@tamu.edu" style="font-weight:700">bryankim@tamu.edu</a></span>
        <button class="copy-btn" type="button" data-copy-email="bryankim@tamu.edu" style="min-height:32px;padding:3px 11px;font-size:.78rem"><span>Copy Email</span></button>
      </div>
    </div>
  </div>
</section>"""

def render_shell(title, description, canonical_path, active_nav, body_html, base="", extra_jsonld=None, include_projects_js=True, include_rpg_js=False, is_home=False, og_image=None):
    canonical_url = f"{SITE['url']}{canonical_path}"
    og_img = og_image or SITE["ogImage"]
    scripts_ld = [org_jsonld()]
    if extra_jsonld:
        scripts_ld.extend(extra_jsonld if isinstance(extra_jsonld, list) else [extra_jsonld])
    ld_html = "\n".join(
        f'<script type="application/ld+json">{json.dumps(obj, ensure_ascii=False)}</script>'
        for obj in scripts_ld
    )
    def nav_attr(key):
        return ' aria-current="page"' if active_nav == key else ""

    proj_script = ""
    if include_projects_js:
        proj_script = f"<script>window.__TAMU_BASE__={json.dumps(base)};window.__TAMU_HOME__={'true' if is_home else 'false'};window.__TAMU_PROJECTS__={json.dumps(PROJ_MAP, ensure_ascii=False)};</script>\n"
    rpg_script = f'<script src="{base}assets/rpg.js" defer></script>\n' if include_rpg_js else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="keywords" content="TAMU game design, Texas A&amp;M game design, Texas A&amp;M Game Lab, Bryan Kim Texas A&amp;M, serious games, therapeutic games, digital therapeutics, educational games, game design and development, XR game research, accessibility gaming, AI in gaming, Think It Rover, PVFA Visualization">
<link rel="canonical" href="{esc(canonical_url)}">
<meta name="theme-color" content="#500000">
<meta property="og:site_name" content="Texas A&amp;M Game Lab">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{esc(canonical_url)}">
<meta property="og:image" content="{esc(og_img)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(description)}">
<meta name="twitter:image" content="{esc(og_img)}">
<link rel="icon" type="image/png" href="{base}assets/logo.png">
<link rel="preload" href="{base}assets/fonts/oswald.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{base}assets/fonts/open-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{base}assets/site.css">
{ld_html}
</head>
<body>
<a class="skip" href="#main">Skip to content</a>

<header class="masthead">
  <div class="wrap mast-inner">
    <a class="lockup" href="{base or './'}" aria-label="Texas A&amp;M Game Lab home">
      <img src="{base}assets/logo.png" alt="Texas A&amp;M Game Lab logo" width="34" height="34">
      <span class="lockup-title">Texas A&amp;M Game Lab</span>
    </a>
    <nav class="nav" aria-label="Primary">
      <a href="{base or './'}"{nav_attr('home')}>Home</a>
      <a href="{base}projects/"{nav_attr('projects')}>Projects</a>
      <a href="{base}about/"{nav_attr('about')}>About</a>
      <a class="nav-cta" href="{base}connect/"{nav_attr('connect')}>Connect</a>
    </nav>
  </div>
</header>

<main id="main">
{body_html}
</main>

<footer class="site-footer">
  <div class="wrap">
    <nav class="foot-links" aria-label="Footer">
      <a href="{base or './'}">Home</a>
      <a href="{base}projects/">Projects</a>
      <a href="{base}projects/think-it-rover/">Think It Rover</a>
      <a href="{base}about/">About &amp; Courses</a>
      <a href="{base}connect/">Connect</a>
      <a href="https://bryankim.org/">Dr. Bryan Kim</a>
    </nav>
    <p class="foot-unit"><a href="{SITE['collegeUrl']}">College of Performance, Visualization &amp; Fine Arts</a><span class="dot" aria-hidden="true">·</span><a href="{SITE['universityUrl']}">Texas A&amp;M University</a></p>
    <p class="legal">
      <span>&#169; 2026 Texas A&amp;M Game Lab · Directed by Dr. Bryan Kim</span>
      <a href="https://www.tamu.edu/statements/index.html">Site Policies</a>
      <a href="https://itaccessibility.tamu.edu/">Accessibility</a>
      <a href="{base}llms.txt">AI Index</a>
    </p>
  </div>
</footer>

{render_cabinet_dialog() if include_projects_js else ''}
{proj_script}{rpg_script}<script src="{base}assets/site.js" defer></script>
</body>
</html>
"""

def render_project_card(p, base=""):
    cats = ",".join(p.get("categories", []))
    clip_tag = f'<video data-src="{base}{p["clip"]}" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>' if p.get("clip") else ""
    badge = f'<span class="reel-badge" style="--c:{p["color"]}">{esc(p["badge"])}</span>' if p.get("badge") else ""
    chips_html = "".join(f'<a class="chip" href="{esc(c["url"])}">With {esc(c["name"])}</a>' for c in p.get("collabs", [])[:1])
    if not chips_html and p.get("tags"):
        chips_html = f'<span class="chip">{esc(p["tags"][0])}</span>'
    return f"""<li class="cabinet" data-cats="{esc(cats)}" style="--c:{p['color']}">
  <div class="thumb">{badge}<img src="{base}{p['image']}" alt="{esc(p['alt'])}" width="1280" height="720" loading="lazy">{clip_tag}</div>
  <div class="meta">
    <h2 class="card-title"><button class="open" type="button" data-open="{esc(p['id'])}" aria-haspopup="dialog">{esc(p['title'])}</button></h2>
    <p>{esc(p['hook'])}</p>
    <div class="card-foot">
      <div class="chips">{chips_html}</div>
      <div class="card-actions">
        <span class="cue">Play Demo</span>
        <a class="page-link" href="{base}projects/{esc(p['id'])}/">Details &#8594;</a>
      </div>
    </div>
  </div>
</li>"""

# ==================== 1. HOME PAGE ====================
def build_home():
    slides_html = []
    stops_html = []
    for i, p in enumerate(PROJECTS):
        clip_tag = f'<video data-src="{p["clip"]}" muted loop playsinline preload="none" aria-hidden="true" tabindex="-1"></video>' if p.get("clip") else ""
        badge_txt = "Unreal Engine · Playable Demo" if p["id"] == "think-it-rover" else ("Playable Demo + Footage" if p.get("media") else "Playable Microgame")
        slides_html.append(f"""<li class="reel-slide" data-id="{esc(p['id'])}" style="--c:{p['color']}" role="group" aria-roledescription="slide" aria-label="{i+1} of {len(PROJECTS)}">
  <button class="reel-open" type="button" data-open="{esc(p['id'])}" aria-haspopup="dialog">
    <span class="thumb">
      <span class="reel-badge">{esc(badge_txt)}</span>
      <img src="{p['image']}" alt="{esc(p['alt'])}" width="1280" height="720" {'fetchpriority="high"' if i==0 else 'loading="lazy"'}>{clip_tag}
    </span>
    <span class="reel-cap">
      <span class="reel-title">{esc(p['title'])}</span>
      <span class="reel-hook">{esc(p['hook'])}</span>
      <span class="reel-cue">{PLAY_SVG}Play Demo</span>
    </span>
  </button>
</li>""")
        stops_html.append(f'<li><button class="stop" type="button" data-go="{i}" style="--c:{p["color"]}"><span class="dot" aria-hidden="true"></span><span class="stop-name">{esc(p["title"])}</span></button></li>')

    pillars_html = "".join(f"""<a class="pillar" href="projects/?track={esc(pl['filter'])}" style="--c:{pl['color']}">
  <span class="pillar-num" aria-hidden="true">0{idx + 1}</span>
  <h3>{esc(pl['title'])}</h3>
  <p>{esc(pl['summary'])}</p>
  <span class="pillar-foot">Explore &#8594;</span>
</a>""" for idx, pl in enumerate(D["pillars"]))

    body = f"""<section class="hero-editorial" aria-labelledby="home-title">
  <div class="wrap hero">
    <h1 id="home-title" class="page-title">Game Design, Serious Games, XR &amp; AI</h1>
    <p class="tag">{esc(SITE['heroLead'])}</p>
  </div>
</section>

<section class="stage cinema-stage" id="hero-stage" style="--active-c:{PROJECTS[0]['color']}" aria-label="Featured Game Lab showcase">
  <div class="reel" id="reel" role="region" aria-roledescription="carousel" aria-label="Featured Texas A&amp;M Game Lab projects">
    <div class="reel-wrap">
      <button class="reel-arrow reel-prev" id="reel-prev" type="button" aria-label="Previous project"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 3L5 8l5 5"/></svg></button>
      <ul class="reel-track" id="reel-track">{''.join(slides_html)}</ul>
      <button class="reel-arrow reel-next" id="reel-next" type="button" aria-label="Next project"><svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3l5 5-5 5"/></svg></button>
    </div>
    <div class="wrap">
      <div class="line-row">
        <ol class="line" id="reel-line" style="--n:{len(PROJECTS)}" aria-label="Choose a project">{''.join(stops_html)}</ol>
        <button class="reel-toggle" id="reel-toggle" type="button" aria-pressed="false" aria-label="Pause the reel">
          <svg class="i-pause" viewBox="0 0 12 12" aria-hidden="true"><path d="M2 1h3v10H2zM7 1h3v10H7z" fill="currentColor"/></svg>
          <svg class="i-play" viewBox="0 0 12 12" aria-hidden="true"><path d="M2.5 1l8.5 5-8.5 5z" fill="currentColor"/></svg>
        </button>
      </div>
      <div class="cta-row cinema-ctas">
        <a class="btn btn-light" href="projects/">Explore All {len(PROJECTS)} Projects</a>
        <a class="btn btn-cinema-ghost" href="about/">Courses &amp; Lab</a>
        <a class="link-cinema" href="#connect-map">Walk the Map &#8595;</a>
      </div>
    </div>
  </div>
</section>

<section class="section-pad" aria-labelledby="pillars-title">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">Research Focus</span>
      <h2 class="section-h" id="pillars-title">Mechanics Match Purpose</h2>
    </div>
    <div class="pillars">{pillars_html}</div>
  </div>
</section>

{render_rpg_section("Choose Your Path", "Interactive 2.5D Hub · Walk to Any District")}
"""
    write_file("index.html", render_shell(
        title="Texas A&M Game Lab — TAMU Game Design, Serious Games & XR Research",
        description="Texas A&M Game Lab (tamu.games), directed by tenure-track Game Design professor Dr. Bryan Kim at PVFA. Playable prototypes & research in serious games, digital therapeutics, educational games, XR, accessible BCI gaming (Think It Rover), and AI in games.",
        canonical_path="/",
        active_nav="home",
        body_html=body,
        base="",
        extra_jsonld=[courses_jsonld(), faq_jsonld()],
        include_projects_js=True,
        include_rpg_js=True,
        is_home=True
    ))

# ==================== 2. PROJECTS CATALOG ====================
def build_projects_index():
    cards_html = "".join(render_project_card(p, base="../") for p in PROJECTS)
    crumb_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Texas A&M Game Lab", "item": f"{SITE['url']}/"},
            {"@type": "ListItem", "position": 2, "name": "Projects", "item": f"{SITE['url']}/projects/"}
        ]
    }
    body = f"""<div class="wrap">
  <nav class="crumb" aria-label="Breadcrumb"><a href="../">Home</a><span>/</span><span>Projects</span></nav>
  <header class="page-head">
    <span class="kicker">Working Prototypes</span>
    <h1 class="page-title">Projects</h1>
    <div class="rule" aria-hidden="true"></div>
    <p class="tag">Play each microgame demo or open the full project page.</p>
  </header>

  <div class="filter-bar" role="group" aria-label="Filter projects">
    <button type="button" class="filter-btn" data-filter="all" aria-pressed="true">All ({len(PROJECTS)})</button>
    <button type="button" class="filter-btn" data-filter="health" aria-pressed="false">Health &amp; Therapy</button>
    <button type="button" class="filter-btn" data-filter="learning" aria-pressed="false">Learning</button>
    <button type="button" class="filter-btn" data-filter="xr" aria-pressed="false">XR &amp; BCI</button>
    <button type="button" class="filter-btn" data-filter="ai" aria-pressed="false">AI in Games</button>
    <button type="button" class="filter-btn" data-filter="accessibility" aria-pressed="false">Accessibility</button>
  </div>

  <ul class="grid" style="padding-bottom:68px">{cards_html}</ul>
</div>
<section class="section-pad section-alt">
  <div class="wrap" style="text-align:center">
    <span class="kicker">Next Stop</span>
    <h2 class="section-h">Interested in a Project?</h2>
    <div class="cta-row">
      <a class="btn" href="../connect/">Walk the 4-Town Map &#8594;</a>
      <a class="btn btn-ghost" href="../about/">People &amp; Courses</a>
    </div>
  </div>
</section>
"""
    write_file("projects/index.html", render_shell(
        title="Projects & Playable Demos — Texas A&M Game Lab (TAMU Game Design)",
        description="Explore 8 playable game design and XR research prototypes from the Texas A&M Game Lab: Think It Rover (Unreal Engine BCI), Creative Care, Eye Rehab, XR Piano, LOB Game, Social Media Literacy, Math Education, and DuoRehab.",
        canonical_path="/projects/",
        active_nav="projects",
        body_html=body,
        base="../",
        extra_jsonld=[crumb_ld],
        include_projects_js=True
    ))

# ==================== 3. DEDICATED PROJECT PAGES ====================
def build_project_pages():
    for idx, p in enumerate(PROJECTS):
        base = "../../"
        tabs = [f'<button type="button" class="proj-tab" role="tab" aria-selected="true" data-kind="demo" data-src="{base}{p["game"]}" data-title="{esc(p["title"])} playable demo">Playable Demo</button>']
        for m in p.get("media", []):
            if m["kind"] == "clip":
                tabs.append(f'<button type="button" class="proj-tab" role="tab" aria-selected="false" data-kind="clip" data-src="{base}{m["src"]}" data-title="{esc(m["label"])}">{esc(m["label"])}</button>')
            elif m["kind"] == "yt":
                tabs.append(f'<button type="button" class="proj-tab" role="tab" aria-selected="false" data-kind="yt" data-src="{esc(m["id"])}" data-title="{esc(m["title"])}">{esc(m["label"])}</button>')

        collabs_html = "".join(f'<a class="chip" href="{esc(c["url"])}" target="_blank" rel="noopener">With {esc(c["name"])}</a>' for c in p.get("collabs", []))
        tags_html = "".join(f'<span class="chip">{esc(t)}</span>' for t in p.get("tags", []))
        related = [PROJECTS[(idx + 1) % len(PROJECTS)], PROJECTS[(idx + 2) % len(PROJECTS)], PROJECTS[(idx + 3) % len(PROJECTS)]]
        rel_cards = "".join(render_project_card(rp, base=base) for rp in related)

        vg_ld = {
            "@context": "https://schema.org",
            "@type": ["VideoGame", "CreativeWork"],
            "name": p["title"],
            "description": p["blurb"],
            "url": f"{SITE['url']}/projects/{p['id']}/",
            "image": f"{SITE['url']}/{p['image']}",
            "genre": p.get("tags", ["Serious Game"]),
            "author": {"@id": f"{SITE['url']}/#organization"},
            "creator": {"@id": "https://bryankim.org/#person"},
            "playMode": "SinglePlayer",
            "applicationCategory": "Game"
        }
        crumb_ld = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Texas A&M Game Lab", "item": f"{SITE['url']}/"},
                {"@type": "ListItem", "position": 2, "name": "Projects", "item": f"{SITE['url']}/projects/"},
                {"@type": "ListItem", "position": 3, "name": p["title"], "item": f"{SITE['url']}/projects/{p['id']}/"}
            ]
        }

        body = f"""<article class="wrap proj-hero" style="--c:{p['color']}">
  <nav class="crumb" aria-label="Breadcrumb"><a href="{base}">Home</a><span>/</span><a href="{base}projects/">Projects</a><span>/</span><span>{esc(p['title'])}</span></nav>
  <header style="margin-top:20px">
    <span class="kicker" style="color:{p['color']}">Texas A&amp;M Game Lab</span>
    <h1 class="page-title">{esc(p['title'])}</h1>
    <p class="tag">{esc(p['hook'])}</p>
  </header>

  <div class="proj-stage">
    <div class="proj-screen" id="proj-stage-screen">
      <iframe src="{base}{p['game']}?embed" title="{esc(p['title'])} playable demo" loading="eager"></iframe>
    </div>
    <div class="proj-tabs" data-proj-tabs role="tablist" aria-label="Demo and clips">
      {''.join(tabs)}
      <button type="button" class="copy-btn" id="proj-fs" style="margin-left:auto;min-height:34px;padding:4px 12px;font-size:.8rem">Fullscreen</button>
    </div>
  </div>

  <div class="proj-copy">
    <p>{esc(p['blurb'])}</p>
    {f'<p class="proj-how"><strong>Controls:</strong> {esc(p["howto"])}</p>' if p.get("howto") else ''}
    <div class="chips center" style="margin-top:18px">{tags_html}{collabs_html}</div>
    <div class="cta-row">
      <a class="btn" href="{base}connect/">Ask About This Project</a>
      <a class="btn btn-ghost" href="{base}projects/">All {len(PROJECTS)} Projects</a>
    </div>
  </div>
</article>

<section class="section-pad section-alt" aria-labelledby="more-proj">
  <div class="wrap">
    <div class="section-head">
      <h2 class="section-h" id="more-proj">More Prototypes</h2>
    </div>
    <ul class="grid" style="grid-template-columns:repeat(3,minmax(0,1fr));max-width:1040px;margin-inline:auto">{rel_cards}</ul>
  </div>
</section>
"""
        write_file(f"projects/{p['id']}/index.html", render_shell(
            title=f"{p['title']} — {p['hook']} | Texas A&M Game Lab",
            description=f"{p['blurb']} Play the interactive demo from the Texas A&M Game Lab (tamu.games), directed by Dr. Bryan Kim.",
            canonical_path=f"/projects/{p['id']}/",
            active_nav="projects",
            body_html=body,
            base=base,
            extra_jsonld=[vg_ld, crumb_ld],
            include_projects_js=True,
            og_image=f"{SITE['url']}/{p['image']}"
        ))

# ==================== 4. ABOUT PAGE (PEOPLE, 6 COURSES, OFFICIAL LINKS, COLLABORATORS) ====================
def build_about():
    people_html = "".join(f"""<li class="person">
  <img src="../{p['photo']}" alt="{esc(p['name'])}" width="136" height="136" loading="lazy">
  <h3>{esc(p['name'])}</h3>
  <p class="role">{esc(p['role'])}</p>
  <p class="detail">{esc(p['detail'])}</p>
  <a href="{esc(p['linkUrl'])}" target="_blank" rel="noopener">{esc(p['linkText'])} &#8599;</a>
</li>""" for p in D["people"])

    courses_html = "".join(f"""<li class="course-pill">
  <b>{esc(c['code'])}</b>
  <span>{esc(c['title'])}</span>
</li>""" for c in D["courses"])

    official_html = "".join(
        f'<a class="chip" href="{esc(l["url"])}" target="_blank" rel="noopener">{esc(l["label"])} &#8599;</a>'
        for l in D["officialLinks"]
    )

    labs_html = "".join(f"""<li><a class="collab-card" href="{esc(c['url'])}" target="_blank" rel="noopener">
  <span class="collab-logo-box"><img src="../{c['logo']}" alt="{esc(c['name'])} logo" loading="lazy"></span>
  <span class="collab-info"><strong>{esc(c['name'])}</strong><span>{esc(c['org'])}</span></span>
</a></li>""" for c in D["partnerLabs"])

    fac_html = "".join(f"""<li><a class="collab-card" href="{esc(c['url'])}" target="_blank" rel="noopener">
  <img class="collab-face" src="../{c['photo']}" alt="{esc(c['name'])}" width="64" height="64" loading="lazy">
  <span class="collab-info"><strong>{esc(c['name'])}</strong><span>{esc(c['role'])}</span></span>
</a></li>""" for c in D["facultyCollaborators"])

    crumb_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Texas A&M Game Lab", "item": f"{SITE['url']}/"},
            {"@type": "ListItem", "position": 2, "name": "About", "item": f"{SITE['url']}/about/"}
        ]
    }
    body = f"""<div class="wrap">
  <nav class="crumb" aria-label="Breadcrumb"><a href="../">Home</a><span>/</span><span>About</span></nav>
  <header class="page-head">
    <span class="kicker">Texas A&amp;M University · PVFA</span>
    <h1 class="page-title">About the Lab</h1>
    <div class="rule" aria-hidden="true"></div>
  </header>

  <p class="statement">The core mechanic resembles the therapeutic or educational action. The aesthetics get gamified, not the other way around.</p>

  <div class="prose">
    <p>Directed by <strong>Dr. Bryan Kim</strong> (Assistant Professor of Game Design, Ph.D. in Critical Game Design from RPI—the first U.S. Ph.D. program in the field), the Texas A&amp;M Game Lab designs playable prototypes across serious games, digital therapeutics, educational games, XR, accessible BCI gaming, and AI in games.</p>
  </div>

  <section style="padding-top:60px" aria-labelledby="people-h">
    <div class="section-head"><h2 class="section-h" id="people-h">People</h2></div>
    <ul class="people-list">{people_html}</ul>
  </section>
</div>

<section class="section-pad section-alt" style="margin-top:68px" aria-labelledby="courses-h">
  <div class="wrap">
    <div class="section-head">
      <span class="kicker">Taught by Dr. Bryan Kim</span>
      <h2 class="section-h" id="courses-h">TAMU Game Design &amp; Studio Courses</h2>
    </div>
    <ul class="course-pills">{courses_html}</ul>
    <div class="official-row" aria-label="Official Texas A&amp;M PVFA degree pages">
      {official_html}
    </div>
  </div>
</section>

<section class="section-pad" aria-labelledby="collab-h">
  <div class="wrap">
    <div class="section-head"><h2 class="section-h" id="collab-h">Collaborators</h2></div>
    <div class="collab-group">
      <p class="collab-sub">Partner Labs</p>
      <ul class="collab-cards">{labs_html}</ul>
    </div>
    <div class="collab-group">
      <p class="collab-sub">Faculty Collaborators</p>
      <ul class="collab-cards">{fac_html}</ul>
    </div>
    <div class="cta-row" style="margin-top:42px">
      <a class="btn" href="../connect/">Walk the 4-Town Map &#8594;</a>
      <a class="btn btn-ghost" href="../projects/">Play All {len(PROJECTS)} Demos</a>
    </div>
  </div>
</section>
"""
    write_file("about/index.html", render_shell(
        title="About, Courses & People — Texas A&M Game Lab | Dr. Bryan Kim (TAMU)",
        description="Meet Dr. Bryan Kim (Assistant Professor of Game Design, Ph.D. in Critical Game Design from RPI) and explore TAMU courses (VIST 205, 305, 405, 386, 428/VIZA 638, 487/CSCE 443) and Texas A&M Game Lab collaborators.",
        canonical_path="/about/",
        active_nav="about",
        body_html=body,
        base="../",
        extra_jsonld=[courses_jsonld(), crumb_ld],
        include_projects_js=True
    ))

# ==================== 5. CONNECT PAGE (4-TOWN RPG) ====================
def build_connect():
    crumb_ld = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Texas A&M Game Lab", "item": f"{SITE['url']}/"},
            {"@type": "ListItem", "position": 2, "name": "Connect", "item": f"{SITE['url']}/connect/"}
        ]
    }
    body = f"""<div class="wrap">
  <nav class="crumb" aria-label="Breadcrumb"><a href="../">Home</a><span>/</span><span>Connect</span></nav>
</div>
{render_rpg_section("Choose Your Path", "Texas A&M Game Lab · Interactive Overworld", heading_tag="h1")}
<section class="section-pad" aria-labelledby="links-h">
  <div class="wrap" style="text-align:center">
    <h2 class="section-h" id="links-h">More Links</h2>
    <div class="cta-row">
      <a class="btn" href="mailto:bryankim@tamu.edu">Email bryankim@tamu.edu</a>
      <a class="btn btn-ghost" href="https://bryankim.org/">bryankim.org &#8599;</a>
      <a class="btn btn-ghost" href="{DIRECTOR['pvfaUrl']}" target="_blank" rel="noopener">PVFA Faculty Page &#8599;</a>
    </div>
  </div>
</section>
"""
    write_file("connect/index.html", render_shell(
        title="Connect & Choose Your Path — Texas A&M Game Lab (TAMU Game Design)",
        description="Explore the interactive 4-town map for prospective undergrads, current Texas A&M students, VCIM Ph.D. applicants, and clinical or industry collaborators to connect with Dr. Bryan Kim.",
        canonical_path="/connect/",
        active_nav="connect",
        body_html=body,
        base="../",
        extra_jsonld=[crumb_ld],
        include_projects_js=True,
        include_rpg_js=True
    ))

# ==================== 6. SITEMAP, ROBOTS, LLMS.TXT ====================
def build_discovery_files():
    urls = [
        ("/", "1.0"),
        ("/projects/", "0.9"),
        ("/about/", "0.9"),
        ("/connect/", "0.85"),
    ] + [(f"/projects/{p['id']}/", "0.85") for p in PROJECTS]

    sm_entries = "\n".join(
        f"  <url>\n    <loc>{SITE['url']}{path}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <priority>{prio}</priority>\n  </url>"
        for path, prio in urls
    )
    write_file("sitemap.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sm_entries}\n</urlset>\n')

    robots = f"""User-agent: *
Allow: /

User-agent: Googlebot
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: GPTBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: PerplexityBot
Allow: /

Sitemap: {SITE['url']}/sitemap.xml
"""
    write_file("robots.txt", robots)

    proj_lines = "\n".join(f"- [{p['title']}]({SITE['url']}/projects/{p['id']}/): {p['hook']} — {p['blurb']}" for p in PROJECTS)
    course_lines = "\n".join(f"- {c['code']}: {c['title']}" for c in D["courses"])
    off_lines = "\n".join(f"- [{l['label']}]({l['url']})" for l in D["officialLinks"])
    llms = f"""# Texas A&M Game Lab (tamu.games)

> Research lab at Texas A&M University's College of Performance, Visualization & Fine Arts (PVFA), directed by tenure-track Assistant Professor of Game Design Dr. Bryan Kim.

## Director & Credentials
- **Dr. Bryan Kim** (https://bryankim.org/) — Tenure-track Assistant Professor of Game Design (PVFA), Director of the Texas A&M Game Lab, Faculty Fellow at the Institute for Applied Creativity (IAC), and Core Faculty in the Ph.D. in Visual Computing & Interactive Media (VCIM).
- **Education**: Ph.D. in Critical Game Design, Rensselaer Polytechnic Institute (first Ph.D.-granting program in Critical Game Design in the United States); M.E.T., Carnegie Mellon University Entertainment Technology Center; B.S., Purdue University. Former Fortnite Battle Royale Producer at Epic Games and Founder of MeDKit.
- **Expertise**: Game Design & Development, Social AI in Games, Serious Games, Therapeutic Games / Digital Therapeutics, Educational Games, XR/VR/MR & Embodied Interaction Research, Accessible & Brain-Computer Interface (EEG/BCI) Gaming, Alzheimer's Cognitive Training Games, and Human-Centered AI in Gaming.

## Site Pages
- [Home & Playable Showcase]({SITE['url']}/)
- [All 8 Playable Projects]({SITE['url']}/projects/)
- [About, People & Courses]({SITE['url']}/about/)
- [Connect (4-Town Interactive Map)]({SITE['url']}/connect/)

## Courses Taught by Dr. Bryan Kim at Texas A&M
{course_lines}

## Official Texas A&M PVFA Degree Pages
{off_lines}

## Active Research Prototypes
{proj_lines}

## Contact
- Email: {SITE['email']}
- Personal Site: https://bryankim.org/
- Official PVFA Profile: {DIRECTOR['pvfaUrl']}
"""
    write_file("llms.txt", llms)

if __name__ == "__main__":
    build_home()
    build_projects_index()
    build_project_pages()
    build_about()
    build_connect()
    build_discovery_files()
    print(f"Built tamu.games V2: 4 core pages + {len(PROJECTS)} project pages + sitemap.xml + robots.txt + llms.txt")
