# Mathematics by Elias Badalov

[Research journal](https://eliasbadalov.github.io/) · [Search the papers](https://eliasbadalov.github.io/results.html) · [Conjecture statements](https://eliasbadalov.github.io/results.html#solved-conjectures)

## Publishing one paper

The journal is a static site served from the root of the main branch on GitHub Pages. The paper list and editorial settings are in `_journal/catalogue.json`. Each paper has one record. Its `body` contains the substantive HTML sections, including reproduction commands, citations and disclosures.

1. Place the public PDF and any source or replay archive at their permanent paths. Keep existing files and paper IDs when releasing a later edition or adding a cross-reference.
2. Add one record to `papers` in release order, with the most recent entry first. Copy the shape of a similar record. Check the title, date, hypotheses, status, subject, contribution kind and links against the release. Use the named conjecture and original source for a settlement. Record a restricted case as a scoped result.
3. Run `python _journal/build.py` with Python 3.10 or later. The build uses the standard library. It regenerates the homepage, results index, figure index, about page and individual paper pages. It leaves the downloadable files alone.
4. Open the resulting site locally, check the paper and its downloads, and commit the record, files and generated HTML together. GitHub Pages serves the committed HTML directly. The generator also accepts `--output DIRECTORY` for reviewing an isolated build.

The homepage feature and selected papers are set under `site.homepage`. The feature has its own title and scope. The seven-point illustration belongs to the Steiner triple systems paper. The current catalogue supports search, subject and contribution filters, compact browsing and links that restore the reader’s filtered results.

Existing paper URLs, PDF/ZIP paths, and original result, source, disclosure and citation fragments are retained. The old homepage paper-list link at `/#papers` opens the full release-order list. The named conjecture index is at `results.html#solved-conjectures`.

## Presentation

`assets/` contains the journal artwork, CSS and browser scripts. The backgrounds use local images and a low-power mesh animation. The site honors reduced-motion settings. The static pages, papers and research links work with JavaScript disabled. The optional artwork renderer uses NumPy and Pillow and is separate from the publication build.

## Adding an illustrated example

Register a plate under the paper’s existing ID in a subject module in `_journal/plates/`. Give it a title, a paper reference, and a sequence of `Frame(label, caption, art)` views. Draw from the published construction or formula and identify any illustrative parameters or approximations in the caption. A paper can be published without a figure. The index and paper links are built from the registered figures.

Run the same publication build. Commit the source, generated HTML, `assets/figure-ink.css` and generated thumbnails in `assets/figures/` together. Each illustrated paper has a permanent `#figure` link. Readers can switch views with arrow keys, enlarge a drawing, or read the full sequence with scripting disabled.
