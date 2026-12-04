# Ontology & Design Guide (`v0.1`)

This document describes the conceptual ontology behind `aeco-tool-schema`, why it is layered the way it is, and how it aligns with established metadata and semantic-web standards.

---

## 1. Design Principles

1. **Reuse before inventing:** The universal software envelope maps directly onto [Schema.org](https://schema.org/SoftwareApplication), [CodeMeta](https://codemeta.github.io/), and [SPDX](https://spdx.org/licenses/) via JSON-LD (`schemas/context.v0.1.jsonld`).
2. **Plain JSON first, Linked Data for free:** Authors write and validate standard JSON (Draft 2020-12); adding `"@context"` makes every record valid JSON-LD without requiring RDF/Turtle tooling.
3. **Progressive enrichment:** Only `id`, `name`, `summary`, and `links` are required. Deep fields (`system`, `requirements`, `features`, `io`, `domain`) are optional so human-maintained lists remain low-friction while supporting rich automated querying.
4. **Domain modularity:** Layers 1–3 and Layer 5 are domain-agnostic. AECO-specific semantics live inside `domain.aeco`, making it straightforward to add other domain namespaces (e.g. `domain.gis`, `domain.robotics`) without altering the core envelope.

---

## 2. The Five Layers

| Layer | Schema Section(s) | Responsibility | External Standards Aligned |
| --- | --- | --- | --- |
| **1. Universal Envelope** | `id`, `name`, `summary`, `links`, `licensing` | Identity, links, package registries, SPDX licensing | Schema.org (`SoftwareApplication`, `SoftwareSourceCode`), CodeMeta, SPDX |
| **2. System & Requirements** | `system`, `requirements` | Form factor, deployment, architecture notes, interfaces, host extensions (`extends`), OS, runtimes, hardware | Schema.org (`operatingSystem`, `softwareRequirements`), AppStream, Backstage |
| **3. Capabilities & I/O Graph** | `features`, `io` | Controlled capability IDs and explicit directional format support (`reads`, `writes`, `validates`) | EDAM (operations/formats), OntoSoft, SWO |
| **4. Domain Extension** | `domain.aeco` | AECO category, disciplines, ISO 19650-aligned lifecycle stages, BIM dimensions, OpenBIM standards | ISO 19650, buildingSMART (IFC, BCF, IDS, bSDD) |
| **5. Provenance** | `provenance` | Maintenance status, last verification date, enrichment source | CodeMeta (`developmentStatus`) |

---

## 3. Core Entities & Semantic Relations

Every profile describes a `SoftwareTool` node and its typed edges to surrounding concepts:

| Relation | JSON Path | Meaning | Example |
| --- | --- | --- | --- |
| `providesCapability` | `features.capabilities[]` | Normalized task/operation the tool performs | `ifcopenshell → geometry-kernel` |
| `readsFormat` | `io.reads[]` | Data format or protocol consumed as input | `ifcopenshell → IFC4.3` |
| `writesFormat` | `io.writes[]` | Data format exported or authored as output | `ifcopenshell → glTF` |
| `validatesFormat` | `io.validates[]` | Format or rule schema checked for conformance | `ifcopenshell → IDS` |
| `extendsHost` | `system.extends[]` | Host software platform extended by a plugin/add-in (with version constraint) | `pyrevit → Autodesk Revit (>=2019)` |
| `integratesWith` | `system.integrates_with[]` | Peer tools, CDEs, or bridges | `ifcopenshell → Blender` |
| `exposesInterface` | `system.interfaces[]` | Human or programmatic interface surface | `python-api`, `cli`, `mcp` |
| `targetDiscipline` | `domain.aeco.disciplines[]` | AECO discipline served | `architecture`, `structural`, `mep` |
| `lifecycleStage` | `domain.aeco.lifecycle_stages[]` | Built-asset lifecycle phase | `detailed-design`, `construction`, `operations` |

---

## 4. Controlled Vocabularies vs. Open Strings

Fields fall into two intentional tiers:

- **Strict schema enums** (`form_factor`, `deployment`, `interfaces`, `pricing_model`, `os`, `domain.aeco.disciplines`, `domain.aeco.lifecycle_stages`, `domain.aeco.bim_dimensions`): small, stable sets enforced directly in `schemas/tool.v0.1.schema.json`.
- **Extensible controlled vocabularies** (`features.capabilities`, `io.reads`/`writes`/`validates`): defined in `vocabularies/v0.1.json`. Standard validation allows custom values with a warning; CI and reference examples run `--strict-vocab` so new terms go through a lightweight PR review to prevent synonyms (e.g. `ifc-4.3` vs `IFC4.3`).

---

## 5. How the Awesome AECO Ecosystem Uses This Spec

1. **Tool authors** optionally commit `.aeco-tool.json` in their repository.
2. **`Awesome-AECO`** maintains curated/bootstrapped profiles in `data/profiles/<id>.json`. `scripts/build_catalog.py` merges local profiles and harvested upstream `.aeco-tool.json` manifests into `data/catalog.json` (`schema_version: 3`).
3. **`awesome-aeco-mcp`** reads `catalog.json` and exposes structured filters (`form_factor`, `capability`, `reads_format`, `writes_format`, `os`, `extends_host`, `discipline`, `lifecycle_stage`) in `search_tools`, plus renders the profile in `get_tool`.
4. **`awesome-aeco.github.io`** publishes `catalog.json` and powers web discovery and per-tool pages.
