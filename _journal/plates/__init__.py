"""Paper figures. Importing a collection registers its verified examples by public paper ID."""
from html import escape
import json
from xml.etree.ElementTree import fromstring
from pathlib import Path
from .drawing import plates, svg, experiments
from . import analysis_figures, constructions, discrete, geometry, networks

INK = Path(__file__).with_name('ink.css').read_text(encoding='utf-8')
FEATURED = ('signed-shortest-paths', 'polygon-perimeter', 'terkel-restricted-pair-sums')
MORPH = {'gaussian-mmse-finite-laws', 'nonlinear-dirichlet-equality', 'polygon-perimeter',
         'width-three-unit-interval-orders', 'faifman-quotient-girth', 'signed-gaussian-quadratic-forms'}


def figure(slug, pdf):
    if slug not in plates:return ''
    p = plates[slug]
    states,buttons = [],[]
    for i,frame in enumerate(p.frames):
        control = ''
        if slug in experiments and i==len(p.frames)-1:
            record=experiments[slug]
            control='<div class="figure-experiment" hidden></div><script type="application/json" class="experiment-data">'+json.dumps(record,separators=(',',':'))+'</script>'
        values=''
        if 'class="plot-bin"' in frame.art:
            plot=fromstring('<drawing>'+frame.art+'</drawing>')
            bins=plot.findall('g[@class="plot-bin"]')
            rows=''.join(f'<tr><th scope="row">{escape(b.get("data-x"))}</th><td>{escape(b.get("data-y"))}</td></tr>' for b in bins)
            values='<details class="figure-values"><summary>Plotted values</summary><table><thead><tr><th scope="col">Horizontal label</th><th scope="col">Value</th></tr></thead><tbody>'+rows+'</tbody></table></details>'
        kind=' experiment-view' if control else ''
        states.append(f'<section class="figure-state{kind}" id="figure-view-{i}"><div class="figure-surface">{svg(frame.art, p.title + ". " + frame.label)}</div>'
                      f'<div class="figure-note"><h3>{escape(frame.label)}</h3><p>{escape(frame.caption)}</p>{control}{values}</div></section>')
        buttons.append(f'<button type="button" id="figure-tab-{i}" aria-controls="figure-view-{i}">{escape(frame.label)}</button>')
    reference=escape(p.reference)
    source=f'<a href="{escape(pdf,quote=True)}">Paper (PDF)</a>' if pdf else '<a href="#statement">Paper statement</a>'
    return f'''<figure id="figure" class="paper-figure" data-morph="{str(slug in MORPH).lower()}" aria-labelledby="figure-title">
<figcaption><h2 id="figure-title">{escape(p.title)}</h2><button class="expand-figure" type="button" hidden>Enlarge<span aria-hidden="true"> ⤢</span></button></figcaption>
<div class="figure-tabs" aria-label="Figure views" hidden>{''.join(buttons)}</div>
<div class="figure-views">{''.join(states)}</div>
<div class="figure-source"><span>{reference}</span>{source}</div></figure>'''


def thumbnail(p, with_title=False):
    slug=p['id']
    paper_name=f'<span class="thumb-paper">{escape(p["title"])}</span>' if with_title else ''
    return f'''<a class="figure-preview" href="{slug}.html#figure">
<span class="thumb-surface"><img src="assets/figures/{slug}.svg" alt="" loading="lazy" decoding="async" width="480" height="280"></span>
<span class="thumb-title">{escape(plates[slug].title)}</span>{paper_name}</a>'''


def write_art(destination):
    base=destination/'assets'/'figures';base.mkdir(parents=True,exist_ok=True)
    # The gallery images share one presentation stylesheet when embedded inline in HTML.
    # Standalone image resources need their own self-contained palette.
    (destination/'assets'/'figure-ink.css').write_bytes(INK.encode())
    for slug,p in plates.items():
        f=p.frames[0]
        output=f'<svg xmlns="http://www.w3.org/2000/svg" class="math-drawing" viewBox="0 0 480 280" width="480" height="280"><title>{escape(p.title)}</title><desc>{escape(f.caption)}</desc><style>{INK}</style>{f.art.replace("shell-GRADIENT","shell-gradient")}</svg>'
        (base/(slug+'.svg')).write_bytes(output.encode())
