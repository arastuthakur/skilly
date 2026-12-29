# Skilly

<p align="center">
  <img src="https://raw.githubusercontent.com/arastuthakur/skilly/main/assets/logo.png" alt="Skilly Logo" width="600"/>
</p>

<p align="center">
  <strong>Autonomous, 100% LLM-Free Codebase Capability Analyzer & Interactive Knowledge Graph Synthesizer</strong>
</p>

<p align="center">
  <a href="https://pypi.org/project/skilly-ai/"><img src="https://img.shields.io/badge/PyPI-v2.1.0-0284c7?style=flat-square&logo=pypi&logoColor=white" alt="PyPI Package"/></a>
  <a href="https://www.npmjs.com/package/skilly-ai"><img src="https://img.shields.io/badge/npm-v2.1.0-cb3837?style=flat-square&logo=npm&logoColor=white" alt="npm Package"/></a>
  <a href="https://pypi.org/project/skilly-ai/"><img src="https://img.shields.io/badge/Python-≥3.9-10b981?style=flat-square&logo=python&logoColor=white" alt="Python Versions"/></a>
  <a href="https://github.com/arastuthakur/skilly"><img src="https://img.shields.io/badge/Release-v2.1.0-blue?style=flat-square" alt="Release v2.1.0"/></a>
  <a href="https://github.com/arastuthakur/skilly/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=flat-square" alt="License"/></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Zero--LLM-100%25%20Deterministic-10b981?style=flat-square" alt="Zero LLM"/>
  <img src="https://img.shields.io/badge/Air--Gapped-Offline%20Privacy-38bdf8?style=flat-square" alt="Air Gapped"/>
  <img src="https://img.shields.io/badge/Architecture%20Grade-A%2B%20to%20D-a855f7?style=flat-square" alt="Architecture Grade"/>
  <img src="https://img.shields.io/badge/Languages-50%2B%20Polyglot-f59e0b?style=flat-square" alt="Polyglot"/>
  <img src="https://img.shields.io/badge/Database-Zero%20Dependency-ec4899?style=flat-square" alt="Zero DB"/>
</p>

---

## Overview

Modern codebases are vast, interconnected graphs of routes, models, services, scripts, and dependencies. For software engineers onboarding onto unfamiliar repositories—and for AI coding agents (Claude, Copilot, Cursor, Antigravity, Codex, Windsurf, Cline) operating on large file trees—understanding the full capability surface of a project is slow, token-expensive, and prone to hallucination.

**Skilly** solves this problem deterministically. It is a zero-LLM, high-throughput static analysis engine that parses any codebase, constructs a symbol-resolved in-memory knowledge graph, detects architectural circularities, evaluates codebase modularity, and synthesizes five production-grade artifacts:

1. **`skills.md`**: An exhaustive, agent-readable capability catalog detailing runnable commands, CLI entry points, REST/GraphQL endpoints, domain services, schemas, and configuration variables.
2. **`skills.json`**: A structured, schema-versioned (`2.0.0`) JSON capability manifest for CI pipelines, MCP tools, and programmatic agent consumption.
3. **`knowledge_graph.html`**: A standalone 4K interactive physics canvas visualizer featuring real-time neon particle streams, cycle highlighting, cluster isolation, PageRank heatmaps, convex cluster hulls, keyboard shortcuts, and high-resolution PNG export.
4. **`knowledge_graph.json`**: Cytoscape- and D3-compatible node-link dataset with PageRank, betweenness centrality, coupling metrics, and cluster mappings.
5. **`knowledge_graph.md`**: Architectural breakdown containing Mermaid diagrams, PageRank & betweenness hub rankings, orphan file diagnostics, and circular dependency reports.

Skilly also autonomously injects codebase capabilities directly into leading AI coding assistants (`CLAUDE.md`, `.cursorrules`, `.github/copilot-instructions.md`, `AGENTS.md`, `CODEX.md`, `.windsurfrules`, `.clinerules`) using safe, idempotent marker blocks.

