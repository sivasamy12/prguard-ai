# PRGuard AI

[![Tests](https://github.com/sivasamy12/prguard-ai/actions/workflows/tests.yml/badge.svg)](https://github.com/sivasamy12/prguard-ai/actions/workflows/tests.yml)

Review Python pull requests with deterministic checks and optional language-model suggestions. Each finding includes a source location, a proposed change and a regression test idea.

**[See a sample review](EXAMPLE.md)** · [Inspect the checks](prguard.py) · [View CI runs](https://github.com/sivasamy12/prguard-ai/actions)

## Try it in a minute

Python 3.12 and Git are sufficient. No dependency installation or credentials are needed for the default checks.

```sh
git clone https://github.com/sivasamy12/prguard-ai.git
cd prguard-ai
python prguard.py --demo
python -m unittest -v
```

For example, returning `items.sort()` from a function can unexpectedly return None. PRGuard suggests using `sorted(items)` and checking the returned sequence in a test.

## Review your own branch

From a repository containing committed Python changes, point the CLI at the two revisions. The default comparison is HEAD~1 to HEAD. Uncommitted changes are excluded.

```sh
python /path/to/prguard.py --base origin/main --head HEAD --json review.json --markdown review.md
```

Use `--fail-on-findings` to return exit code 1 when findings exist. Reviews are advisory by default.

## Automatic pull request reviews

Copy `prguard.py` and `.github/workflows/review.yml` into the default branch of a Python repository. Open or update a pull request. In Actions, open the PRGuard run to see the review summary and download the JSON artifact. The workflow uses the base revision of the reviewer, reads the changed files as text and requires only read access. It does not post comments or approve merges.

## Optional AI review

Configure a Chat Completions compatible endpoint in your local shell. Set PRGUARD_KEY through your environment if authentication is required. Never commit a key.

```sh
export PRGUARD_ENDPOINT=http://localhost:11434/v1/chat/completions
export PRGUARD_MODEL=your-installed-model
python prguard.py --demo --ai
```

With `--ai`, added code is sent to the configured endpoint. Use a provider approved for that code. The GitHub workflow leaves AI off by default. Each run sends up to five files, 60 added lines per file and 300 characters per line. The model receives no surrounding context. Responses must be JSON with a findings array containing line, issue, fix and test. The reviewer discards locations outside the submitted lines and keeps local results on model errors. Inspect the notes and model call count in the report.

## Design and limitations

1. Git identifies added lines relative to the merge base. Renamed files can appear as full additions.
2. Python's AST parser checks shared collection defaults, bare exception handlers, identity comparisons with literals, literal zero divisors and assigned or returned sort calls. Syntax errors are reported at the parser location.
3. Optional model suggestions are merged with the local report and rendered as Markdown or JSON.

Checks do not resolve types or run submitted code. A custom sort method may return a value. Deleted-only changes, non-Python files and many multiline edits can be missed. Test suggestions require human implementation. The model adapter is tested with a simulated response.
