"""
Tests for Skilly v2.0.0 features:
- True incremental SHA-256 per-file caching & version invalidation
- Cross-file symbol resolution & builtin call noise filtering
- Custom cluster prefix routing
- pyproject.toml [tool.skilly] configuration loading
- Machine-readable skills.json generation
- Betweenness centrality, coupling metrics, and orphan file detection
- CLI v2.0 flags: --init, --diff, --fail-on-doc-coverage
"""

import json
from pathlib import Path
import pytest
from skilly_core import __version__
from skilly_core.analyzer import ProjectAnalyzer
from skilly_core.cache import AnalysisCache, CACHE_VERSION
from skilly_core.cli import main
from skilly_core.config import SkillyConfig


def test_version_is_2_0_0():
    assert __version__ == "2.0.0"


def test_pyproject_tool_skilly_config_loading(tmp_path: Path):
    (tmp_path / "pyproject.toml").write_text(
        """
[project]
name = "demo-proj"

[tool.skilly]
max_file_size_kb = 256
fail_on_cycles = true
min_doc_coverage = 40.0
inject_ai = false
custom_clusters = { "src/api" = "API Gateway" }
""",
        encoding="utf-8",
    )
    cfg = SkillyConfig.load(tmp_path)
    assert cfg.max_file_size_kb == 256
    assert cfg.fail_on_cycles is True
    assert cfg.min_doc_coverage == 40.0
    assert cfg.inject_ai is False
    assert cfg.custom_clusters == {"src/api": "API Gateway"}


def test_incremental_cache_hits_and_invalidation(tmp_path: Path):
    app_file = tmp_path / "app.py"
    app_file.write_text(
        'def greet(name: str) -> str:\n    """Return greeting."""\n    return f"hi {name}"\n',
        encoding="utf-8",
    )

    cfg = SkillyConfig(use_cache=True, inject_ai=False)
    analyzer = ProjectAnalyzer(tmp_path, config=cfg)
    res1 = analyzer.analyze()
    assert any(s.name == "greet" for s in res1.skills)

    cache_file = tmp_path / ".skilly_cache" / "extraction_cache.json"
    assert cache_file.is_file()
    cache_data = json.loads(cache_file.read_text(encoding="utf-8"))
    assert cache_data["_meta"]["version"] == CACHE_VERSION
    assert "app.py" in cache_data

    # Second run hits cache and returns identical skills
    analyzer2 = ProjectAnalyzer(tmp_path, config=cfg)
    res2 = analyzer2.analyze()
    assert [s.id for s in res1.skills] == [s.id for s in res2.skills]

    # Modify file -> cache misses and picks up new symbol
    app_file.write_text(
        'def greet(name: str) -> str:\n    """Return greeting."""\n    return f"hi {name}"\n\ndef farewell() -> str:\n    """Say goodbye."""\n    return "bye"\n',
        encoding="utf-8",
    )
    analyzer3 = ProjectAnalyzer(tmp_path, config=cfg)
    res3 = analyzer3.analyze()
    assert any(s.name == "farewell" for s in res3.skills)


def test_symbol_resolution_eliminates_builtin_noise(tmp_path: Path):
    (tmp_path / "helpers.py").write_text(
        'def normalize(text: str) -> str:\n    """Normalize string."""\n    return text.strip().lower()\n',
        encoding="utf-8",
    )
    (tmp_path / "main.py").write_text(
        """from helpers import normalize

def process_items(items: list) -> list:
    \"\"\"Process list of strings.\"\"\"
    out = []
    for x in items:
        if isinstance(x, str) and len(x) > 0:
            out.append(normalize(x))
    return out
""",
        encoding="utf-8",
    )

    analyzer = ProjectAnalyzer(tmp_path, config=SkillyConfig(use_cache=False, inject_ai=False))
    res = analyzer.analyze()

    node_labels = {n.label for n in res.nodes}
    # Builtins & stdlib methods must NOT pollute nodes
    for noisy in ("append", "len", "isinstance", "str", "strip", "lower"):
        assert noisy not in node_labels

    # Real call edge from process_items -> normalize must exist
    call_edges = [(e.source, e.target) for e in res.edges if e.type.value == "calls"]
    assert ("main.py:process_items", "helpers.py:normalize") in call_edges


