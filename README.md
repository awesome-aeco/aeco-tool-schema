# AECO Tool Schema (`v0.1`)

An open, layered **JSON Schema (Draft 2020-12)** and **JSON-LD** specification for encoding, cataloging, and structuring software tools—covering general metadata, features & capabilities, system descriptions, runtime requirements, directional I/O interoperability, and AECO domain semantics.

Part of the [Awesome AECO](https://awesome-aeco.org/) ecosystem.

---

## Why This Exists

General software standards (Schema.org, CodeMeta, DOAP) capture basic metadata well, but leave features, system requirements, host-plugin relationships, and directional file-format interoperability as unstructured text. In AECO, standards like IFC, BCF, IDS, and bSDD describe *buildings and data*, not the *software tools* that process them.

`aeco-tool-schema` bridges that gap by layering structured **system**, **requirements**, **capability**, **I/O**, and **AECO domain** vocabularies directly on top of Schema.org, CodeMeta, and SPDX.

---

## Repository Contents

| Path | Description |
| --- | --- |
| [`schemas/tool.v0.1.schema.json`](schemas/tool.v0.1.schema.json) | Draft 2020-12 JSON Schema for a `SoftwareToolProfile` |
| [`schemas/context.v0.1.jsonld`](schemas/context.v0.1.jsonld) | JSON-LD `@context` mapping fields to `schema.org`, `CodeMeta`, `SPDX`, and `aeco:` |
| [`vocabularies/v0.1.json`](vocabularies/v0.1.json) | Machine-readable controlled vocabularies |
| [`examples/`](examples/) | Validated reference profiles ([`ifcopenshell.json`](examples/ifcopenshell.json), [`pyrevit.json`](examples/pyrevit.json), [`3d-house-planner.json`](examples/3d-house-planner.json)) |
| [`scripts/validate.py`](scripts/validate.py) | Zero-dependency Python 3.9+ validator (uses `jsonschema` when installed, with a built-in fallback) |
| [`docs/ontology.md`](docs/ontology.md) | Layered ontology, entity-relationship model, and standard mappings |
| [`AGENTS.md`](AGENTS.md) | Instructions and checklists for AI coding agents (`CLAUDE.md` and `GEMINI.md` reference it) |
| [`llms.txt`](llms.txt) | AI-agent index for the specification |

---

## Top-Level Structure

Only **`id`**, **`name`**, **`summary`**, and **`links`** are required. All enrichment blocks are optional:

| Block | Captures |
| --- | --- |
| `links` | Homepage, repository, documentation, and package registries (`pypi`, `npm`, `nuget`, `crates`, `conda`, `docker`, `food4rhino`, `autodesk-appstore`, `blender-extensions`) |
| `licensing` | Exact SPDX ID, label, licence URL, `pricing_model`, `osi_approved`, non-OSI notes, and source |
| `system` | `form_factor`, `deployment`, `architecture_notes`, `programming_languages`, `interfaces`, host `extends` (`host` + `versions`), and `integrates_with` |
| `requirements` | `os`, `runtimes`, `hardware` (`gpu_required`, `min_ram_gb`, `notes`), and `external_dependencies` |
| `features` | Normalized `capabilities` IDs (from `vocabularies/v0.1.json`) and factual `highlights` |
| `io` | Directional format support: `reads`, `writes`, and `validates` |
| `domain.aeco` | `category`, `disciplines`, ISO 19650-aligned `lifecycle_stages`, `bim_dimensions`, and `openbim_standards` |
| `provenance` | `status`, `last_verified` (`YYYY-MM-DD`), and `enrichment_source` |

See [`docs/ontology.md`](docs/ontology.md) for the full entity-relationship model and JSON-LD mappings.

---

## Quick Start

### 1. For Tool Authors (`.aeco-tool.json`)
Commit a `.aeco-tool.json` manifest at the root of your repository (or sub-project folder):

```json
{
  "$schema": "https://awesome-aeco.org/schemas/tool/v0.1.json",
  "@context": "https://awesome-aeco.org/schemas/context/v0.1.jsonld",
  "schema_version": "0.1",
  "id": "my-aeco-tool",
  "name": "My AECO Tool",
  "summary": "One or two factual sentences describing what the tool does.",
  "links": {
    "repository": "https://github.com/org/my-aeco-tool"
  },
  "system": {
    "form_factor": ["library", "cli"],
    "programming_languages": ["Python"],
    "interfaces": ["python-api", "cli"]
  },
  "io": {
    "reads": ["IFC4", "IFC4.3"],
    "writes": ["glTF"]
  }
}
```

### 2. Validate Profiles Locally

```bash
# Validate reference examples strictly against schema + vocabularies
python3 scripts/validate.py --strict-vocab examples/

# Validate a custom manifest or directory of profiles
python3 scripts/validate.py path/to/.aeco-tool.json
python3 scripts/validate.py --strict-vocab ../Awesome-AECO/data/profiles/
```

---

## Awesome AECO Ecosystem

| Repository | Role |
| --- | --- |
| [`awesome-aeco/aeco-tool-schema`](https://github.com/awesome-aeco/aeco-tool-schema) | **This repo** — JSON Schema, JSON-LD `@context`, controlled vocabularies, and validator |
| [`awesome-aeco/Awesome-AECO`](https://github.com/awesome-aeco/Awesome-AECO) | Curated list (`readme.md`), `data/profiles/`, `scripts/bootstrap_profiles.py`, and `scripts/build_catalog.py` (`catalog.json` v3) |
| [`awesome-aeco/awesome-aeco-mcp`](https://github.com/awesome-aeco/awesome-aeco-mcp) | MCP server exposing structured profile filters in `search_tools` and profile details in `get_tool` |
| [`awesome-aeco/awesome-aeco.github.io`](https://github.com/awesome-aeco/awesome-aeco.github.io) | Website (`https://awesome-aeco.org/`) publishing `catalog.json` and tool pages |

---

## License

[MIT](LICENSE)
