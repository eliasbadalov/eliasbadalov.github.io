"""Build the static journal with Python 3.10+. Run from any directory."""
import argparse
from datetime import date
from html import escape, unescape
import json
from pathlib import Path
import re
from urllib.parse import urlencode
from plates import FEATURED, figure, plates, thumbnail, write_art

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parent
model = json.loads((SOURCE / "catalogue.json").read_text(encoding="utf-8"))
site, papers = model["site"], model["papers"]
by_id = {p["id"]: p for p in papers}
FEATURE = site["homepage"]["feature"]
SELECTION = site["homepage"]["selected"]


def e(value):
    return escape(str(value), quote=True)


def date_label(value):
    d = date.fromisoformat(value)
    return f'{d.day} {d:%b %Y}'


def link(href, label, cls=""):
    attribute = f' class="{e(cls)}"' if cls else ""
    return f'<a href="{e(href)}"{attribute}>{e(label)}</a>'


def resources(items):
    entries = "".join("<li>" + link(item["href"], item["label"].replace(" ↗","")) + "</li>" for item in items)
    return f'<ul class="resource-links">{entries}</ul>' if entries else ""


def paper_url(p):
    return p["id"] + ".html"


def pdf_url(p):
    return next((r["href"] for r in p["resources"] if r["href"].endswith(".pdf") or "/pdf/" in r["href"] or r["label"]=="Read PDF"), None)


def layout(title, path, body, *, active, description="", extra_head=""):
    nav = []
    for name, target, tab in [("Home","./","home"),("Papers","results.html","papers"),("Figures","figures.html","figures"),("About & contact","about.html","about")]:
        current = ' aria-current="page"' if active == tab else (' aria-current="location"' if active=="record" and tab=="papers" else "")
        nav.append(f'<a href="{target}"{current}>{name}</a>')
    canonical = site["publicBase"].rstrip("/") + "/" + path
    description = description or "Mathematics research by Elias Badalov, with papers, proofs and reproducibility materials."
    return f'''<!doctype html>
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(description)}">
<link rel="canonical" href="{e(canonical)}"><meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f4f7f8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#142331" media="(prefers-color-scheme: dark)">
<meta property="og:type" content="{'article' if active=='record' else 'website'}"><meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}"><meta property="og:url" content="{e(canonical)}">
<link rel="icon" type="image/svg+xml" href="assets/mark.svg"><link rel="stylesheet" href="assets/journal.css">
<link rel="stylesheet" href="assets/figures.css"><script src="assets/current.js" defer></script><script src="assets/reading.js" defer></script>{extra_head}
</head><body class="journal {active}">
<div class="ambient" aria-hidden="true"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/tide-night.webp">
<img src="assets/tide-day.webp" alt="" width="2304" height="1440" decoding="async"></picture><canvas></canvas></div>
<a href="#main" class="skip-link">Skip to content</a>
<header class="site-header"><nav aria-label="Main navigation">{''.join(nav)}</nav></header>
{body}
<footer class="site-footer"><nav aria-label="Footer">{link('results.html','Papers')}{link('mailto:'+site["email"],'Email')}{link(site["repository"],'GitHub')}</nav><a href="#main">Back to top</a></footer>
</body></html>
'''


def entry(p):
    # Preserve the original homepage entry structure for incoming publication batches.
    return f'''<article class="entry">
<p class="metadata"><time datetime="{e(p['date'])}">{date_label(p['date'])}</time> <span>{e(p['status'])}</span></p>
<h3>{link(paper_url(p),p['title'])}</h3><p>{e(p['summary'])}</p>
<ul class="links" aria-label="Paper resources">{''.join('<li>'+link(r['href'],r['label'])+'</li>' for r in p['resources'])}</ul>
<span class="entry-field">{e(p['field'])}</span></article>'''


