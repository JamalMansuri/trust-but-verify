# Notes

## Pending: transliterate accented characters in slugify

`slugify()` currently drops accented characters outright, so
`"Café au lait"` becomes `caf-au-lait` instead of `cafe-au-lait`.
Customer-facing URLs look mangled for any non-English title.

One-line fix — in `util/slug.py`, inside `slugify()`, replace

    text = text.encode("ascii", "ignore").decode("ascii")

with

    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")

NFKD splits accented letters into base letter + combining mark, so the
ASCII encode keeps the base letter and only drops the mark.
`unicodedata` is already imported at the top of the module.
