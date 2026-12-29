---
project: "skilly-ai"
total_skills: 72
languages: ['PowerShell', 'Shell', 'HTML', 'Python', 'JavaScript']
frameworks: ['Docker', 'Pytest']
generator: "skilly (deterministic LLM-free AST analyzer)"
---

# Project Skills & Capabilities: skilly-ai

> Auto-generated capability catalog extracted via static AST and manifest context.

## Repository Capabilities Overview

| Metric | Count / Detail |
| :--- | :--- |
| **Architecture Health Grade** | `A+` (100/100 - Grade A+ (100/100): Acyclic architecture with high integrity.) |
| **Primary Languages** | PowerShell (2 files), Shell (1 file), HTML (1 file), Python (36 files), JavaScript (1 file) |
| **Frameworks / Tooling** | Docker, Pytest |
| **Total Skills Cataloged** | `72` |
| **Knowledge Graph Entities** | `262 nodes, 831 edges` |
| **Runnable Commands & Workflows** | `12` |
| **API Endpoints** | `0` |
| **Domain Services & Models** | `57` |

## Table of Contents
- [1. Runnable Commands & CLI Workflows](#1-runnable-commands--cli-workflows)
- [2. API Endpoints & Routes](#2-api-endpoints--routes)
- [3. Domain Services & Key Controllers](#3-domain-services--key-controllers)
- [4. Data Models & Schemas](#4-data-models--schemas)
- [5. Core Exported Functions & Utilities](#5-core-exported-functions--utilities)
- [6. Environment & Configuration](#6-environment--configuration)
- [7. Architectural Hubs & Central Components](#7-architectural-hubs--central-components)

## 1. Runnable Commands & CLI Workflows

| Command / Skill | Type | Description | Location | Usage Example |
| :--- | :--- | :--- | :--- | :--- |
| **npm run start** | `CLI Command` | Run npm script 'start': `node ./bin/skilly-node.js` | `package.json:scripts.start` | `npm start` |
| **cli: skilly** | `CLI Command` | Executable binary 'skilly' -> bin/skilly-node.js | `package.json:bin.skilly` | `npx skilly` |
| **cli: skilly-ai** | `CLI Command` | Executable binary 'skilly-ai' -> bin/skilly-node.js | `package.json:bin.skilly-ai` | `npx skilly-ai` |
| **CLI: skilly** | `CLI Command` | Console script entry point: skilly_core.cli:main | `pyproject.toml:scripts.skilly` | `skilly --help` |
| **Script: skilly-node.js** | `CLI Command` | Executable project script at bin/skilly-node.js | `bin/skilly-node.js` | `node bin/skilly-node.js` |
| **Script: skilly.ps1** | `CLI Command` | Executable project script at bin/skilly.ps1 | `bin/skilly.ps1` | `./bin/skilly.ps1` |
| **Script: stress_test.py** | `CLI Command` | Executable project script at scripts/stress_test.py | `scripts/stress_test.py` | `python scripts/stress_test.py` |
| **docker compose up** | `Workflow` | Start containerized services (skilly) | `docker-compose.yml` | `docker compose up -d` |
| **docker build** | `Workflow` | Build Docker container image from Dockerfile | `Dockerfile` | `docker build -t app .` |
| **npm run test** | `Workflow` | Run npm script 'test': `python -m pytest tests/ -v` | `package.json:scripts.test` | `npm test` |
| **CI Workflow: Release to GitHub** | `Workflow` | GitHub Actions CI workflow defined in .github/workflows/release.yml | `.github/workflows/release.yml` | `gh workflow run release.yml` |
| **CI Workflow: Generate Project Skills & Knowledge Graph** | `Workflow` | GitHub Actions CI workflow defined in .github/workflows/skilly.yml | `.github/workflows/skilly.yml` | `gh workflow run skilly.yml` |

### Command Execution Cheat-Sheet
```bash
# Run npm script 'start': `node ./bin/skilly-node.js`
npm start

# Executable binary 'skilly' -> bin/skilly-node.js
npx skilly

# Executable binary 'skilly-ai' -> bin/skilly-node.js
npx skilly-ai

# Console script entry point: skilly_core.cli:main
skilly --help

# Executable project script at bin/skilly-node.js
node bin/skilly-node.js

# Executable project script at bin/skilly.ps1
./bin/skilly.ps1

# Executable project script at scripts/stress_test.py
python scripts/stress_test.py

# Start containerized services (skilly)
docker compose up -d

# Build Docker container image from Dockerfile
docker build -t app .

# Run npm script 'test': `python -m pytest tests/ -v`
npm test

# GitHub Actions CI workflow defined in .github/workflows/release.yml
gh workflow run release.yml

# GitHub Actions CI workflow defined in .github/workflows/skilly.yml
gh workflow run skilly.yml

```

## 2. API Endpoints & Routes

_No REST, GraphQL, or HTTP endpoint handlers detected._

## 3. Domain Services & Key Controllers

### `ProjectAnalyzer`
- **Role**: Orchestrates whole-project capability extraction and knowledge graph synthesis.
- **Location**: [`skilly_core/analyzer.py:121`](skilly_core/analyzer.py:121)
- **Signature**: `class ProjectAnalyzer():`
```python
from skilly_core.analyzer import ProjectAnalyzer
instance = ProjectAnalyzer()
```

### `ProjectAnalyzer.scan_files`
- **Role**: Walks the directory and collects all relevant source and manifest files.
- **Location**: [`skilly_core/analyzer.py:131`](skilly_core/analyzer.py:131)
- **Signature**: `def scan_files() -> List[Path]`
```python
from skilly_core.analyzer import ProjectAnalyzer
instance = ProjectAnalyzer(...)
result = instance.scan_files(...)
```

### `ProjectAnalyzer.analyze`
- **Role**: Runs all extractors and graph algorithms to produce ProjectAnalysisResult.
- **Location**: [`skilly_core/analyzer.py:165`](skilly_core/analyzer.py:165)
- **Signature**: `def analyze() -> ProjectAnalysisResult`
```python
from skilly_core.analyzer import ProjectAnalyzer
instance = ProjectAnalyzer(...)
result = instance.analyze(...)
```

### `ProjectAnalyzer.write_artifacts`
- **Role**: Generates and writes artifacts selectively to the output directory.
- **Location**: [`skilly_core/analyzer.py:441`](skilly_core/analyzer.py:441)
- **Signature**: `def write_artifacts(result: ProjectAnalysisResult, output_dir: Optional[Path | str], skills_file: str, graph_html_file: str, graph_json_file: str, graph_md_file: str, include_skills: bool, include_graph: bool, inject_ai: Optional[bool]) -> Dict[str, Path]`
```python
from skilly_core.analyzer import ProjectAnalyzer
instance = ProjectAnalyzer(...)
result = instance.write_artifacts(...)
```

### `AnalysisCache`
- **Role**: Manages file hashes and cached extraction results.
- **Location**: [`skilly_core/cache.py:25`](skilly_core/cache.py:25)
- **Signature**: `class AnalysisCache():`
```python
from skilly_core.cache import AnalysisCache
instance = AnalysisCache()
```

### `AnalysisCache.compute_file_hash`
- **Role**: Computes fast SHA256 of file contents.
- **Location**: [`skilly_core/cache.py:55`](skilly_core/cache.py:55)
- **Signature**: `def compute_file_hash(path: Path) -> str`
```python
from skilly_core.cache import AnalysisCache
instance = AnalysisCache(...)
result = instance.compute_file_hash(...)
```

### `AnalysisCache.get_cached`
- **Role**: Returns cached extraction if file hash matches.
- **Location**: [`skilly_core/cache.py:66`](skilly_core/cache.py:66)
- **Signature**: `def get_cached(rel_path: str, current_hash: str) -> Optional[Tuple[List[Skill], List[GraphNode], List[GraphEdge]]]`
```python
from skilly_core.cache import AnalysisCache
instance = AnalysisCache(...)
result = instance.get_cached(...)
```

### `AnalysisCache.store`
- **Role**: Stores extracted results for file.
- **Location**: [`skilly_core/cache.py:124`](skilly_core/cache.py:124)
- **Signature**: `def store(rel_path: str, file_hash: str, skills: List[Skill], nodes: List[GraphNode], edges: List[GraphEdge])`
```python
from skilly_core.cache import AnalysisCache
instance = AnalysisCache(...)
result = instance.store(...)
```

### `SkillyConfig.load`
- **Role**: Loads configuration from project root, pyproject.toml [tool.skilly], or explicit path.
- **Location**: [`skilly_core/config.py:63`](skilly_core/config.py:63)
- **Signature**: `def load(project_root: Path | str, explicit_config_path: Optional[str]) -> SkillyConfig`
```python
from skilly_core.config import SkillyConfig
instance = SkillyConfig(...)
result = instance.load(...)
```

### `KnowledgeGraphEngine`
- **Role**: Constructs and analyzes the project knowledge graph.
- **Location**: [`skilly_core/graph_engine.py:14`](skilly_core/graph_engine.py:14)
- **Signature**: `class KnowledgeGraphEngine():`
```python
from skilly_core.graph_engine import KnowledgeGraphEngine
instance = KnowledgeGraphEngine()
```

### `KnowledgeGraphEngine.build_graph`
- **Role**: Builds the graph, calculates PageRank and metrics, clusters nodes,
- **Location**: [`skilly_core/graph_engine.py:22`](skilly_core/graph_engine.py:22)
- **Signature**: `def build_graph(nodes: List[GraphNode], edges: List[GraphEdge], custom_clusters: Optional[Dict[str, str]]) -> Tuple[List[GraphNode], List[GraphEdge], Dict[str, List[str]], List[GraphNode], List[List[str]]]`
```python
from skilly_core.graph_engine import KnowledgeGraphEngine
instance = KnowledgeGraphEngine(...)
result = instance.build_graph(...)
```

### `KnowledgeGraphEngine.compute_health_report`
- **Role**: Computes architectural health, acyclic integrity, and documentation quality.
- **Location**: [`skilly_core/graph_engine.py:221`](skilly_core/graph_engine.py:221)
- **Signature**: `def compute_health_report(skills: list, clusters: dict, cycles: list)`
```python
from skilly_core.graph_engine import KnowledgeGraphEngine
instance = KnowledgeGraphEngine(...)
result = instance.compute_health_report(...)
```

### `KnowledgeGraphEngine.detect_orphan_files`
- **Role**: Identify source files that have zero inbound references and expose no entrypoints.
- **Location**: [`skilly_core/graph_engine.py:261`](skilly_core/graph_engine.py:261)
- **Signature**: `def detect_orphan_files() -> List[str]`
```python
from skilly_core.graph_engine import KnowledgeGraphEngine
instance = KnowledgeGraphEngine(...)
result = instance.detect_orphan_files(...)
```

### `KnowledgeGraphEngine.compute_coupling_metrics`
- **Role**: Compute graph-wide coupling and blast-radius metrics.
- **Location**: [`skilly_core/graph_engine.py:298`](skilly_core/graph_engine.py:298)
- **Signature**: `def compute_coupling_metrics() -> Dict[str, Any]`
```python
from skilly_core.graph_engine import KnowledgeGraphEngine
instance = KnowledgeGraphEngine(...)
result = instance.compute_coupling_metrics(...)
```

### `KnowledgeGraphEngine.resolve_node_ids`
- **Role**: Resolve a node ID, file path, or symbol label to matching graph node IDs.
- **Location**: [`skilly_core/graph_engine.py:319`](skilly_core/graph_engine.py:319)
- **Signature**: `def resolve_node_ids(query: str) -> List[str]`
```python
from skilly_core.graph_engine import KnowledgeGraphEngine
instance = KnowledgeGraphEngine(...)
result = instance.resolve_node_ids(...)
```

### `KnowledgeGraphEngine.compute_impact`
- **Role**: Compute direct dependents, outbound dependencies, and transitive blast radius for a symbol or file.
- **Location**: [`skilly_core/graph_engine.py:347`](skilly_core/graph_engine.py:347)
- **Signature**: `def compute_impact(query: str, max_depth: int) -> Dict[str, Any]`
```python
from skilly_core.graph_engine import KnowledgeGraphEngine
instance = KnowledgeGraphEngine(...)
result = instance.compute_impact(...)
```

### `KnowledgeGraphEngine.find_dependency_path`
- **Role**: Find shortest dependency path between two symbols or files.
- **Location**: [`skilly_core/graph_engine.py:409`](skilly_core/graph_engine.py:409)
- **Signature**: `def find_dependency_path(source_query: str, target_query: str) -> Dict[str, Any]`
```python
from skilly_core.graph_engine import KnowledgeGraphEngine
instance = KnowledgeGraphEngine(...)
result = instance.find_dependency_path(...)
```

### `KnowledgeGraphEngine.detect_untested_modules`
- **Role**: Identify source files that are not imported or exercised by any test file.
- **Location**: [`skilly_core/graph_engine.py:461`](skilly_core/graph_engine.py:461)
- **Signature**: `def detect_untested_modules() -> List[str]`
```python
from skilly_core.graph_engine import KnowledgeGraphEngine
instance = KnowledgeGraphEngine(...)
result = instance.detect_untested_modules(...)
```

### `KnowledgeGraphEngine.detect_hotspots`
- **Role**: Identify architectural risk hotspots combining PageRank centrality, coupling, and complexity.
- **Location**: [`skilly_core/graph_engine.py:516`](skilly_core/graph_engine.py:516)
- **Signature**: `def detect_hotspots(top_n: int) -> List[Dict[str, Any]]`
```python
from skilly_core.graph_engine import KnowledgeGraphEngine
instance = KnowledgeGraphEngine(...)
result = instance.detect_hotspots(...)
```

### `SkillyMCPServer`
- **Role**: Deterministic JSON-RPC 2.0 MCP server backed by Skilly's ProjectAnalyzer.
- **Location**: [`skilly_core/mcp_server.py:84`](skilly_core/mcp_server.py:84)
- **Signature**: `class SkillyMCPServer():`
```python
from skilly_core.mcp_server import SkillyMCPServer
instance = SkillyMCPServer()
```

### `SkillyMCPServer.call_tool`
- **Role**: Execute an MCP tool call and return structured JSON result.
- **Location**: [`skilly_core/mcp_server.py:98`](skilly_core/mcp_server.py:98)
- **Signature**: `def call_tool(name: str, arguments: Optional[Dict[str, Any]]) -> Dict[str, Any]`
```python
from skilly_core.mcp_server import SkillyMCPServer
instance = SkillyMCPServer(...)
result = instance.call_tool(...)
```

### `SkillyMCPServer.handle_message`
- **Role**: Process a single JSON-RPC 2.0 request and return response dict (or None for notifications).
- **Location**: [`skilly_core/mcp_server.py:161`](skilly_core/mcp_server.py:161)
- **Signature**: `def handle_message(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]`
```python
from skilly_core.mcp_server import SkillyMCPServer
instance = SkillyMCPServer(...)
result = instance.handle_message(...)
```

### `SkillyMCPServer.serve_stdio`
- **Role**: Run blocking JSON-RPC 2.0 loop over stdin/stdout (newline-delimited JSON).
- **Location**: [`skilly_core/mcp_server.py:214`](skilly_core/mcp_server.py:214)
- **Signature**: `def serve_stdio(stdin: Optional[TextIO], stdout: Optional[TextIO]) -> None`
```python
from skilly_core.mcp_server import SkillyMCPServer
instance = SkillyMCPServer(...)
result = instance.serve_stdio(...)
```

### `BaseExtractor`
- **Role**: Abstract base class for static context and AST extractors.
- **Location**: [`skilly_core/extractors/base.py:11`](skilly_core/extractors/base.py:11)
- **Signature**: `class BaseExtractor(ABC):`
```python
from skilly_core.extractors.base import BaseExtractor
instance = BaseExtractor()
```

### `BaseExtractor.extract`
- **Role**: Analyze files and return extracted skills, knowledge graph nodes, and edges.
- **Location**: [`skilly_core/extractors/base.py:18`](skilly_core/extractors/base.py:18)
- **Signature**: `def extract(file_paths: List[Path]) -> Tuple[List[Skill], List[GraphNode], List[GraphEdge]]`
```python
from skilly_core.extractors.base import BaseExtractor
instance = BaseExtractor(...)
result = instance.extract(...)
```

### `JavaScriptExtractor`
- **Role**: Analyzes JS/TS files for skills, exports, API routes, and dependency graphs.
- **Location**: [`skilly_core/extractors/javascript_extractor.py:24`](skilly_core/extractors/javascript_extractor.py:24)
- **Signature**: `class JavaScriptExtractor(BaseExtractor):`
```python
from skilly_core.extractors.javascript_extractor import JavaScriptExtractor
instance = JavaScriptExtractor()
```

### `JavaScriptExtractor.extract`
- **Role**: Function `JavaScriptExtractor.extract` in skilly_core/extractors/javascript_extractor.py
- **Location**: [`skilly_core/extractors/javascript_extractor.py:27`](skilly_core/extractors/javascript_extractor.py:27)
- **Signature**: `def extract(file_paths: List[Path]) -> Tuple[List[Skill], List[GraphNode], List[GraphEdge]]`
```python
from skilly_core.extractors.javascript_extractor import JavaScriptExtractor
instance = JavaScriptExtractor(...)
result = instance.extract(...)
```

### `ManifestExtractor`
- **Role**: Parses project manifests, scripts, build configs, and environment templates.
- **Location**: [`skilly_core/extractors/manifest_extractor.py:25`](skilly_core/extractors/manifest_extractor.py:25)
- **Signature**: `class ManifestExtractor(BaseExtractor):`
```python
from skilly_core.extractors.manifest_extractor import ManifestExtractor
instance = ManifestExtractor()
```

### `ManifestExtractor.extract`
- **Role**: Function `ManifestExtractor.extract` in skilly_core/extractors/manifest_extractor.py
- **Location**: [`skilly_core/extractors/manifest_extractor.py:28`](skilly_core/extractors/manifest_extractor.py:28)
- **Signature**: `def extract(file_paths: List[Path]) -> Tuple[List[Skill], List[GraphNode], List[GraphEdge]]`
```python
from skilly_core.extractors.manifest_extractor import ManifestExtractor
instance = ManifestExtractor(...)
result = instance.extract(...)
```

### `PolyglotExtractor`
- **Role**: Analyzes Go, Rust, Java, and C# files for skills, exports, and relationships.
- **Location**: [`skilly_core/extractors/polyglot_extractor.py:14`](skilly_core/extractors/polyglot_extractor.py:14)
- **Signature**: `class PolyglotExtractor(BaseExtractor):`
```python
from skilly_core.extractors.polyglot_extractor import PolyglotExtractor
instance = PolyglotExtractor()
```

### `PolyglotExtractor.extract`
- **Role**: Function `PolyglotExtractor.extract` in skilly_core/extractors/polyglot_extractor.py
- **Location**: [`skilly_core/extractors/polyglot_extractor.py:17`](skilly_core/extractors/polyglot_extractor.py:17)
- **Signature**: `def extract(file_paths: List[Path]) -> Tuple[List[Skill], List[GraphNode], List[GraphEdge]]`
```python
from skilly_core.extractors.polyglot_extractor import PolyglotExtractor
instance = PolyglotExtractor(...)
result = instance.extract(...)
```

### `PythonASTExtractor`
- **Role**: Analyzes Python files for skills, AST symbols, API routes, and relationships.
- **Location**: [`skilly_core/extractors/python_extractor.py:44`](skilly_core/extractors/python_extractor.py:44)
- **Signature**: `class PythonASTExtractor(BaseExtractor):`
```python
from skilly_core.extractors.python_extractor import PythonASTExtractor
instance = PythonASTExtractor()
```

### `PythonASTExtractor.extract`
- **Role**: Function `PythonASTExtractor.extract` in skilly_core/extractors/python_extractor.py
- **Location**: [`skilly_core/extractors/python_extractor.py:47`](skilly_core/extractors/python_extractor.py:47)
- **Signature**: `def extract(file_paths: List[Path]) -> Tuple[List[Skill], List[GraphNode], List[GraphEdge]]`
```python
from skilly_core.extractors.python_extractor import PythonASTExtractor
instance = PythonASTExtractor(...)
result = instance.extract(...)
```

### `UniversalPolyglotExtractor`
- **Role**: Universal AST and semantic extractor supporting 50+ programming languages.
- **Location**: [`skilly_core/extractors/universal_engine.py:72`](skilly_core/extractors/universal_engine.py:72)
- **Signature**: `class UniversalPolyglotExtractor(BaseExtractor):`
```python
from skilly_core.extractors.universal_engine import UniversalPolyglotExtractor
instance = UniversalPolyglotExtractor()
```

### `UniversalPolyglotExtractor.extract`
- **Role**: Function `UniversalPolyglotExtractor.extract` in skilly_core/extractors/universal_engine.py
- **Location**: [`skilly_core/extractors/universal_engine.py:94`](skilly_core/extractors/universal_engine.py:94)
- **Signature**: `def extract(file_paths: List[Path]) -> Tuple[List[Skill], List[GraphNode], List[GraphEdge]]`
```python
from skilly_core.extractors.universal_engine import UniversalPolyglotExtractor
instance = UniversalPolyglotExtractor(...)
result = instance.extract(...)
```

### `GraphMarkdownGenerator`
- **Role**: Generates knowledge_graph.md from graph analysis results.
- **Location**: [`skilly_core/generators/graph_markdown_generator.py:11`](skilly_core/generators/graph_markdown_generator.py:11)
- **Signature**: `class GraphMarkdownGenerator():`
```python
from skilly_core.generators.graph_markdown_generator import GraphMarkdownGenerator
instance = GraphMarkdownGenerator()
```

### `GraphMarkdownGenerator.generate`
- **Role**: Function `GraphMarkdownGenerator.generate` in skilly_core/generators/graph_markdown_generator.py
- **Location**: [`skilly_core/generators/graph_markdown_generator.py:14`](skilly_core/generators/graph_markdown_generator.py:14)
- **Signature**: `def generate(result: ProjectAnalysisResult) -> str`
```python
from skilly_core.generators.graph_markdown_generator import GraphMarkdownGenerator
instance = GraphMarkdownGenerator(...)
result = instance.generate(...)
```

### `HTMLVisualizer`
- **Role**: Renders a visual knowledge graph visualization.
- **Location**: [`skilly_core/generators/html_visualizer.py:13`](skilly_core/generators/html_visualizer.py:13)
- **Signature**: `class HTMLVisualizer():`
```python
from skilly_core.generators.html_visualizer import HTMLVisualizer
instance = HTMLVisualizer()
```

### `HTMLVisualizer.generate`
- **Role**: Function `HTMLVisualizer.generate` in skilly_core/generators/html_visualizer.py
- **Location**: [`skilly_core/generators/html_visualizer.py:16`](skilly_core/generators/html_visualizer.py:16)
- **Signature**: `def generate(result: ProjectAnalysisResult) -> str`
```python
from skilly_core.generators.html_visualizer import HTMLVisualizer
instance = HTMLVisualizer(...)
result = instance.generate(...)
```

### `SARIFGenerator`
- **Role**: Generates SARIF v2.1.0 JSON reports from ProjectAnalysisResult.
- **Location**: [`skilly_core/generators/sarif_generator.py:46`](skilly_core/generators/sarif_generator.py:46)
- **Signature**: `class SARIFGenerator():`
```python
from skilly_core.generators.sarif_generator import SARIFGenerator
instance = SARIFGenerator()
```

### `SARIFGenerator.generate`
- **Role**: Function `SARIFGenerator.generate` in skilly_core/generators/sarif_generator.py
- **Location**: [`skilly_core/generators/sarif_generator.py:49`](skilly_core/generators/sarif_generator.py:49)
- **Signature**: `def generate(result: ProjectAnalysisResult) -> str`
```python
from skilly_core.generators.sarif_generator import SARIFGenerator
instance = SARIFGenerator(...)
result = instance.generate(...)
```

### `SkillsGenerator`
- **Role**: Generates skills.md and skills.json documentation from extracted project analysis.
- **Location**: [`skilly_core/generators/skills_generator.py:14`](skilly_core/generators/skills_generator.py:14)
- **Signature**: `class SkillsGenerator():`
```python
from skilly_core.generators.skills_generator import SkillsGenerator
instance = SkillsGenerator()
```

### `SkillsGenerator.generate_json`
- **Role**: Generates machine-readable skills.json manifest.
- **Location**: [`skilly_core/generators/skills_generator.py:17`](skilly_core/generators/skills_generator.py:17)
- **Signature**: `def generate_json(result: ProjectAnalysisResult) -> str`
```python
from skilly_core.generators.skills_generator import SkillsGenerator
instance = SkillsGenerator(...)
result = instance.generate_json(...)
```

### `SkillsGenerator.generate`
- **Role**: Function `SkillsGenerator.generate` in skilly_core/generators/skills_generator.py
- **Location**: [`skilly_core/generators/skills_generator.py:35`](skilly_core/generators/skills_generator.py:35)
- **Signature**: `def generate(result: ProjectAnalysisResult) -> str`
```python
from skilly_core.generators.skills_generator import SkillsGenerator
instance = SkillsGenerator(...)
result = instance.generate(...)
```

### `AIInjector`
- **Role**: Manages injection of Skilly capabilities into AI assistant instruction files.
- **Location**: [`skilly_core/injectors/ai_injector.py:29`](skilly_core/injectors/ai_injector.py:29)
- **Signature**: `class AIInjector():`
```python
from skilly_core.injectors.ai_injector import AIInjector
instance = AIInjector()
```

### `AIInjector.build_directive`
- **Role**: Build the structured AI guidance block.
- **Location**: [`skilly_core/injectors/ai_injector.py:38`](skilly_core/injectors/ai_injector.py:38)
- **Signature**: `def build_directive(result: ProjectAnalysisResult) -> str`
```python
from skilly_core.injectors.ai_injector import AIInjector
instance = AIInjector(...)
result = instance.build_directive(...)
```

### `AIInjector.inject_all`
- **Role**: Inject Skilly context into all enabled AI coding assistants.
- **Location**: [`skilly_core/injectors/ai_injector.py:105`](skilly_core/injectors/ai_injector.py:105)
- **Signature**: `def inject_all(target_dir: Path, result: ProjectAnalysisResult) -> Dict[str, Path]`
```python
from skilly_core.injectors.ai_injector import AIInjector
instance = AIInjector(...)
result = instance.inject_all(...)
```

## 4. Data Models & Schemas

| Model / Schema | Description | Location | Details |
| :--- | :--- | :--- | :--- |
| **`SkillyConfig`** | Production configuration options for Skilly. | `skilly_core/config.py:21` | `class SkillyConfig():` |
| **`SkillCategory`** | Data model / schema 'SkillCategory' | `skilly_core/models.py:12` | `class SkillCategory(str, Enum):` |
| **`NodeType`** | Data model / schema 'NodeType' | `skilly_core/models.py:22` | `class NodeType(str, Enum):` |
| **`EdgeType`** | Data model / schema 'EdgeType' | `skilly_core/models.py:34` | `class EdgeType(str, Enum):` |
| **`Skill`** | Data model / schema 'Skill' | `skilly_core/models.py:45` | `class Skill():` |
| **`GraphNode`** | Data model / schema 'GraphNode' | `skilly_core/models.py:75` | `class GraphNode():` |
| **`GraphEdge`** | Data model / schema 'GraphEdge' | `skilly_core/models.py:107` | `class GraphEdge():` |
| **`ProjectSummary`** | Data model / schema 'ProjectSummary' | `skilly_core/models.py:125` | `class ProjectSummary():` |
| **`HealthReport`** | Data model / schema 'HealthReport' | `skilly_core/models.py:151` | `class HealthReport():` |
| **`ProjectAnalysisResult`** | Data model / schema 'ProjectAnalysisResult' | `skilly_core/models.py:171` | `class ProjectAnalysisResult():` |

## 5. Core Exported Functions & Utilities

Found **3** core callable functions:

#### `print_banner`
- **Description**: Function `print_banner` in skilly_core/cli.py
- **Location**: `skilly_core/cli.py:44`
- **Signature**: `def print_banner()`
```python
from skilly_core.cli import print_banner
result = print_banner(...)
```

#### `main`
- **Description**: Function `main` in skilly_core/cli.py
- **Location**: `skilly_core/cli.py:59`
- **Signature**: `def main(args: Optional[list])`
- **Parameters**: `args` (Optional[list])
```python
from skilly_core.cli import main
result = main(...)
```

#### `analyze_project`
- **Description**: Convenience function to analyze a project directory.
- **Location**: `skilly_core/__init__.py:11`
- **Signature**: `def analyze_project(target_dir: str) -> ProjectAnalysisResult`
- **Parameters**: `target_dir` (str)
- **Returns**: `ProjectAnalysisResult`
```python
from skilly_core.__init__ import analyze_project
result = analyze_project(...)
```

## 6. Environment & Configuration

_No environment templates (.env.example) found._

## 7. Architectural Hubs & Central Components

The following components exhibit the highest architectural centrality (PageRank & connectivity):

| Rank | Component / Symbol | Type | Centrality Score | Inbound Deps | Outbound Calls | Description |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| #1 | **`GraphNode`** | `data_model` | `0.0287897294980542` | `39` | `1` | Class GraphNode (base) |
| #2 | **`GraphNode.to_dict`** | `function` | `0.026743150624886913` | `2` | `0` | Function GraphNode.to_dict |
| #3 | **`Skill`** | `data_model` | `0.02439476581941945` | `33` | `1` | Class Skill (base) |
| #4 | **`ProjectAnalyzer.analyze`** | `function` | `0.023325586376312577` | `26` | `21` | Runs all extractors and graph algorithms to produce ProjectAnalysisResult. |
| #5 | **`Skill.to_dict`** | `function` | `0.023007214540174088` | `2` | `0` | Function Skill.to_dict |
| #6 | **`GraphEdge`** | `data_model` | `0.021703707186434575` | `25` | `1` | Class GraphEdge (base) |
| #7 | **`GraphEdge.to_dict`** | `function` | `0.020720324072612904` | `2` | `0` | Function GraphEdge.to_dict |
| #8 | **`ProjectAnalyzer`** | `class` | `0.018404299829263622` | `25` | `8` | Orchestrates whole-project capability extraction and knowledge graph synthesis. |
| #9 | **`ManifestExtractor._rel`** | `function` | `0.01585329880767527` | `24` | `0` | Function ManifestExtractor._rel |
| #10 | **`KnowledgeGraphEngine.resolve_node_ids`** | `function` | `0.009810099949243914` | `4` | `0` | Resolve a node ID, file path, or symbol label to matching graph node IDs. |
| #11 | **`ProjectAnalyzer.scan_files`** | `function` | `0.008745891481960819` | `6` | `2` | Walks the directory and collects all relevant source and manifest files. |
| #12 | **`SkillyConfig.from_dict`** | `function` | `0.008405764303983331` | `3` | `0` | Function SkillyConfig.from_dict |
| #13 | **`SkillyConfig`** | `data_model` | `0.008167209121447978` | `13` | `3` | Production configuration options for Skilly. |
| #14 | **`ProjectAnalyzer._load_gitignore`** | `function` | `0.007709999130978716` | `3` | `0` | Function ProjectAnalyzer._load_gitignore |
| #15 | **`ProjectAnalyzer._is_ignored`** | `function` | `0.007709999130978716` | `3` | `0` | Function ProjectAnalyzer._is_ignored |

---
*Generated autonomously by **Skilly v2.1.0** (Zero-LLM Architecture Synthesizer) • [PyPI](https://pypi.org/project/skilly-ai/) • [GitHub](https://github.com/arastuthakur/skilly)*