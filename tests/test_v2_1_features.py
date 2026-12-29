"""
Tests for Skilly v2.1.0 features:
- Zero-dependency stdio MCP Server JSON-RPC 2.0 protocol & all 6 tools
- Transitive blast radius impact analysis & shortest dependency path tracing
- McCabe cyclomatic complexity, hotspots, and untested module detection
- FastAPI APIRouter(prefix=...) route resolution
- NestJS decorators & CommonJS exports extraction
- OpenAPI spec endpoint & docker-compose service extraction
- SARIF v2.1.0 generation and CLI --impact / --query / --path / --sarif flags
"""

import io
import json
from pathlib import Path
from skilly_core.analyzer import ProjectAnalyzer
from skilly_core.cli import main
from skilly_core.config import SkillyConfig
from skilly_core.generators.sarif_generator import SARIFGenerator
from skilly_core.mcp_server import SkillyMCPServer
from skilly_core.models import SkillCategory


def test_fastapi_router_prefix_and_complexity(tmp_path: Path):
    (tmp_path / "routes.py").write_text(
        '''from fastapi import APIRouter

router = APIRouter(prefix="/api/v2/orders")

@router.get("/list")
def list_orders(status: str = "all", limit: int = 10):
    """List customer orders with branching."""
    if status == "open" and limit > 0:
        for i in range(limit):
            if i % 2 == 0:
                pass
    return []
''',
        encoding="utf-8",
    )

    analyzer = ProjectAnalyzer(tmp_path, config=SkillyConfig(use_cache=False, inject_ai=False))
    res = analyzer.analyze()

    ep_names = [s.name for s in res.skills if s.category == SkillCategory.API_ENDPOINT]
    assert "API: GET /api/v2/orders/list" in ep_names

    node_map = {n.id: n for n in res.nodes}
    ep_node = node_map["routes.py:list_orders"]
    assert ep_node.metadata["complexity"] >= 4
    assert len(res.hotspots) >= 1


def test_nestjs_and_commonjs_extraction(tmp_path: Path):
    (tmp_path / "orders.controller.ts").write_text(
        """@Controller('orders')
export class OrdersController {
  @Get('recent')
  findRecent() { return []; }
}
""",
        encoding="utf-8",
    )
    (tmp_path / "hash.js").write_text(
        """/** Compute deterministic digest. */
exports.computeHash = (input) => {
  return input;
};
""",
        encoding="utf-8",
    )

    analyzer = ProjectAnalyzer(tmp_path, config=SkillyConfig(use_cache=False, inject_ai=False))
    res = analyzer.analyze()
    names = [s.name for s in res.skills]
    assert "API: GET /orders/recent" in names
    assert "computeHash" in names


def test_openapi_and_docker_compose_extraction(tmp_path: Path):
    (tmp_path / "openapi.json").write_text(
        json.dumps({
            "openapi": "3.0.0",
            "paths": {
                "/v1/billing/charge": {
                    "post": {"summary": "Charge customer payment method"}
                }
            },
        }),
        encoding="utf-8",
    )
    (tmp_path / "docker-compose.yml").write_text(
        "services:\n  api:\n    image: python:3.12\n  redis:\n    image: redis:7\n",
        encoding="utf-8",
    )

    analyzer = ProjectAnalyzer(tmp_path, config=SkillyConfig(use_cache=False, inject_ai=False))
    res = analyzer.analyze()
    names = [s.name for s in res.skills]
    assert "API: POST /v1/billing/charge" in names
    compose_skill = next(s for s in res.skills if s.id == "docker:compose:up")
    assert "api" in compose_skill.metadata.get("services", [])
    assert "redis" in compose_skill.metadata.get("services", [])