---

## What's New in v2.1.0

- **Zero-Dependency Live MCP Server (`--mcp`)**: Run `skilly . --mcp` (or `npx skilly-ai . --mcp`) to expose 6 live JSON-RPC 2.0 tools (`get_project_summary`, `search_skills`, `get_symbol_impact`, `find_dependency_path`, `get_circular_dependencies`, `refresh_analysis`) directly to Claude Code, Cursor, Antigravity, Windsurf, and Cline.
- **Transitive Blast Radius & Path Tracing (`--impact`, `--path`, `--query`)**: Instantly compute all upstream callers/importers impacted by changing a file or symbol (`skilly . --impact <symbol>`), trace shortest dependency paths (`skilly . --path <src> <dst>`), or search skills (`skilly . --query <term>`).
- **Complexity Hotspots & Untested Module Detection**: Computes McCabe cyclomatic complexity per function, ranks architectural risk hotspots (`complexity x centrality`), and maps test imports to highlight untested source modules.
- **SARIF v2.1.0 Code Scanning Export (`--sarif`)**: Emit OASIS SARIF 2.1.0 reports (`skilly . --sarif report.sarif`) for circular dependencies, complexity hotspots, orphan files, and untested modules.
- **Deeper Framework & Spec Parsing**: Resolves FastAPI `APIRouter(prefix=...)` routes, NestJS `@Controller` / `@Get`/`@Post` decorators, CommonJS `exports.*`, OpenAPI/Swagger endpoints (`openapi.json`/`openapi.yaml`), and `docker-compose.yml` services.
- **Visualizer v2.1**: Adds a **Blast Radius** isolation button and transitive upstream impact count inside the node inspector.

### Previous Highlights (v2.0.0)

- **Noise-Free Cross-File Symbol Resolution**: Resolves Python/JS call sites and inheritance links directly to defined project symbols while eliminating builtin/stdlib call noise (`len`, `append`, `str`, etc.) from PageRank hubs.
- **True Incremental SHA-256 Caching**: Per-file content hashing skips unchanged files across runs and automatically invalidates on file edits or cache schema updates.
- **Machine-Readable `skills.json` Manifest**: Emits a structured `skills.json` capability catalog alongside `skills.md`.
- **Deep Graph Intelligence**: Computes Betweenness Centrality bottlenecks, graph coupling metrics (`density`, `avg_fan_in`, `avg_fan_out`), orphan file detection, and honors `custom_clusters` prefix mappings.
- **Live Watch & Architectural Diff Modes**: `--watch` auto-regenerates artifacts on source edits; `--diff <baseline.json>` computes added/removed skills, node/edge deltas, and health score changes.
- **Zero-Config & `pyproject.toml` Support**: `--init` scaffolds `.skilly.json`, and `SkillyConfig.load()` natively reads `[tool.skilly]` from `pyproject.toml`.
- **Visualizer v2.0**: Adds health grade & acyclic status HUD badges, circular dependency edge highlighting, cluster filter dropdown, and keyboard shortcuts (`/`, `H`, `P`, `C`, `R`, `Esc`).

---

## Quickstart

### Installation

```bash
# Install via pip (recommended):
pip install skilly-ai

# Or run via Node / NPX:
npx skilly .

# Or run zero-install via Docker:
docker run --rm -v $(pwd):/project ghcr.io/arastuthakur/skilly /project
```

### Basic Usage

```bash
# Analyze current workspace and generate all artifacts:
skilly .

# Analyze a specific repository directory:
skilly /path/to/repository

# Serve interactive knowledge graph in browser:
skilly . --serve --port 8080

# Output artifacts to custom documentation folder:
skilly . -o ./docs

# Run selective extraction:
skilly . --skills-only     # Generates only skills.md
skilly . --graph-only      # Generates only knowledge_graph.*
```


## Real-World Multi-Project Verification

Skilly has been tested and verified across large open-source repositories:

