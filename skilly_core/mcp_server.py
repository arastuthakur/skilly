"""
Zero-dependency Model Context Protocol (MCP) stdio server for Skilly.
Allows AI coding assistants (Claude Code, Cursor, Antigravity, Windsurf, Cline)
to query the live codebase knowledge graph, search skills, and compute blast radius.
"""

from __future__ import annotations
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, TextIO

from skilly_core._version import __version__
from skilly_core.analyzer import ProjectAnalyzer
from skilly_core.config import SkillyConfig
from skilly_core.models import ProjectAnalysisResult


TOOLS_SCHEMA: List[Dict[str, Any]] = [
    {
        "name": "get_project_summary",
        "description": "Return repository health grade, languages, frameworks, coupling metrics, architectural hubs, hotspots, and untested modules.",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "search_skills",
        "description": "Search extracted CLI commands, API endpoints, domain services, data models, and functions deterministically.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Substring or keyword to search in skill names, descriptions, tags, or locations."},
                "category": {"type": "string", "description": "Optional category filter: command, api_endpoint, domain_service, data_model, core_function, workflow, config."},
                "limit": {"type": "integer", "description": "Maximum results to return (default: 25)."},
            },
            "required": ["query"],
        },
    },
    {
        "name": "get_symbol_impact",
        "description": "Compute direct callers/importers, outbound dependencies, and transitive upstream blast radius for a file or symbol.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "target": {"type": "string", "description": "Symbol name, file path, or node ID (e.g. 'ProjectAnalyzer' or 'skilly_core/models.py')."},
                "max_depth": {"type": "integer", "description": "Maximum BFS hop depth for blast radius (default: 4)."},
            },
            "required": ["target"],
        },
    },
    {
        "name": "find_dependency_path",
        "description": "Find the shortest directed dependency path between two symbols or files in the knowledge graph.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {"type": "string", "description": "Source file or symbol."},
                "target": {"type": "string", "description": "Target file or symbol."},
            },
            "required": ["source", "target"],
        },
    },
    {
        "name": "get_circular_dependencies",
        "description": "List all circular module dependency cycles detected via Tarjan's SCC algorithm.",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
    {
        "name": "refresh_analysis",
        "description": "Re-scan the project incrementally using SHA-256 caching to reflect recent code edits.",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
]


class SkillyMCPServer:
    """Deterministic JSON-RPC 2.0 MCP server backed by Skilly's ProjectAnalyzer."""

    def __init__(self, target_dir: Path | str = ".", config: Optional[SkillyConfig] = None):
        self.target_dir = Path(target_dir).resolve()
        self.config = config or SkillyConfig.load(self.target_dir)
        self.analyzer = ProjectAnalyzer(self.target_dir, config=self.config)
        self.result: Optional[ProjectAnalysisResult] = None

    def ensure_analyzed(self) -> ProjectAnalysisResult:
        if self.result is None:
            self.result = self.analyzer.analyze()
        return self.result

    def call_tool(self, name: str, arguments: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Execute an MCP tool call and return structured JSON result."""
        args = arguments or {}
        if name == "refresh_analysis":
            self.result = self.analyzer.analyze()
            return {
                "refreshed": True,
                "summary": self.result.summary.to_dict(),
                "health": self.result.health.to_dict(),
            }

        res = self.ensure_analyzed()
        engine = getattr(self.analyzer, "last_engine", None)

        if name == "get_project_summary":
            return {
                "summary": res.summary.to_dict(),
                "health": res.health.to_dict(),
                "coupling_metrics": res.coupling_metrics,
                "hubs": [h.to_dict() for h in res.hubs[:10]],
                "hotspots": res.hotspots[:10],
                "orphan_files": res.orphan_files,
                "untested_modules": res.untested_modules,
                "circular_count": len(res.circular_dependencies),
            }

        if name == "search_skills":
            q = str(args.get("query", "")).lower().strip()
            cat = str(args.get("category", "")).lower().strip()
            limit = max(1, min(100, int(args.get("limit", 25))))
            matches = []
            for s in res.skills:
                if cat and s.category.value != cat:
                    continue
                hay = " ".join([s.id, s.name, s.description, s.location, " ".join(s.tags)]).lower()
                if not q or q in hay:
                    matches.append(s.to_dict())
                    if len(matches) >= limit:
                        break
            return {"query": q, "count": len(matches), "skills": matches}

        if name == "get_symbol_impact":
            target = str(args.get("target", "")).strip()
            max_depth = max(1, min(8, int(args.get("max_depth", 4))))
            if engine is None:
                return {"found": False, "error": "Graph engine unavailable."}
            return engine.compute_impact(target, max_depth=max_depth)

        if name == "find_dependency_path":
            src = str(args.get("source", "")).strip()
            dst = str(args.get("target", "")).strip()
            if engine is None:
                return {"found": False, "error": "Graph engine unavailable."}
            return engine.find_dependency_path(src, dst)

        if name == "get_circular_dependencies":
            return {
                "circular_count": len(res.circular_dependencies),
                "cycles": res.circular_dependencies,
            }

        raise ValueError(f"Unknown tool: {name}")

    def handle_message(self, msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Process a single JSON-RPC 2.0 request and return response dict (or None for notifications)."""
        method = msg.get("method", "")
        msg_id = msg.get("id")
        params = msg.get("params") or {}

        # Notifications have no id
        if msg_id is None:
            return None

        try:
            if method == "initialize":
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "protocolVersion": "2024-11-05",
                        "capabilities": {"tools": {}},
                        "serverInfo": {"name": "skilly-mcp", "version": __version__},
                    },
                }

            if method == "ping":
                return {"jsonrpc": "2.0", "id": msg_id, "result": {}}

            if method == "tools/list":
                return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": TOOLS_SCHEMA}}

            if method == "tools/call":
                tool_name = params.get("name", "")
                tool_args = params.get("arguments") or {}
                output = self.call_tool(tool_name, tool_args)
                return {
                    "jsonrpc": "2.0",
                    "id": msg_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(output, indent=2)}],
                        "isError": False,
                    },
                }

            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {"code": -32603, "message": str(exc)},
            }

    def serve_stdio(self, stdin: Optional[TextIO] = None, stdout: Optional[TextIO] = None) -> None:
        """Run blocking JSON-RPC 2.0 loop over stdin/stdout (newline-delimited JSON)."""
        in_stream = stdin or sys.stdin
        out_stream = stdout or sys.stdout

        # Pre-warm analysis on startup
        self.ensure_analyzed()

        for raw_line in in_stream:
            line = raw_line.strip()
            if not line:
                continue
            # Support Content-Length header lines gracefully if sent by LSP-style client
            if line.lower().startswith("content-length:"):
                try:
                    length = int(line.split(":", 1)[1].strip())
                    # Consume blank header separator line
                    in_stream.readline()
                    body = in_stream.read(length)
                    msg = json.loads(body)
                except Exception:
                    continue
            else:
                try:
                    msg = json.loads(line)
                except Exception:
                    continue

            resp = self.handle_message(msg)
            if resp is not None:
                out_stream.write(json.dumps(resp) + "\n")
                out_stream.flush()