def test_custom_clusters_and_coupling_metrics(tmp_path: Path):
    api_dir = tmp_path / "src" / "api"
    api_dir.mkdir(parents=True)
    (api_dir / "routes.py").write_text(
        'def get_users():\n    """List users."""\n    return []\n',
        encoding="utf-8",
    )
    (tmp_path / "orphan_mod.py").write_text(
        'def unused_helper():\n    """Unused helper."""\n    return 1\n',
        encoding="utf-8",
    )

    cfg = SkillyConfig(
        use_cache=False,
        inject_ai=False,
        custom_clusters={"src/api": "API Gateway"},
    )
    analyzer = ProjectAnalyzer(tmp_path, config=cfg)
    res = analyzer.analyze()

    assert "API Gateway" in res.clusters
    assert any("routes.py" in nid for nid in res.clusters["API Gateway"])
    assert "orphan_mod.py" in res.orphan_files
    assert "density" in res.coupling_metrics
    assert "avg_fan_in" in res.coupling_metrics


def test_skills_json_and_cli_init_diff_and_doc_gate(tmp_path: Path, capsys):
    # 1. --init creates .skilly.json
    main([str(tmp_path), "--init", "--quiet"])
    cfg_path = tmp_path / ".skilly.json"
    assert cfg_path.is_file()

    # 2. Write a file with undocumented functions, test --fail-on-doc-coverage
    (tmp_path / "mod.py").write_text("def a():\n    return 1\n\ndef b():\n    return 2\n", encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        main([str(tmp_path), "--fail-on-doc-coverage", "80", "--no-inject-ai", "--quiet"])
    assert exc.value.code == 2

    # 3. Generate baseline skills.json
    out_dir = tmp_path / "out"
    main([str(tmp_path), "-o", str(out_dir), "--no-inject-ai", "--quiet"])
    skills_json_path = out_dir / "skills.json"
    assert skills_json_path.is_file()
    sj = json.loads(skills_json_path.read_text(encoding="utf-8"))
    assert sj["schema_version"] == "2.0.0"
    assert "skills" in sj
    assert "health" in sj

    # 4. Add a new function and run --diff against baseline
    (tmp_path / "mod.py").write_text(
        'def a():\n    return 1\n\ndef b():\n    return 2\n\ndef c():\n    """New documented fn."""\n    return 3\n',
        encoding="utf-8",
    )
    capsys.readouterr()  # clear buffer
    main([str(tmp_path), "-o", str(out_dir), "--diff", str(skills_json_path), "--json-summary", "--no-inject-ai", "--quiet"])
    captured = capsys.readouterr()
    summary_data = json.loads(captured.out)
    assert summary_data["version"] == "2.0.0"
    assert summary_data["diff"]["skills_delta"] == 1
    assert "skill:mod.py:c" in summary_data["diff"]["skills_added"]


def test_universal_polyglot_regex_fallback_without_treesitter(monkeypatch):
    import skilly_core.extractors.universal_engine as ue

    monkeypatch.setattr(ue, "HAVE_TSLP", False)
    fixture_dir = Path(__file__).parent / "fixtures" / "sample_polyglot_app"
    extractor = ue.UniversalPolyglotExtractor(fixture_dir)
    files = list(fixture_dir.glob("*.*"))
    skills, nodes, edges = extractor.extract(files)

    skill_names = [s.name for s in skills]
    assert "Point3D" in skill_names
    assert "calculate_distance" in skill_names
    assert "PriceCalculator" in skill_names
    assert "calculate_discount" in skill_names
    assert "TokenVault" in skill_names
    assert "deposit" in skill_names
    assert any("catalog/items" in name for name in skill_names)