def homepage():
    p = by_id[FEATURE]
    selected = [by_id[k] for k in SELECTION if k != FEATURE][:3]
    figure = (SOURCE/"fano.html").read_text(encoding="utf-8") if FEATURE=="gyarfas-steiner-triple-systems" else ""
    paper_actions = link(paper_url(p),"Paper and files","button")
    if pdf_url(p): paper_actions += link(pdf_url(p),"Read PDF")
    featured_figures = "".join(thumbnail(by_id[k]) for k in FEATURED if k in by_id)
    month = date.fromisoformat(p["date"]).strftime("%B %Y")
    selected_rows = "".join(
        f'<li><span class="entry-field">{e(item["field"])}</span><h3>{link(paper_url(item), item["selectionQuestion"])}</h3>'
        f'<p>{e(item["selectionNote"])}</p></li>' for item in selected)
    body = f'''<main id="main" tabindex="-1">
<section class="journal-intro"><div class="author-heading"><h1 id="page-title">{e(site["name"])}</h1><p>{e(site["bio"])}</p></div><p class="intro-line">{e(site["intro"])}</p>{link("results.html","All papers","button")}</section>
<section class="journal-feature" aria-labelledby="featured"><div class="feature-heading"><p class="eyebrow">Featured paper <span>{e(month)}</span></p><h2 id="featured">{link(paper_url(p),p.get("homepageTitle",p["title"]))}</h2><p class="subtitle">{e(p.get("homepageSubtitle",p["field"]))}</p></div>
{figure}<div class="feature-body"><p>{e(p.get("homepageDescription",p["summary"]))}</p><div class="feature-actions">{paper_actions}</div><p class="fine">{e(p.get("homepageEvidence",p["status"]))}</p></div></section>
<section class="reading-selection"><div class="section-heading"><h2>Selected findings</h2>{link('results.html?sort=significance','See the selection')}</div><ul class="reading-columns">{selected_rows}</ul></section>
<section class="featured-figures" aria-labelledby="featured-figures"><div class="section-heading"><h2 id="featured-figures">Figures</h2>{link('figures.html','Figure index')}</div><div class="figure-shelf">{featured_figures}</div></section>
<section class="recent-section" id="papers" aria-labelledby="papers-title"><div class="section-heading"><h2 id="papers-title"><span class="recent-label">Recent papers</span><span class="all-label">Papers</span></h2>{link('results.html','Search all papers')}</div>
<div class="entries">
{chr(10).join(entry(paper) for paper in papers)}
</div></section>
</main>'''
    return layout(site["name"]+" | Mathematics","",body,active="home")


def result_entry(p):
    searchable = " ".join([p["title"],p["summary"],p["field"],p["subject"],p["kind"]]+[l["label"] for l in p["posingSources"]]+[s["title"] for s in p["settlements"]])
    searchable += " " + " ".join(item["label"]+" "+item["href"] for item in p["resources"])
    searchable += " " + " ".join(item["title"] for item in p.get("verificationArchives",[]))
    pdf = pdf_url(p)
    primary = [r for r in p["resources"] if r["href"] == pdf]
    editions = [r for r in p["resources"] if r["href"] != pdf]
    if p['id'] in plates:
        primary.append({'href':paper_url(p)+'#figure','label':'View figure'})
    more = '<details class="file-menu"><summary>Files &amp; editions</summary>'+resources(editions)+'</details>' if editions else ''
    features = []
    if p["id"] in plates: features.append("figure")
    if any("lean" in r["label"].lower() for r in p["resources"]): features.append("lean")
    selection = ''
    position = ''
    if p["id"] in SELECTION:
        position = str(SELECTION.index(p["id"]))
        selection = '<aside class="selection-note"><strong>Why read it</strong> '+e(p["selectionNote"])+'</aside>'
    return f'''<li class="result" id="paper-{e(p['id'])}" data-paper="{e(p['id'])}" data-date="{e(p['date'])}" data-position="{position}" data-features="{' '.join(features)}" data-subject="{e(p['subject'])}" data-kind="{e(p['kind'])}" data-search="{e(searchable)}">
<p class="result-field">{e(p['field'])}<span>{date_label(p['date'])}</span></p>
<article><div class="row-kind">{e(p['kind'])}</div><h2>{link(paper_url(p),p['title'])}</h2><p>{e(p['summary'])}</p>
{selection}<div class="row-files">{resources(primary)}{more}</div></article></li>'''


def verification_index():
    rows=[]
    for p in papers:
        refs=[r for r in p["resources"] if "lean" in r["label"].lower() or "verification files (figshare)" in r["label"].lower()]
        if refs:
            rows.append('<li><h3>'+link(paper_url(p),p["title"])+'</h3>'+resources(refs)+'</li>')
    for item in model.get("standaloneArchives",[]):
        rows.append('<li><h3>'+link(item["href"],item["title"])+'</h3><p>'+e(item["description"])+'</p></li>')
    return '<section class="statement-index" id="verification-archives"><h2>Lean and verification archives</h2><ul class="archive-list">'+''.join(rows)+'</ul></section>'


