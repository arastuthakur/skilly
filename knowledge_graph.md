# Knowledge Graph Architecture: skilly-ai

> Structural and semantic topology extracted deterministically via AST and import graphs.

## Graph Metrics
- **Total Entities (Nodes)**: `237`
- **Total Relationships (Edges)**: `727`
- **Architectural Clusters**: `5`
- **Circular Dependency Cycles**: `0`
- **Graph Density**: `0.013` | **Avg Fan-In/Out**: `3.07 / 3.07`

**No circular dependency cycles detected.** Codebase dependency graph is acyclic.

### Unreferenced Source Files (Potential Dead Code / Entrypoints)
- `install.sh`

## Architectural Clusters & Subdomains

### Skilly_core Domain (`222` components)
- **Key Components**: `AIInjector.build_directive`, `test_analyzer_write_artifacts_respects_no_inject`, `ProjectAnalyzer._detect_frameworks`, `test_file_size_guard`, `skilly_core/cli.py`, `test_python_relative_and_package_imports`, `GraphMarkdownGenerator.generate`, `test_symbol_resolution_eliminates_builtin_noise`, `threading`, `test_incremental_cache_hits_and_invalidation`
- _...and 212 more components_

### Bin Domain (`6` components)
- **Key Components**: `path`, `bin/skilly-node.js`, `fs`, `child_process`, `skilly-node_js`, `skilly_ps1`

### Root Domain (`6` components)
- **Key Components**: `setuptools`, `setup.py`, `install.sh`, `start`, `test`, `skilly`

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
    skilly_core_analyzer_py_ProjectAnalyzer_scan_files["ProjectAnalyzer.scan_files (function)"]
    skilly_core_analyzer_py_ProjectAnalyzer_analyze["ProjectAnalyzer.analyze (function)"]
    file_skilly_core_cache_py["cache.py (file)"]
    file_skilly_core_cli_py["cli.py (file)"]
    file_skilly_core_config_py["config.py (file)"]
    file_skilly_core_graph_engine_py["graph_engine.py (file)"]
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
    file_skilly_core_analyzer_py -->|exposes| skilly_core_analyzer_py_ProjectAnalyzer_scan_files
    skilly_core_analyzer_py_ProjectAnalyzer -->|exposes| skilly_core_analyzer_py_ProjectAnalyzer_scan_files
    file_skilly_core_analyzer_py -->|exposes| skilly_core_analyzer_py_ProjectAnalyzer_analyze
    skilly_core_analyzer_py_ProjectAnalyzer_analyze -->|calls| skilly_core_analyzer_py_ProjectAnalyzer_scan_files
    skilly_core_analyzer_py_ProjectAnalyzer -->|exposes| skilly_core_analyzer_py_ProjectAnalyzer_analyze
    file_skilly_core_cache_py -->|imports| file_skilly_core_models_py
    file_skilly_core_cli_py -->|imports| file_skilly_core_analyzer_py
    file_skilly_core_graph_engine_py -->|imports| file_skilly_core_models_py
    file_skilly_core_models_py -->|exposes| skilly_core_models_py_Skill
    file_skilly_core_models_py -->|exposes| skilly_core_models_py_Skill_to_dict
    skilly_core_models_py_Skill -->|exposes| skilly_core_models_py_Skill_to_dict
    file_skilly_core_models_py -->|exposes| skilly_core_models_py_GraphNode
    file_skilly_core_models_py -->|exposes| skilly_core_models_py_GraphNode_to_dict
    skilly_core_models_py_GraphNode -->|exposes| skilly_core_models_py_GraphNode_to_dict
    file_skilly_core_models_py -->|exposes| skilly_core_models_py_GraphEdge
    file_skilly_core_models_py -->|exposes| skilly_core_models_py_GraphEdge_to_dict
    skilly_core_models_py_GraphEdge -->|exposes| skilly_core_models_py_GraphEdge_to_dict
```

## Central Architectural Hubs (PageRank & Betweenness)

| Rank | Symbol / Module | Type | PageRank | Betweenness | In-Degree | Out-Degree | Impact / Blast Radius |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| #1 | `GraphNode` | `data_model` | `0.0319` | `0.0007` | `38` | `1` | Critical Choke Point |
| #2 | `GraphNode.to_dict` | `function` | `0.0297` | `0.0000` | `2` | `0` | High Importance |
| #3 | `Skill` | `data_model` | `0.0270` | `0.0007` | `32` | `1` | Critical Choke Point |
| #4 | `Skill.to_dict` | `function` | `0.0255` | `0.0000` | `2` | `0` | High Importance |
| #5 | `GraphEdge` | `data_model` | `0.0240` | `0.0007` | `25` | `1` | Critical Choke Point |
| #6 | `GraphEdge.to_dict` | `function` | `0.0230` | `0.0000` | `2` | `0` | High Importance |
| #7 | `ProjectAnalyzer.analyze` | `function` | `0.0175` | `0.0166` | `20` | `19` | Critical Choke Point |
| #8 | `ManifestExtractor._rel` | `function` | `0.0173` | `0.0000` | `23` | `0` | Critical Choke Point |
| #9 | `ProjectAnalyzer` | `class` | `0.0165` | `0.0038` | `20` | `8` | Critical Choke Point |
| #10 | `ProjectAnalyzer.scan_files` | `function` | `0.0092` | `0.0000` | `6` | `2` | Critical Choke Point |
| #11 | `models.py` | `file` | `0.0083` | `0.0034` | `19` | `19` | Critical Choke Point |
| #12 | `SkillyConfig.from_dict` | `function` | `0.0082` | `0.0000` | `3` | `0` | High Importance |
| #13 | `main` | `function` | `0.0082` | `0.0000` | `4` | `8` | Critical Choke Point |
| #14 | `ProjectAnalyzer._load_gitignore` | `function` | `0.0080` | `0.0000` | `3` | `0` | High Importance |
| #15 | `ProjectAnalyzer._is_ignored` | `function` | `0.0080` | `0.0000` | `3` | `0` | High Importance |

## Relationship Types Distribution

| Relationship Type | Count | Description |
| :--- | :--- | :--- |
| `calls` | `294` | Inter-component connection |
| `exposes` | `254` | Inter-component connection |
| `imports` | `162` | Inter-component connection |
| `inherits` | `12` | Inter-component connection |
| `depends_on` | `5` | Inter-component connection |

---
*Interactive visual graph available in `knowledge_graph.html`*