# Knowledge Graph Architecture: skilly-ai

> Structural and semantic topology extracted deterministically via AST and import graphs.

## Graph Metrics
- **Total Entities (Nodes)**: `262`
- **Total Relationships (Edges)**: `831`
- **Architectural Clusters**: `6`
- **Circular Dependency Cycles**: `0`
- **Graph Density**: `0.01215` | **Avg Fan-In/Out**: `3.17 / 3.17`

**No circular dependency cycles detected.** Codebase dependency graph is acyclic.

### Unreferenced Source Files (Potential Dead Code / Entrypoints)
- `install.sh`

## Architectural Clusters & Subdomains

### Skilly_core Domain (`205` components)
- **Key Components**: `sys`, `pathlib`, `io`, `__future__`, `abc`, `skilly_core/extractors/javascript_extractor.py`, `HTMLVisualizer.generate`, `ProjectAnalysisResult`, `enum`, `http`
- _...and 195 more components_

### Tests Domain (`37` components)
- **Key Components**: `test_ai_injector_selective_targets`, `generate_synthetic_workload`, `test_ai_injector_fresh_files`, `AIInjector.build_directive`, `test_fastapi_router_prefix_and_complexity`, `test_custom_clusters_and_coupling_metrics`, `ProjectAnalyzer._load_gitignore`, `ProjectAnalyzer._resolve_graph_symbols`, `test_analyzer_write_artifacts_respects_no_inject`, `AIInjector._inject_file`
- _...and 27 more components_

### Root Domain (`11` components)
- **Key Components**: `networkx`, `tree-sitter-languages`, `pyproject.toml`, `rich`, `tree-sitter`, `setuptools`, `setup.py`, `install.sh`, `start`, `test`
- _...and 1 more components_

### Bin Domain (`6` components)
- **Key Components**: `path`, `bin/skilly-node.js`, `fs`, `child_process`, `skilly-node_js`, `skilly_ps1`

### .github Domain (`2` components)
- **Key Components**: `release_to_github`, `generate_project_skills___knowledge_graph`

### Scripts Domain (`1` components)
- **Key Components**: `stress_test_py`

## High-Level Module Architecture Diagram

```mermaid
graph TD
    file_install_sh["install.sh (file)"]
    file_setup_py["setup.py (file)"]
    file_skilly_py["skilly.py (file)"]
    file_bin_skilly_node_js["skilly-node.js (file)"]
    file_scripts_stress_test_py["stress_test.py (file)"]
    file_skilly_core_analyzer_py["analyzer.py (file)"]
    skilly_core_analyzer_py_ProjectAnalyzer["ProjectAnalyzer (class)"]
    skilly_core_analyzer_py_ProjectAnalyzer_analyze["ProjectAnalyzer.analyze (function)"]
    file_skilly_core_cache_py["cache.py (file)"]
    file_skilly_core_cli_py["cli.py (file)"]
    file_skilly_core_config_py["config.py (file)"]
    file_skilly_core_graph_engine_py["graph_engine.py (file)"]
    skilly_core_graph_engine_py_KnowledgeGraphEngine_resolve_node_ids["KnowledgeGraphEngine.resolve_node_ids (function)"]
    file_skilly_core_mcp_server_py["mcp_server.py (file)"]
    file_skilly_core_models_py["models.py (file)"]
    skilly_core_models_py_Skill["Skill (data_model)"]
    skilly_core_models_py_Skill_to_dict["Skill.to_dict (function)"]
    skilly_core_models_py_GraphNode["GraphNode (data_model)"]
    skilly_core_models_py_GraphNode_to_dict["GraphNode.to_dict (function)"]
    skilly_core_models_py_GraphEdge["GraphEdge (data_model)"]
    skilly_core_models_py_GraphEdge_to_dict["GraphEdge.to_dict (function)"]
    skilly_core_extractors_manifest_extractor_py_ManifestExtractor__rel["ManifestExtractor._rel (function)"]
    file_skilly_py -->|imports| file_skilly_core_cli_py
    file_scripts_stress_test_py -->|imports| file_skilly_core_analyzer_py
    file_scripts_stress_test_py -->|imports| file_skilly_core_config_py
    file_skilly_core_analyzer_py -->|imports| file_skilly_core_cache_py
    file_skilly_core_analyzer_py -->|imports| file_skilly_core_config_py
    file_skilly_core_analyzer_py -->|imports| file_skilly_core_graph_engine_py
    file_skilly_core_analyzer_py -->|imports| file_skilly_core_models_py
    file_skilly_core_analyzer_py -->|exposes| skilly_core_analyzer_py_ProjectAnalyzer
    file_skilly_core_analyzer_py -->|exposes| skilly_core_analyzer_py_ProjectAnalyzer_analyze
    skilly_core_analyzer_py_ProjectAnalyzer -->|exposes| skilly_core_analyzer_py_ProjectAnalyzer_analyze
    file_skilly_core_cache_py -->|imports| file_skilly_core_models_py
    file_skilly_core_cli_py -->|imports| file_skilly_core_analyzer_py
    file_skilly_core_graph_engine_py -->|imports| file_skilly_core_models_py
    file_skilly_core_graph_engine_py -->|exposes| skilly_core_graph_engine_py_KnowledgeGraphEngine_resolve_node_ids
    file_skilly_core_mcp_server_py -->|imports| file_skilly_core_analyzer_py
    file_skilly_core_mcp_server_py -->|imports| file_skilly_core_config_py
    file_skilly_core_mcp_server_py -->|imports| file_skilly_core_models_py
    file_skilly_core_models_py -->|exposes| skilly_core_models_py_Skill
    file_skilly_core_models_py -->|exposes| skilly_core_models_py_Skill_to_dict
    skilly_core_models_py_Skill -->|exposes| skilly_core_models_py_Skill_to_dict
    file_skilly_core_models_py -->|exposes| skilly_core_models_py_GraphNode
    file_skilly_core_models_py -->|exposes| skilly_core_models_py_GraphNode_to_dict
    skilly_core_models_py_GraphNode -->|exposes| skilly_core_models_py_GraphNode_to_dict
    file_skilly_core_models_py -->|exposes| skilly_core_models_py_GraphEdge
    file_skilly_core_models_py -->|exposes| skilly_core_models_py_GraphEdge_to_dict
```

