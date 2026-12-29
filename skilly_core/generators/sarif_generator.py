"""
SARIF v2.1.0 Generator for Skilly.
Exports circular dependencies, high-complexity hotspots, orphan files,
and untested source modules in OASIS SARIF 2.1.0 format for GitHub Code Scanning.
"""

from __future__ import annotations
import json
from typing import Any, Dict, List
from skilly_core._version import __version__
from skilly_core.models import ProjectAnalysisResult


SARIF_RULES: List[Dict[str, Any]] = [
    {
        "id": "SKILLY001",
        "name": "CircularDependency",
        "shortDescription": {"text": "Circular module dependency cycle detected"},
        "fullDescription": {"text": "Modules form a strongly connected dependency cycle, increasing coupling and blocking modular refactoring."},
        "defaultConfiguration": {"level": "warning"},
    },
    {
        "id": "SKILLY002",
        "name": "ComplexityHotspot",
        "shortDescription": {"text": "High-complexity architectural hotspot"},
        "fullDescription": {"text": "Symbol exhibits elevated cyclomatic complexity combined with high graph centrality."},
        "defaultConfiguration": {"level": "warning"},
    },
    {
        "id": "SKILLY003",
        "name": "OrphanSourceFile",
        "shortDescription": {"text": "Unreferenced source file"},
        "fullDescription": {"text": "Source module has zero inbound imports or calls and exposes no recognized entrypoints."},
        "defaultConfiguration": {"level": "note"},
    },
    {
        "id": "SKILLY004",
        "name": "UntestedModule",
        "shortDescription": {"text": "Source module not referenced by tests"},
        "fullDescription": {"text": "Source module is not imported or called by any detected test file."},
        "defaultConfiguration": {"level": "note"},
    },
]


class SARIFGenerator:
    """Generates SARIF v2.1.0 JSON reports from ProjectAnalysisResult."""

    def generate(self, result: ProjectAnalysisResult) -> str:
        results: List[Dict[str, Any]] = []
        node_by_id = {n.id: n for n in result.nodes}

        # 1. Circular dependencies
        for cycle in result.circular_dependencies:
            if not cycle:
                continue
            first = node_by_id.get(cycle[0])
            uri = (first.file_path if first and first.file_path else cycle[0].replace("file:", ""))
            cycle_str = " -> ".join(cycle + [cycle[0]])
            results.append({
                "ruleId": "SKILLY001",
                "level": "warning",
                "message": {"text": f"Circular dependency cycle: {cycle_str}"},
                "locations": [{
                    "physicalLocation": {
                        "artifactLocation": {"uri": uri},
                        "region": {"startLine": first.line or 1 if first else 1},
                    }
                }],
            })

        # 2. High-complexity hotspots
        for hs in result.hotspots:
            if hs.get("complexity", 1) >= 10 and hs.get("file_path"):
                results.append({
                    "ruleId": "SKILLY002",
                    "level": "warning",
                    "message": {
                        "text": (
                            f"Hotspot `{hs['label']}` has cyclomatic complexity {hs['complexity']} "
                            f"(risk score {hs['risk_score']}, in-degree {hs['in_degree']}, out-degree {hs['out_degree']})."
                        )
                    },
                    "locations": [{
                        "physicalLocation": {
                            "artifactLocation": {"uri": hs["file_path"]},
                            "region": {"startLine": hs.get("line") or 1},
                        }
                    }],
                })

        # 3. Orphan files
        for orphan in result.orphan_files:
            results.append({
                "ruleId": "SKILLY003",
                "level": "note",
                "message": {"text": f"Orphan source file `{orphan}` has no inbound dependencies."},
                "locations": [{
                    "physicalLocation": {
                        "artifactLocation": {"uri": orphan},
                        "region": {"startLine": 1},
                    }
                }],
            })

        # 4. Untested modules (only emit if project has tests)
        for mod in result.untested_modules:
            results.append({
                "ruleId": "SKILLY004",
                "level": "note",
                "message": {"text": f"Source module `{mod}` is not imported by any detected test file."},
                "locations": [{
                    "physicalLocation": {
                        "artifactLocation": {"uri": mod},
                        "region": {"startLine": 1},
                    }
                }],
            })

        sarif = {
            "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
            "version": "2.1.0",
            "runs": [
                {
                    "tool": {
                        "driver": {
                            "name": "Skilly",
                            "version": __version__,
                            "informationUri": "https://github.com/arastuthakur/skilly",
                            "rules": SARIF_RULES,
                        }
                    },
                    "results": results,
                }
            ],
        }
        return json.dumps(sarif, indent=2)