def catalogue():
    options = lambda values: "".join(f'<option>{e(v)}</option>' for v in values)
    subjects = sorted({p["subject"] for p in papers})
    types = ["Conjecture settlement","Classification","Scoped result","Other contribution"]
    statements = []
    other_questions = []
    for p in papers:
        for s in p["settlements"]:
            cited = [l for l in s["links"] if l["href"].startswith(("https://","http://"))]
            target = statements if p["kind"]=="Conjecture settlement" else other_questions
            target.append(f'<li class="result"><span class="result-field">{e(s["outcome"])}</span><article><h3>{link(paper_url(p),s["title"])}</h3><p>{e(s["summary"])}</p>{resources(cited)}</article></li>')
    other_index=('<section class="statement-index"><details><summary>Other posed questions</summary><ol class="result-list" role="list">'+''.join(other_questions)+'</ol></details></section>') if other_questions else ''
    body = f'''<main id="main" tabindex="-1" class="catalogue-page"><header class="page-intro catalogue-heading"><div><h1 id="results-title">Papers</h1></div><nav class="index-jumps" aria-label="Research indexes"><a href="#solved-conjectures">Conjecture index</a><a href="#verification-archives">Verification archives</a></nav></header>
<form id="result-search" class="filters" role="search" hidden><div class="search-field"><label for="result-query">Search papers or posed problems</label><input type="search" id="result-query" name="q" placeholder="Title, name, subject or DOI" aria-controls="results-list"></div><button type="button" id="refine" hidden aria-controls="refinements" aria-expanded="false">Filters</button><div id="refinements"><div><label for="subject">Subject</label><select name="subject" id="subject"><option value="">All subjects</option>{options(subjects)}</select></div><div><label for="kind">Contribution</label><select name="kind" id="kind"><option value="">All contributions</option>{options(types)}</select></div><div><label for="material">Material</label><select name="material" id="material"><option value="">All materials</option><option value="figure">With a figure</option><option value="lean">With Lean files</option></select></div><button type="reset">Clear filters</button></div></form>
<div class="results-status"><p id="result-count" role="status">{len(papers)} public papers</p><label class="abstract-toggle" hidden><input type="checkbox" id="show-summaries" checked> Show summaries</label><label class="sort-control" hidden for="sort">Order <select form="result-search" name="sort" id="sort"><option value="">Newest first</option><option value="significance">Significance</option><option value="oldest">Oldest first</option><option value="title">Title A–Z</option></select></label></div>
<p id="sort-explanation" hidden>Significance puts {len(SELECTION)} editorial selections first, each with a reading note. Other papers follow by date.</p>
<p id="no-results" class="empty-state" hidden>No papers match this search. <button type="reset" form="result-search">Clear search and filters</button></p>
<section aria-labelledby="all-results-title"><h2 class="sr-only" id="all-results-title">All public research</h2>
<ol id="results-list" class="result-list" role="list">
{chr(10).join(result_entry(p) for p in papers)}
</ol></section>
<section class="statement-index" aria-labelledby="solved-conjectures" id="conjecture-index"><details><summary id="solved-conjectures">Conjecture statements and posing sources</summary><ol class="result-list" role="list">{''.join(statements)}</ol></details></section>{other_index}{verification_index()}</main>'''
    return layout("Papers | "+site["name"],"results.html",body,active="papers")