def test_impact_path_untested_modules_and_sarif(tmp_path: Path):
    (tmp_path / "core.py").write_text(
        'def compute():\n    """Core logic."""\n    return 42\n',
        encoding="utf-8",
    )
    (tmp_path / "service.py").write_text(
        'from core import compute\n\ndef run_service():\n    """Run service."""\n    return compute()\n',
        encoding="utf-8",
    )
    (tmp_path / "untested_util.py").write_text(
        'def lonely():\n    """Never imported by tests."""\n    return 0\n',
        encoding="utf-8",
    )
    (tmp_path / "test_service.py").write_text(
        'from service import run_service\n\ndef test_run():\n    assert run_service() == 42\n',
        encoding="utf-8",
    )

    analyzer = ProjectAnalyzer(tmp_path, config=SkillyConfig(use_cache=False, inject_ai=False))
    res = analyzer.analyze()
    engine = analyzer.last_engine

    # Untested module check
    assert "untested_util.py" in res.untested_modules
    assert "service.py" not in res.untested_modules

    # Blast radius check on core.py:compute
    impact = engine.compute_impact("core.py:compute")
    assert impact["found"] is True
    assert impact["blast_radius_count"] >= 1
    blast_ids = [b["id"] for b in impact["blast_radius"]]
    assert "service.py:run_service" in blast_ids

    # Dependency path check: test_service.py -> core.py
    path_res = engine.find_dependency_path("test_service.py", "core.py")
    assert path_res["found"] is True
    assert path_res["hops"] >= 2

    # SARIF 2.1.0 generation
    sarif = json.loads(SARIFGenerator().generate(res))
    assert sarif["version"] == "2.1.0"
    rule_ids = {r["ruleId"] for r in sarif["runs"][0]["results"]}
    assert "SKILLY004" in rule_ids


def test_mcp_server_json_rpc_and_cli_queries(tmp_path: Path, capsys):
    (tmp_path / "alpha.py").write_text(
        'def alpha_fn():\n    """Alpha helper."""\n    return 1\n',
        encoding="utf-8",
    )
    (tmp_path / "beta.py").write_text(
        'from alpha import alpha_fn\n\ndef beta_fn():\n    """Beta entrypoint."""\n    return alpha_fn()\n',
        encoding="utf-8",
    )

    # 1. MCP Server unit & stdio check
    server = SkillyMCPServer(tmp_path, config=SkillyConfig(use_cache=False, inject_ai=False))
    init_resp = server.handle_message({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init_resp["result"]["serverInfo"]["name"] == "skilly-mcp"

    tools_resp = server.handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    tool_names = [t["name"] for t in tools_resp["result"]["tools"]]
    assert "get_symbol_impact" in tool_names
    assert "find_dependency_path" in tool_names

    search_resp = server.handle_message({
        "jsonrpc": "2.0",
        "id": 3,
        "method": "tools/call",
        "params": {"name": "search_skills", "arguments": {"query": "alpha"}},
    })
    payload = json.loads(search_resp["result"]["content"][0]["text"])
    assert payload["count"] >= 1

    # Stdio framing test
    stdin = io.StringIO(json.dumps({"jsonrpc": "2.0", "id": 4, "method": "ping"}) + "\n")
    stdout = io.StringIO()
    server.serve_stdio(stdin=stdin, stdout=stdout)
    assert json.loads(stdout.getvalue().strip())["id"] == 4

    # 2. CLI --impact, --query, --path, --sarif
    capsys.readouterr()
    main([str(tmp_path), "--impact", "alpha_fn", "--json-summary", "--quiet"])
    imp_out = json.loads(capsys.readouterr().out)
    assert imp_out["found"] is True

    main([str(tmp_path), "--query", "beta", "--json-summary", "--quiet"])
    q_out = json.loads(capsys.readouterr().out)
    assert q_out["count"] >= 1

    main([str(tmp_path), "--path", "beta.py", "alpha.py", "--json-summary", "--quiet"])
    p_out = json.loads(capsys.readouterr().out)
    assert p_out["found"] is True

    sarif_file = tmp_path / "out" / "report.sarif"
    main([str(tmp_path), "-o", str(tmp_path / "out"), "--sarif", str(sarif_file), "--no-inject-ai", "--quiet"])
    assert sarif_file.is_file()