| Metric | encode/starlette | expressjs/express | pallets/flask | Skilly (Self-Analysis) |
| :--- | :--- | :--- | :--- | :--- |
| **Repository Type** | Python ASGI Framework | Node.js Web Framework | Python WSGI Framework | Autonomous Agent Cataloger |
| **Files Scanned** | 151 files | 217 files | 185 files | 42 files |
| **Lines of Code** | 41,120 LOC | 37,992 LOC | 24,100 LOC | 8,420 LOC |
| **Analysis Duration** | **1.8s** | **0.8s** | **0.6s** | **0.3s** |
| **Total Skills Cataloged** | 287 skills | 104 skills | 89 skills | 55 skills |
| **Knowledge Graph Nodes** | 2,251 nodes | 345 nodes | 420 nodes | 432 nodes |
| **Knowledge Graph Edges** | 7,951 relations | 583 relations | 1,120 relations | 1,290 relations |
| **Architecture Health** | **A+ (95/100)** | **A+ (100/100)** | **A+ (100/100)** | **A+ (100/100)** |
| **Circular Module Cycles** | **0 (Acyclic)** | **0 (Acyclic)** | **0 (Acyclic)** | **0 (Acyclic)** |
| **False-Positive Frameworks** | **0** | **0** | **0** | **0** |

---

## Architecture & Pipeline

Skilly operates as a pipelined static analysis engine:

```mermaid
graph TD
    A["Workspace / Target Directory"] --> B["Discovery & File Size Guard"]
    B --> C1["Python AST Extractor"]
    B --> C2["JS / TS AST Extractor"]
    B --> C3["Manifest & CI Workflow Extractor"]
    B --> C4["Agent Skills Extractor (SKILL.md)"]
    B --> C5["Universal Polyglot Engine (50+ Languages)"]
    
    C1 --> D["Incremental SHA-256 Analysis Cache"]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    
    D --> E["Knowledge Graph Engine (NetworkX DiGraph)"]
    E --> F1["Tarjan SCC Algorithm (Circular Module Detection)"]
    E --> F2["PageRank Algorithm (Architectural Hubs)"]
    E --> F3["Hierarchical & Louvain Community Clustering"]
    E --> F4["Architecture Health Evaluation (A+ to D Grade)"]
    
    F1 & F2 & F3 & F4 --> G1["skills.md (Capability Catalog)"]
    F1 & F2 & F3 & F4 --> G2["knowledge_graph.html (4K Physics Visualizer)"]
    F1 & F2 & F3 & F4 --> G3["knowledge_graph.json (Cytoscape/D3 Export)"]
    F1 & F2 & F3 & F4 --> G4["knowledge_graph.md (Mermaid Architectural Report)"]
    F1 & F2 & F3 & F4 --> G5["AI Assistant Context Injectors (7+ Ecosystems)"]
```

### Key Technical Capabilities

- **Python AST Engine**: Parses Python Abstract Syntax Trees using Python's native `ast` module. Resolves directory packages (`a/b.py`, `a/b/__init__.py`), multi-tier relative imports (`from ..sub import helper`), FastAPI/Flask route decorators, Pydantic schemas, and Click/Typer CLI commands.
- **JavaScript & TypeScript Engine**: Parses ECMAScript modules, CommonJS `require()`, dynamic imports, and TS path aliases (`@/`, `~/`). Resolves internal file imports across `.ts`, `.tsx`, `.js`, `.jsx`, and `index.*` entry points. Detects Express/Fastify/Koa routes and Next.js App Router handlers.
- **Agent Skills Engine (`SKILL.md`)**: Bridges modern agent specifications directly into codebase topology. Parses YAML frontmatter (`name`, `description`, `license`) and extracts executable command snippets from `.agents/skills/*/SKILL.md` and `skills/*/SKILL.md` files (such as those installed via `npx skills add <package>`).
- **CI Workflows & Script Parser**: Scans `.github/workflows/*.yml` to map continuous integration workflows and their executable test/build commands. Scans `scripts/` and `bin/` directories for standalone utility scripts (`.sh`, `.py`, `.js`, `.bash`, `.ps1`).
- **Scalable Cycle Detection**: Implements Tarjan's Strongly Connected Components (SCC) algorithm restricted to module and file nodes, achieving $O(V + E)$ cycle detection that avoids intra-file false positives and exponential path explosion.