## Central Architectural Hubs (PageRank & Betweenness)

| Rank | Symbol / Module | Type | PageRank | Betweenness | In-Degree | Out-Degree | Impact / Blast Radius |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| #1 | `GraphNode` | `data_model` | `0.0288` | `0.0013` | `39` | `1` | Critical Choke Point |
| #2 | `GraphNode.to_dict` | `function` | `0.0267` | `0.0000` | `2` | `0` | High Importance |
| #3 | `Skill` | `data_model` | `0.0244` | `0.0011` | `33` | `1` | Critical Choke Point |
| #4 | `ProjectAnalyzer.analyze` | `function` | `0.0233` | `0.0323` | `26` | `21` | Critical Choke Point |
| #5 | `Skill.to_dict` | `function` | `0.0230` | `0.0000` | `2` | `0` | High Importance |
| #6 | `GraphEdge` | `data_model` | `0.0217` | `0.0008` | `25` | `1` | Critical Choke Point |
| #7 | `GraphEdge.to_dict` | `function` | `0.0207` | `0.0000` | `2` | `0` | High Importance |
| #8 | `ProjectAnalyzer` | `class` | `0.0184` | `0.0047` | `25` | `8` | Critical Choke Point |
| #9 | `ManifestExtractor._rel` | `function` | `0.0159` | `0.0000` | `24` | `0` | Critical Choke Point |
| #10 | `KnowledgeGraphEngine.resolve_node_ids` | `function` | `0.0098` | `0.0000` | `4` | `0` | Critical Choke Point |
| #11 | `ProjectAnalyzer.scan_files` | `function` | `0.0087` | `0.0000` | `6` | `2` | Critical Choke Point |
| #12 | `SkillyConfig.from_dict` | `function` | `0.0084` | `0.0000` | `3` | `0` | High Importance |
| #13 | `SkillyConfig` | `data_model` | `0.0082` | `0.0005` | `13` | `3` | Critical Choke Point |
| #14 | `ProjectAnalyzer._load_gitignore` | `function` | `0.0077` | `0.0000` | `3` | `0` | High Importance |
| #15 | `ProjectAnalyzer._is_ignored` | `function` | `0.0077` | `0.0000` | `3` | `0` | High Importance |

## Architectural Risk Hotspots (Complexity x Centrality)

| Symbol | Type | Location | Complexity | Risk Score | In-Degree | Out-Degree |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `main` | `function` | `skilly_core/cli.py` | `90` | `79.16` | `5` | `13` |
| `ProjectAnalyzer.analyze` | `function` | `skilly_core/analyzer.py` | `41` | `54.75` | `26` | `21` |
| `UniversalPolyglotExtractor._analyze_ts_tree` | `function` | `skilly_core/extractors/universal_engine.py` | `49` | `41.54` | `3` | `4` |
| `ManifestExtractor.extract` | `function` | `skilly_core/extractors/manifest_extractor.py` | `37` | `40.1` | `5` | `22` |
| `PythonASTExtractor._analyze_file_ast` | `function` | `skilly_core/extractors/python_extractor.py` | `41` | `35.12` | `3` | `4` |
| `SkillsGenerator.generate` | `function` | `skilly_core/generators/skills_generator.py` | `39` | `31.56` | `2` | `0` |
| `PythonASTExtractor._analyze_function` | `function` | `skilly_core/extractors/python_extractor.py` | `31` | `29.55` | `4` | `9` |
| `ProjectAnalyzer._resolve_graph_symbols` | `function` | `skilly_core/analyzer.py` | `30` | `25.32` | `3` | `1` |
| `KnowledgeGraphEngine.build_graph` | `function` | `skilly_core/graph_engine.py` | `28` | `25.28` | `5` | `3` |
| `PythonASTExtractor._detect_api_route` | `function` | `skilly_core/extractors/python_extractor.py` | `28` | `23.06` | `3` | `0` |

## Untested Source Modules

Source files not currently imported or exercised by detected test suites:

- `bin/skilly-node.js`
- `skilly.py`

## Relationship Types Distribution

| Relationship Type | Count | Description |
| :--- | :--- | :--- |
| `calls` | `340` | Inter-component connection |
| `exposes` | `288` | Inter-component connection |
| `imports` | `186` | Inter-component connection |
| `inherits` | `12` | Inter-component connection |
| `depends_on` | `5` | Inter-component connection |

---
*Interactive visual graph available in `knowledge_graph.html`*