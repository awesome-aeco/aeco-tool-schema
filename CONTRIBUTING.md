# Contributing to AECO Tool Schema

Thank you for helping standardize how AECO software tools are described and discovered.

## What You Can Contribute

1. **New controlled vocabulary terms** (`vocabularies/v0.1.json` + matching enums in `schemas/tool.v0.1.schema.json`):
   - Propose terms that represent widely used formats, capabilities, interfaces, or host platforms rather than vendor-specific marketing labels.
   - Keep capability IDs lowercase kebab-case (e.g. `ids-validation`, `point-cloud-processing`).
   - Keep format IDs in their canonical capitalization (e.g. `IFC4.3`, `glTF`, `CityGML`, `gbXML`).
2. **Reference examples** (`examples/<id>.json`):
   - Add examples that exercise distinct tool archetypes (e.g. MCP servers, desktop CAD apps, Grasshopper plugins, CLI converters, datasets).
   - Keep summaries neutral and factual (no marketing superlatives).
3. **Schema revisions**:
   - Backward-compatible optional fields can be added to `v0.1`.
   - Breaking changes (renaming/removing fields or tightening required keys) must be proposed as a new version (`v0.2`).
4. **Self-declaring in your own tool repo**:
   - Commit a `.aeco-tool.json` file at the root of your repository (or project sub-folder) conforming to `schemas/tool.v0.1.schema.json`.
   - Validate it locally with `python3 scripts/validate.py --strict-vocab path/to/.aeco-tool.json`.

## Before Opening a Pull Request

Run the validator and JSON syntax checks:

```bash
python3 scripts/validate.py --strict-vocab examples/
python3 -c "import glob, json; [json.load(open(p, encoding='utf-8')) for p in glob.glob('schemas/*') + glob.glob('vocabularies/*.json')]"
```

Enable the commit-message hook once per clone:

```bash
git config core.hooksPath .githooks
```