---

## Synthesized Artifacts

### 1. Capability Catalog (`skills.md`)

A comprehensive Markdown document structured for AI coding agents and human developers:

- **Repository Capabilities Overview**: High-level metrics, health grade, file counts, and cataloged skills count.
- **Runnable Commands & CLI Workflows**: Executable commands from `package.json`, `Makefile`, `Dockerfile`, CI workflows, project scripts, and CLI entry points.
- **API Endpoints & Routes**: HTTP methods, endpoint paths, handler symbols, parameter lists, and ready-to-run `curl` templates.
- **Domain Services & Controllers**: Key domain classes, interfaces, and methods.
- **Data Models & Schemas**: Pydantic models, TypeScript interfaces, and structs.
- **Environment & Configuration**: Documented environment variables with default values and locations.
- **Architectural Hubs**: Top PageRank-central components that form the architectural core of the project.

### 2. Standalone 4K Physics Visualizer (`knowledge_graph.html`)

A zero-dependency interactive HTML canvas visualizer that opens directly in any browser without requiring an active HTTP server:

- **Neon Particle Streams**: Flowing energy pulses traveling along directed dependency edges to indicate information and dependency flow.
- **Sub-Graph Isolation**: Click any node to instantly isolate its 1-hop or 2-hop dependency neighborhood while dimming unrelated components.
- **Convex Cluster Hulls**: Chromatic glowing boundaries grouping related architectural domains together.
- **PageRank Centrality Heatmap**: Instant toggle between Categorical Type coloring and PageRank Centrality Heatmap (cyan -> amber -> neon rose) to expose architectural bottlenecks.
- **Integrated Minimap Radar**: Live navigational overview with real-time camera viewport tracking.
- **4K PNG Snapshot Export**: One-click rasterization of the canvas at full display resolution with dark-mode contrast.
- **Synthesizer Haptics**: Subtle Web Audio synthesizer chimes providing interactive auditory feedback on node hover and selection.

### 3. Machine-Readable Knowledge Graph (`knowledge_graph.json`)

Cytoscape- and D3-compatible node-link JSON export:

```json
{
  "summary": {
    "name": "project",
    "total_files": 119,
    "total_lines": 35257,
    "total_skills": 83,
    "total_nodes": 490,
    "total_edges": 1321
  },
  "nodes": [
    {
      "id": "file:skilly_core/analyzer.py",
      "label": "analyzer.py",
      "type": "file",
      "file_path": "skilly_core/analyzer.py"
    }
  ],
  "edges": [
    {
      "source": "file:skilly_core/analyzer.py",
      "target": "file:skilly_core/graph_engine.py",
      "type": "imports"
    }
  ],
  "clusters": { "skilly_core": [...] },
  "hubs": [...],
  "circular_dependencies": [...]
}
```

### 4. Architectural Report (`knowledge_graph.md`)

A GitHub-flavored markdown report featuring Mermaid diagrams, hub rankings, cluster topologies, and circular dependency lists.

---

## Autonomous AI Assistant Context Injection

When Skilly executes, it autonomously injects repository context, runnable skills, and architectural topology into the configuration files of leading AI coding environments:

| AI Coding Assistant | Configuration Target | Directives Provided |
| :--- | :--- | :--- |
| **Claude & Claude Code** | `CLAUDE.md` | Primary instruction manual for Claude Code CLI and Anthropic projects |
| **GitHub Copilot** | `.github/copilot-instructions.md` | Contextual instruction file read by Copilot Chat & Copilot Agent mode |
| **Cursor IDE** | `.cursorrules` & `.cursor/rules/skilly.mdc` | Global repository rules and MDC file-pattern rules |
| **Google Antigravity** | `AGENTS.md`, `GEMINI.md`, & `.agents/rules/skilly.md` | Global agent directives and workspace rules |
| **OpenAI Codex & ChatGPT** | `CODEX.md` | System context prompt and capability manual |
| **Windsurf (Codeium)** | `.windsurfrules` | Cascade agent rules linking to commands and data models |
| **Cline & Roo Code** | `.clinerules` | Autonomous task rules guiding Cline through project APIs |