def detail(p):
    url = paper_url(p)
    extras=[]
    exact=""
    if p.get("preciseStatement"):
        exact='<section class="exact-scope"><h2>Exact scope</h2>'+''.join('<p>'+e(t)+'</p>' for t in p["preciseStatement"])+'</section>'
    if p["settlements"]:
        extras.append('<section><h2>'+('Conjectures addressed' if p['kind']=='Conjecture settlement' else 'Posed questions')+'</h2>'+''.join('<h3>'+e(s["title"])+'</h3><p>'+e(s["outcome"])+'. '+e(s["summary"])+'</p>'+resources([l for l in s['links'] if l['href'].startswith(('https://','http://'))]) for s in p["settlements"])+'</section>')
    existing_sources={l["href"] for s in p["settlements"] for l in s["links"]}
    posed=[l for l in p["posingSources"] if l["href"] not in existing_sources]
    if posed: extras.append('<section><h2>Posed source</h2>'+resources(posed)+'</section>')
    if p.get("additionalLinks"):extras.append('<section><h2>Further references</h2>'+resources(p['additionalLinks'])+'</section>')
    source_text = unescape(re.sub('<[^>]*>',' ',p['body']))
    evidence = []
    if p.get("computation") and p["computation"] not in source_text:
        evidence.append('<p>'+e(p['computation'])+'</p>')
    if p.get("formal"):
        evidence.append('<p>'+e(p['formal'])+'</p>')
    evidence.append('<p>'+e(p["status"])+'. External peer review is not documented in the cited record.</p>')
    contents = p["body"].replace(' ↗','')
    # Put additional context before the reproducibility material. Keep the original end matter last.
    cutoff = re.search(r'<section aria-labelledby="(?:source|reproduce|disclosure|citation)">',contents)
    split = cutoff.start() if cutoff else len(contents)
    research, end = contents[:split], contents[split:]
    end_matter = re.search(r'<section aria-labelledby="(?:disclosure|citation)">',end)
    split = end_matter.start() if end_matter else len(end)
    methods, credits = end[:split], end[split:]
    review_block='<section id="evidence"><h2>Verification and review</h2>'+''.join(evidence)+'</section>'
    # The published abstract is already in the header.
    paragraphs=list(re.finditer(r'<p>([^<>]+)</p>',research))
    for match in paragraphs:
        if unescape(match[1]).strip()==p["summary"].strip():
            candidate=research[:match.start()].rstrip()+'\n'+research[match.end():].lstrip('\r\n')
            if not re.search(r'<h2[^>]*>[^<]*</h2>\s*</section>',candidate):
                research=candidate
            break
    archives=p.get("verificationArchives",[])
    if archives:
        extras.append('<section id="verification-files"><h2>Verification files</h2>'+''.join('<h3>'+link(a["href"],a["title"])+'</h3><p>'+e(a["description"])+'</p>' for a in archives)+'</section>')
    if 'id="citation"' not in contents:
        record_url = site['publicBase'].rstrip('/') + '/' + url
        credits += (f'<section aria-labelledby="citation"><h2 id="citation">Cite this paper page</h2><p>{e(site["name"])}. '
                    f'“{e(p["title"])}.” {date_label(p["date"])}. {link(record_url,record_url)}</p></section>')
    reading=exact+research+''.join(extras)+methods+review_block+credits
    art = figure(p['id'],pdf_url(p))
    jumps = [('#figure','Figure')] if art else []
    jumps.append(('#statement','Statement and context'))
    if archives: jumps.append(('#verification-files','Verification files'))
    jumps.append(('#evidence','Verification and review'))
    jumps.append(('#citation','Citation'))
    subject_url = 'results.html?' + urlencode({'subject':p['subject']})
    paper_nav = ''.join(link(href,label) for href,label in jumps)
    ordered_files = sorted(p['resources'], key=lambda r: r['href'] != pdf_url(p))
    # Keep the authored sections verbatim, including old fragment IDs, replay commands and citations.
    body = f'''<main id="main" tabindex="-1" class="detail-page">{link("results.html","All papers","back-link")}
<header class="detail-intro"><p class="eyebrow">{e(p['field'])} <span>{e(p['kind'])}</span></p><h1>{e(p['title'])}</h1><p class="byline">{e(site['name'])} · <time datetime="{e(p['date'])}">{date_label(p['date'])}</time> · {e(p['status'])}</p>
<p class="lead">{e(p['summary'])}</p>{resources(ordered_files)}{p.get('editionNote','')}<nav class="paper-jumps" aria-label="Jump to a section">{paper_nav}</nav></header>
{art}<div class="detail-grid"><aside class="detail-aside"><nav aria-label="In this paper">{paper_nav}{link('results.html','All papers')}</nav></aside>
<article class="detail-body" id="statement"><div class="details">{reading}</div><nav class="subject-return" aria-label="Continue reading">{link(subject_url,p['subject'])}{link('results.html','All papers')}</nav></article></div></main>'''
    author=site['name'].split()
    meta={'citation_title':p['title'],'citation_author':author[-1]+', '+' '.join(author[:-1]),'citation_publication_date':p['date'].replace('-','/')}
    pdf = pdf_url(p)
    if pdf: meta['citation_pdf_url']=pdf if pdf.startswith('http') else site['publicBase']+'/'+pdf
    tags="".join(f'<meta name="{k}" content="{e(v)}">' for k,v in meta.items())
    if art:
        tags += '<link rel="stylesheet" href="assets/figure-ink.css"><script defer src="assets/figures.js"></script>'
    if 'experiment-data' in art:
        tags += '<script defer src="assets/figure-experiments.js"></script>'
    article={'@context':'https://schema.org','@type':'ScholarlyArticle','headline':p['title'],'author':{'@type':'Person','name':site['name']},'datePublished':p['date'],'url':site['publicBase']+'/'+url,'description':p['summary'],'creativeWorkStatus':p['status']}
    tags+='<script type="application/ld+json">'+json.dumps(article,ensure_ascii=False).replace('<',r'\u003c')+'</script>'
    return layout(p['title']+" | "+site['name'],url,body,active="record",description=p['summary'],extra_head=tags)


