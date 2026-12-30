# hed-specification

Purpose: source of the HED (Hierarchical Event Descriptors) specification - Sphinx/MyST markdown chapters published as HTML via GitHub Pages. Not in scope: no runtime Python package, no test suite, and no schema files - HED schemas live in the `hed-schemas` repository.

## Commands

Test framework: none (documentation-only repository; no test suite).

Run commands from the activated `.venv`; CI runs the equivalents via uvx.

- Install dev env: `python -m venv .venv`, activate it, then `pip install -e ".[dev]"`
- Build docs: `sphinx-build -b html docs/source docs/_build/html`
- Spelling: `typos`
- Character table: `python scripts/generate_character_table.py` regenerates the section 2.2 table in `docs/source/02_Terminology.md` from `docs/source/_static/character_sets.json`; `--check` fails when the table or the file is off (CI: `character-sets.yaml`). Edit the JSON, never the table.
- Reserved-tag tables: `python scripts/generate_reserved_table.py` regenerates the section 3.2.8 tables in `docs/source/03_HED_formats.md` from `docs/source/_static/reserved_tags.json`; `--check` fails when the tables or the file are off (CI: `reserved-tags.yaml`). Edit the JSON, never the tables.
- Unit-plural table: `python scripts/generate_unit_plural_table.py` regenerates the Appendix A.1.1 table of unit plurals in `docs/source/Appendix_A.md` from `docs/source/_static/unit_plurals.json`; `--check` fails when the table or the file is off (CI: `unit-plurals.yaml`). Edit the JSON, never the table.
- Markdown format check: `python -m mdformat --check --wrap no --number docs/source *.md`
- PDF: `python scripts/build_pdf.py` (needs Chrome or Edge) writes `docs/_build/pdf/hed-specification-<version>.pdf`; `--prerelease` adds the unreleased banner. Release PDFs live in `releases/`: `python scripts/do_spec_release.py prepare|notes|check` (see `RELEASE_GUIDE.md`); `check` needs no browser (CI: `releases.yaml`).
- Link check (after building docs): `lychee --config lychee.toml 'docs/_build/html/**/*.html'`

CI runs the same checks on every push and PR to `main` (`.github/workflows/`): deploy-docs.yml (Sphinx build of the released site and of `/prerelease/` with its PDF; also deploys on a published release), typos.yaml, mdformat.yaml, character-sets.yaml, reserved-tags.yaml and unit-plurals.yaml (the generators' `--check`), releases.yaml (`do_spec_release.py check`), and links.yaml (weekly schedule plus manual).

## Layout

- `docs/source/` - the spec chapters (`01_Introduction.md` ... `Appendix_B.md`), `conf.py`, and static assets. This is the content of the repository.
- `.github/workflows/` - CI pipelines listed above.
- `releases/` - the committed release PDFs (`hed-specification-X.Y.Z.pdf`) and `hed-specification-latest.pdf`; written by `scripts/do_spec_release.py prepare`, never by hand.
- `scripts/` - the table generators, `build_pdf.py`, and `do_spec_release.py`.
- `pyproject.toml` - project metadata, `[dev]` dependencies, typos config.
- `lychee.toml` - link-checker configuration.
- `.status/` - working notes. Gitignored; local to each machine.

## Conventions that differ from defaults

- **ASCII only** in prose, code, comments, and filenames: `-` not em or en dashes, `->` not arrows, `...` not an ellipsis character, straight quotes. Exception: genuine data (author names, dataset titles, recorded API responses) keeps whatever characters it actually contains.
- Markdown headers in sentence case: capitalize the first word, proper nouns, and acronyms only (`## Build and validation`, not `## Build and Validation`).
- Line endings are LF everywhere; `.gitattributes` normalizes on commit and `.vscode/settings.json` on save. Files always end with a newline.
- Markdown must pass `mdformat --check --wrap no --number`. Tables are written without alignment padding (`compact_tables` in `.mdformat.toml`).
- Use proper heading hierarchy: `#` chapters, `##` sections, `###` subsections.

## HED annotation conventions

- Tags are case-sensitive and use `/` for hierarchy (`Sensory-event/Visual/Color/Red`); groups use parentheses: `(Onset, Sensory-event, (Circle, Blue))`.
- Use backticks for inline HED tags and fenced code blocks with the `hed` language tag for multi-line examples; show short form (`Red`) and long form together when helpful.
- Use precise terminology as defined in `docs/source/02_Terminology.md`, and distinguish the specification version (owned by `pyproject.toml`) from the HED schema version (8.x.x).
- Version identifiers in prose are unquoted code spans: `8.4.0`, `lang_1.1.0`. In comparisons only the number is in code font, the operator is plain text: versions >= `8.0.0`. Quotes appear only inside literal syntax: version-specification lists (`['8.4.0', 'sc:lang_1.1.0']`) and file headers (`version="8.4.0"`). Section references (`[3.2.4. Tags that take values]`) stay bare.
- Do not add notes saying which specification version introduces or changes a rule ("from specification `4.0.0`"); `CHANGELOG.md` records that. Differences for HED schema versions are kept: a rule that depends on the schema version still names it (standard schemas >= `8.5.0`), and Appendix B.3 (Differences for earlier schema versions) stays.
- Use standardized error codes (`CHARACTER_INVALID`, `COMMA_MISSING`, ...) as listed in `docs/source/Appendix_B.md`; add new codes there in the existing format.

## Rules that are easy to get wrong

- Cross-reference chapters with relative markdown links (`[Chapter 4: Basic event annotation](04_Basic_annotation.md)`) and sections with anchors (`[See Definition syntax](#45-definition-syntax)`).
- Write for tool implementers: no ambiguous or informal language, and keep specification statements separate from implementation details.

## Related repositories

- `hed-schemas` - the HED schema XML/mediawiki sources this spec describes. Not vendored here; a session that needs it must be granted access to that checkout.
- `hed-resources` - user-facing documentation and tutorials.

## Where the thinking lives

`.status/` is gitignored, so it exists only on the machine that wrote it and never in a fresh clone or worktree.

- `.status/README.md` - the index. Read this first; it lists what is active.
- `.status/decisions.md` - why things are the way they are. Read before proposing structural changes. Append entries; never rewrite one.
- `.status/plans/*.md` - active plans, named `YYYY-MM-DD_<slug>.md` with the day the plan was written (date first); prompts in `.status/prompts/` are named the same way. Check the `Status:` header and the `[ ]` / `[x]` markers before starting work.
- `.status/local-environment.md` - this machine's paths, interpreter, and quirks. Tool-agnostic. Never copy its contents into a committed file.
- IMPORTANT: do not read `.status/archive/` unless a file is named for you. Nothing new is created at the `.status/` root.

## Working agreements

- IMPORTANT: every file written to `.status/` opens with a `For humans:` summary - three or four sentences, at the very top: what the file is and what a person needs to take from it. The same applies to a long answer in a session: lead with the conclusion.
- IMPORTANT: temporary scripts, experiments, and one-off test files go in `.status/scratch/` - **never the repository root**. Delete them when the experiment ends; anything in `scratch/` may be deleted unread.
- IMPORTANT: never delete or rewrite a file under `.status/` without asking first. Appending is fine.
- For a change spanning more than three files, write a plan to `.status/plans/` and stop for review before editing.
- When you are guessing about an external API or data format, say so explicitly rather than assuming.
- Show evidence, not assertions: the command you ran and its actual output.
- Do not commit, push, or create branches unless asked.
- Work goes on the current branch, never on `main`. If the current branch is `main`, ask before editing.