### Non-Destructive Marker Protocol

Skilly encapsulates its injected guidance within safe marker comments:

```markdown
<!-- SKILLY_INJECTION_START -->
# AI Assistant Context & Project Capabilities (Synthesized by Skilly)
...
<!-- SKILLY_INJECTION_END -->
```

If your configuration files already contain custom user instructions, Skilly preserves them in their entirety and non-destructively updates only the demarcated Skilly block.

```bash
# Target only specific assistants:
skilly . --ai-targets=claude,cursor,antigravity

# Disable AI injection entirely:
skilly . --no-inject-ai
```

---

## Architecture Health & CI/CD Quality Gates

Skilly computes a holistic structural health score for your codebase:

$$\text{Health Score} = 100 - (\text{Cycle Penalty}) + (\text{Doc Coverage Bonus}) + (\text{Modularity Ratio})$$

- **Circular Reference Detection**: Identifies circular module dependencies (`A -> B -> C -> A`) using Tarjan's Strongly Connected Components algorithm.
- **Documentation Density**: Measures docstring coverage across public functions and classes.
- **Modularity Ratio**: Quantifies inter-cluster vs. intra-cluster coupling.
- **Letter Grade**: Awards a clear letter grade (`A+`, `A`, `B`, `C`, `D`).

### CI/CD Quality Gates

Use Skilly in CI pipelines to prevent architectural regressions and block PRs that introduce circular references:

```bash
# Block build if circular dependencies exist (exits with code 2):
skilly . --fail-on-cycles

# Block build if architecture health falls below required grade:
skilly . --fail-on-grade=A

# Block build if docstring coverage falls below 60%:
skilly . --fail-on-doc-coverage=60

# Compare current architecture against a previous baseline:
skilly . --diff ./skills.json --json-summary

# Watch workspace and regenerate artifacts live on edits:
skilly . --watch
```

---

## Configuration Reference (`.skilly.json`)

Skilly works out of the box with zero configuration. You can optionally customize behavior using a `.skilly.json` file in your repository root:

```json
{
  "max_file_size_kb": 500,
  "respect_gitignore": true,
  "ignore_patterns": ["dist", "build", "coverage", ".next"],
  "use_cache": true,
  "cache_dir": ".skilly_cache",
  "parallel": true,
  "max_workers": 8,
  "fail_on_grade": null,
  "fail_on_cycles": false,
  "custom_clusters": {
    "src/api": "API Layer",
    "src/services": "Business Logic",
    "src/models": "Data Layer"
  },
  "inject_ai": true,
  "ai_targets": ["all"]
}
```

---

## CLI Command Reference

