# Mathematics by Elias Badalov

Research papers in combinatorics, geometry, probability, and related areas. Each paper page gives the main result and links to the PDF and any available source or verification files.

- [Research journal](https://eliasbadalov.github.io/)
- [Browse and search papers](https://eliasbadalov.github.io/results.html)
- [Selected findings, with reading notes](https://eliasbadalov.github.io/results.html?sort=significance)
- [Conjecture statements](https://eliasbadalov.github.io/results.html#solved-conjectures)
- [Illustrated examples](https://eliasbadalov.github.io/figures.html)

## Updating the journal

Add the public paper to `_journal/catalogue.json`, following a record with the same kind of contribution. Use the public release date, paper title, exact scope, and versioned links. Keep companion deposits with their paper and give each verification statement the scope supported by its source. Keep existing paper IDs, downloads and fragment identifiers stable.

Run `python -B _journal/build.py` and review the generated pages. New papers appear in the chronological index automatically. To include one in the significance view, add its ID to `site.homepage.selected` in editorial order and set its `selectionQuestion` and `selectionNote`. The note should identify what the paper settles or changes and any material restriction. The homepage draws its reading suggestions from the same list. A new illustrated example can be registered under the paper ID in `_journal/plates/`.
