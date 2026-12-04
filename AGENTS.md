# Agent instructions — aeco-tool-schema

Guidance for AI coding agents (Claude Code, Codex, Copilot, Cursor, Gemini, etc.) working on the **AECO Tool Schema** repository: the open JSON Schema, JSON-LD `@context`, and controlled vocabularies for describing AECO software tools.

## Related repositories

| Repo | Role |
| --- | --- |
| **this repo** (`awesome-aeco/aeco-tool-schema`) | Schema (`schemas/tool.v0.1.schema.json`), JSON-LD `@context` (`schemas/context.v0.1.jsonld`), controlled vocabularies (`vocabularies/v0.1.json`), reference examples (`examples/`), and validator (`scripts/validate.py`) |
| [`awesome-aeco/Awesome-AECO`](https://github.com/awesome-aeco/Awesome-AECO) | Curated list (`readme.md`), local tool profiles (`data/profiles/<id>.json`), `scripts/build_catalog.py` (merges local + upstream `.aeco-tool.json` into `data/catalog.json` v3), and `scripts/bootstrap_profiles.py` |
| [`awesome-aeco/awesome-aeco-mcp`](https://github.com/awesome-aeco/awesome-aeco-mcp) | MCP server (`https://mcp.awesome-aeco.org/mcp` and npm `awesome-aeco-mcp`); exposes structured profile filters in `search_tools` and renders profiles in `get_tool` |
| [`awesome-aeco/awesome-aeco.github.io`](https://github.com/awesome-aeco/awesome-aeco.github.io) | Website (`https://awesome-aeco.org/`); publishes `catalog.json` and tool pages |

Locally these repositories sit side by side under one folder (`../Awesome-AECO`, `../awesome-aeco-mcp`, `../awesome-aeco.github.io`).

## Layout

| Path | Purpose |
| --- | --- |
| `schemas/tool.v0.1.schema.json` | JSON Schema (Draft 2020-12) for a single `SoftwareToolProfile` |
| `schemas/context.v0.1.jsonld` | JSON-LD `@context` mapping fields onto `schema.org`, `CodeMeta`, `SPDX`, and `aeco:` |
| `vocabularies/v0.1.json` | Machine-readable controlled vocabularies (`form_factor`, `deployment`, `interfaces`, `capabilities`, `formats`, `os`, `aeco.*`) |
| `examples/*.json` | Validated reference profiles (must pass `--strict-vocab`) |
| `scripts/validate.py` | Zero-dependency validator (uses `jsonschema` when installed, with a built-in Draft 2020-12 subset fallback) |
| `docs/ontology.md` | Conceptual ontology, layering rationale, and external standard mappings |
| `llms.txt` | AI-agent index for the specification |
| `CONTRIBUTING.md` | Rules for adding vocabulary terms, examples, and schema revisions |

## Versioning & schema rules

- **Keep enums in sync:** Any enum change in `schemas/tool.v0.1.schema.json` must match `vocabularies/v0.1.json` (and vice versa).
- **Keep `@context` in sync:** Any new property added to the schema must have a corresponding term mapping in `schemas/context.v0.1.jsonld` if it carries semantic meaning.
- **Additive vs. breaking changes:**
  - Adding optional properties or new controlled vocabulary values is backward-compatible within `v0.1`.
  - Removing/renaming fields or tightening required fields requires a new versioned file (`v0.2`) rather than mutating `v0.1` in place.
- **Minimal required core:** Only `id`, `name`, `summary`, and `links` are required so lightweight submissions and upstream `.aeco-tool.json` manifests stay low-friction.
- **Neutral voice:** Summaries and highlights in `examples/` describe what the tool does, not marketing superlatives.

## Checks to run

```bash
# Validate all reference examples strictly against schema + vocabularies
python3 scripts/validate.py --strict-vocab examples/

# When Awesome-AECO is checked out as a sibling, validate its profiles too
python3 scripts/validate.py --strict-vocab ../Awesome-AECO/data/profiles/

# Verify schema, context, and vocabulary files parse cleanly as JSON
python3 -c "import json, glob; [json.load(open(p)) for p in glob.glob('schemas/*') + glob.glob('vocabularies/*.json')]"
```

## Rules

- **No AI attribution.** Never add AI attribution to commit messages, pull request titles or bodies: no `Co-Authored-By` lines naming an AI, no "Generated with ..." lines, and no other mention of AI tools as author or co-author. `.githooks/commit-msg` rejects such commits.
- **Never commit, push, or open a PR unless asked.**
- Keep `scripts/validate.py` runnable with Python 3.9+ standard library alone (`jsonschema` is optional, never mandatory).