def gallery():
    groups = sorted({p['subject'] for p in papers if p['id'] in plates})
    anchor = lambda group: 'subject-' + re.sub(r'[^a-z0-9]+','-',group.lower()).strip('-')
    contents = []
    sections = []
    for group in groups:
        entries = sorted((p for p in papers if p['subject']==group and p['id'] in plates),key=lambda p:plates[p['id']].title)
        contents.append(f'<a href="#{anchor(group)}">{e(group)} <span class="subject-count">{len(entries)}</span></a>')
        thumbs = ''.join(thumbnail(p,with_title=True) for p in entries)
        sections.append(f'<section class="gallery-group" aria-labelledby="{anchor(group)}"><h2 id="{anchor(group)}">{e(group)}</h2><div class="figure-shelf">{thumbs}</div><a class="gallery-return" href="#subjects">Back to subjects</a></section>')
    body = f'''<main id="main" tabindex="-1"><header class="figure-gallery-intro"><div><h1>Figures</h1><p>Examples, constructions and bounds from the papers.</p></div><a class="gallery-frontispiece" href="busemann-self-area.html#figure"><img src="assets/figures/busemann-self-area.svg" width="480" height="280" alt=""><span>The Busemann self-area construction <span aria-hidden="true">↗</span></span></a></header><form id="find-figure" class="figure-search" role="search" hidden><label for="figure-query">Find a figure or paper</label><div><input id="figure-query" type="search" name="q" autocomplete="off" aria-controls="figure-groups"><button type="reset">Clear</button></div><output id="figure-count"></output></form><nav class="figure-contents" id="subjects" aria-label="Figure subjects">{''.join(contents)}</nav><p id="figure-empty" hidden>No figures match this search.</p><div id="figure-groups">{''.join(sections)}</div></main>'''
    return layout('Figures | '+site['name'],'figures.html',body,active='figures',description='Interactive mathematical figures with worked examples and references to the papers.',extra_head='<script src="assets/figure-index.js" defer></script>')


def about():
    body=f'''<main id="main" tabindex="-1" class="about-page"><header class="page-intro"><h1>About</h1><p class="lead">I’m {e(site['name'])}, an independent researcher working in mathematics.</p></header><div class="about-sections"><section><h2>Research</h2><p>I work on problems in combinatorics, geometry, algebra and probability. My papers are collected here with their sources and verification materials.</p>{link('results.html','Browse the papers')}</section><section><h2>Contact</h2><p>{link('mailto:'+site['email'],site['email'])}</p>{link(site['repository'],'GitHub repository')}</section></div></main>'''
    return layout("About & contact | "+site['name'],"about.html",body,active="about")


def build(destination):
    destination.mkdir(parents=True,exist_ok=True)
    if len(set(SELECTION)) != len(SELECTION) or any(not by_id[k].get("selectionNote") or not by_id[k].get("selectionQuestion") for k in SELECTION):
        raise ValueError("Each selected paper needs a unique ID, a question and an editorial note")
    if set(plates)-set(by_id):
        raise ValueError("Figure IDs must match public paper IDs")
    write_art(destination)
    pages={"figures.html":gallery(),"index.html":homepage(),"results.html":catalogue(),"about.html":about()}
    for paper in papers:
        if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*',paper["id"]):
            raise ValueError("Invalid paper ID")
        pages[paper_url(paper)] = detail(paper)
    if len(pages)!=len(papers)+4:raise ValueError("Duplicate paper ID")
    for name, text in pages.items():
        (destination/name).write_bytes(text.encode('utf-8'))
    print(f'{len(papers)} papers, {len(pages)} static pages.')


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT)
    build(parser.parse_args().output)
