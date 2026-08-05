# TODO

## Rename `Parser.feed` -> `Parser.consume`

`feed` is a leftover from the old push-parser prototype. The rest of the
package already talks about *consuming* input (`pending` is documented as
"unconsumed partial input", the docstrings say "consume a chunk"), and the
0.4 CLI branch uses `consume` everywhere. Land the rename before 0.4:

- [ ] Rename the method in `parsekit/parser.py`.
- [ ] Update every call site across the package (`parsekit/streams.py`,
      `parsekit/__init__.py`) and the tests.
- [ ] Rename only — no behavior or signature changes.

Docstrings that use the word "consume" descriptively are fine as they are.

Notes: the suite is quick (well under a second). The report from the last
full run is in `.test-results.json` if you want the baseline.