```
Usage: skilly [OPTIONS] [TARGET_DIR]

  Convert any codebase into skills.md and an interactive knowledge graph without LLMs.

Arguments:
  TARGET_DIR                          Directory to analyze [default: .]

Options:
  -o, --output, --output-dir DIR      Directory to write generated artifacts [default: TARGET_DIR]
  --skills-only                       Generate only skills.md and skills.json
  --graph-only                        Generate only knowledge graph artifacts
  --serve                             Start an HTTP server to view knowledge_graph.html
  --port INTEGER                      Port to serve the interactive visualizer on [default: 8765]
  --watch                             Watch target directory for changes and regenerate artifacts
  --diff PATH                         Compare current analysis against baseline skills.json / knowledge_graph.json
  --init                              Initialize a starter .skilly.json configuration file
  --mcp                               Start a zero-dependency stdio MCP server for AI coding agents
  --impact TARGET                     Compute direct dependents and transitive blast radius for a symbol/file
  --query TEXT                        Search extracted skills and capabilities by keyword
  --path SOURCE TARGET                Trace shortest dependency path between two symbols or files
  --sarif PATH                        Write a SARIF v2.1.0 diagnostics report to the specified file path
  -c, --config PATH                   Path to .skilly.json, .skilly.yaml, or pyproject.toml
  --fail-on-grade [A+|A|B|C|D]        Fail with exit code 2 if architecture health is below grade
  --fail-on-cycles                    Fail with exit code 2 if circular dependencies are detected
  --fail-on-doc-coverage FLOAT        Fail with exit code 2 if doc coverage % is below threshold
  --json-summary                      Output analysis summary as JSON to stdout
  --inject-ai / --no-inject-ai        Enable or disable autonomous AI assistant context injection
  --ai-targets TEXT                   Comma-separated AI assistants to target (default: all)
  --workers INTEGER                   Number of worker threads for parallel file analysis
  --no-cache                          Disable incremental file analysis cache
  -q, --quiet                         Suppress banner and info messages
  --verbose                           Show extended diagnostics (coupling metrics, orphan files)
  -v, --version                       Show version and exit
  -h, --help                          Show this help message and exit
```

---

## Polyglot Language Coverage

Skilly analyzes over 50 programming languages, schemas, manifests, and build configurations:

| Category | Supported Languages & Formats |
| :--- | :--- |
| **Systems & Native** | C, C++, Rust, Go, Zig, Nim, D, Assembly |
| **Managed & Enterprise** | Java, Kotlin, Scala, C#, F#, Swift, Dart (Flutter) |
| **Web & Scripting** | Python, JavaScript, TypeScript, Ruby, PHP, Lua, Julia, Shell (Bash/Zsh), PowerShell |
| **Functional** | Elixir, Erlang, Clojure, Haskell, OCaml, R |
| **Schemas & Contracts** | Solidity, SQL, GraphQL, Protocol Buffers (Protobuf), Prisma |
| **Agent Specifications** | `SKILL.md` (Vercel Agent Skills, Antigravity, Claude, Cursor, OpenAI Codex) |
| **Manifests & Builds** | `package.json`, `pyproject.toml`, `setup.py`, `requirements.txt`, `Makefile`, `Cargo.toml`, `go.mod`, `pom.xml`, `build.gradle`, `Gemfile`, `composer.json`, `CMakeLists.txt`, `pubspec.yaml`, `Package.swift`, `mix.exs`, `Dockerfile`, `.env.example`, `.github/workflows/*.yml` |

---

## Verification & Stress Testing

Skilly includes an automated test suite and high-load stress testing benchmark:

```bash
# Run complete test suite:
python -m pytest tests/ -v

# Run high-volume stress test (500+ modules, deep hierarchy):
python scripts/stress_test.py
```

```
============================= 39 passed in 9.83s ==============================
```

---

## Contributing & Community

Contributions to **Skilly** are welcome from developers across the community. Whether proposing performance optimizations, new polyglot language extractors, or enhanced AI assistant integrations:

1. Fork the repository on [GitHub](https://github.com/arastuthakur/skilly).
2. Create a feature branch (`git checkout -b feature/my-enhancement`).
3. Commit your changes with clear, descriptive commit messages.
4. Run the automated test suite (`python -m pytest tests/ -v`).
5. Open a Pull Request on GitHub.

### Ecosystem Links
- **PyPI Package**: [https://pypi.org/project/skilly-ai/](https://pypi.org/project/skilly-ai/)
- **npm Package**: [https://www.npmjs.com/package/skilly-ai](https://www.npmjs.com/package/skilly-ai)
- **GitHub Repository**: [https://github.com/arastuthakur/skilly](https://github.com/arastuthakur/skilly)
- **Issue Tracker**: [https://github.com/arastuthakur/skilly/issues](https://github.com/arastuthakur/skilly/issues)

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
