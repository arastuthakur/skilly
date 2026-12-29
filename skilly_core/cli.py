"""
Command-line interface for Skilly.
Usage:
    skilly [projectname_or_path] [options]
    skilly .
    skilly my-project --serve
"""

import argparse
import json
import os
import sys
import time
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from typing import Any, Dict, Optional

# Ensure UTF-8 output encoding on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from skilly_core import __version__
from skilly_core.analyzer import ProjectAnalyzer

# Try importing rich for premium terminal styling
try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.progress import Progress, SpinnerColumn, TextColumn
    HAVE_RICH = True
    # If legacy windows console without utf-8, use safe console
    console = Console(highlight=False)
except ImportError:
    HAVE_RICH = False
    console = None


def print_banner():
    if HAVE_RICH:
        banner = (
            "[bold cyan]>> Skilly[/bold cyan] [dim]v" + __version__ + "[/dim]\n"
            "[italic white]Autonomous LLM-free Codebase to Skills.md & Knowledge Graph Synthesizer[/italic white]"
        )
        try:
            console.print(Panel(banner, border_style="cyan", padding=(0, 2)))
        except Exception:
            print(f">> Skilly v{__version__}")
    else:
        print(f"=== Skilly v{__version__} ===")
        print("Autonomous LLM-free Codebase to Skills.md & Knowledge Graph Synthesizer\n")


def main(args: Optional[list] = None):
    parser = argparse.ArgumentParser(
        prog="skilly",
        description="Convert any codebase into skills.md and an interactive knowledge graph without LLMs.",
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=".",
        help="Target project directory or name (default: current directory '.')",
    )
    parser.add_argument(
        "-o",
        "--output",
        "--output-dir",
        dest="output_dir",
        default=None,
        help="Output directory for generated artifacts (default: target project directory)",
    )
    parser.add_argument(
        "--serve",
        action="store_true",
        help="Start a local web server and open the interactive knowledge graph in browser",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8765,
        help="Port for local server when using --serve (default: 8765)",
    )
    parser.add_argument(
        "--watch",
        action="store_true",
        help="Watch target directory for file changes and regenerate artifacts automatically",
    )
    parser.add_argument(
        "--diff",
        dest="diff_baseline",
        default=None,
        help="Compare current analysis against a baseline skills.json or knowledge_graph.json",
    )
    parser.add_argument(
        "--init",
        action="store_true",
        help="Initialize a starter .skilly.json configuration file in the target directory",
    )
    parser.add_argument(
        "--mcp",
        action="store_true",
        help="Start a zero-dependency stdio MCP (Model Context Protocol) server for AI coding agents",
    )
    parser.add_argument(
        "--impact",
        dest="impact_target",
        default=None,
        help="Compute direct dependents and transitive blast radius for a symbol or file",
    )
    parser.add_argument(
        "--query",
        dest="query_text",
        default=None,
        help="Search extracted skills and capabilities by keyword",
    )
    parser.add_argument(
        "--path",
        nargs=2,
        metavar=("SOURCE", "TARGET"),
        dest="path_pair",
        default=None,
        help="Trace shortest dependency path between two symbols or files",
    )
    parser.add_argument(
        "--sarif",
        dest="sarif_path",
        default=None,
        help="Write a SARIF v2.1.0 diagnostics report to the specified file path",
    )
    parser.add_argument(
        "-c",
        "--config",
        dest="config_path",
        default=None,
        help="Path to .skilly.json, .skilly.yaml, or pyproject.toml configuration file",
    )
    parser.add_argument(
        "--fail-on-grade",
        dest="fail_on_grade",
        default=None,
        help="Fail (exit code 2) if Architecture Health Grade is below threshold (e.g. B, C)",
    )
    parser.add_argument(
        "--fail-on-cycles",
        action="store_true",
        help="Fail (exit code 2) if circular dependency cycles are detected",
    )
    parser.add_argument(
        "--fail-on-doc-coverage",
        dest="fail_on_doc_coverage",
        type=float,
        default=None,
        help="Fail (exit code 2) if documentation coverage percentage is below threshold",
    )
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Bypass incremental cache and perform full fresh scan",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=None,
        help="Number of worker threads for parallel extraction",
    )
    parser.add_argument(
        "--json-summary",
        action="store_true",
        help="Output machine-readable JSON analysis summary to stdout",
    )
    parser.add_argument(
        "--skills-only",
        action="store_true",
        help="Generate only skills.md and skills.json",
    )
    parser.add_argument(
        "--graph-only",
        action="store_true",
        help="Generate only knowledge graph artifacts",
    )
    parser.add_argument(
        "--inject-ai",
        dest="inject_ai",
        action="store_true",
        default=None,
        help="Auto-inject Skilly context into Claude, Copilot, Cursor, Antigravity, etc. (enabled by default)",
    )
    parser.add_argument(
        "--no-inject-ai",
        dest="no_inject_ai",
        action="store_true",
        help="Disable auto-injection into AI assistants",
    )
    parser.add_argument(
        "--ai-targets",
        dest="ai_targets",
        default=None,
        help="Comma-separated list of AI assistants to target (e.g., 'claude,copilot,cursor,antigravity,codex')",
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="Run silently without progress banners",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show extended diagnostics such as orphan files and coupling metrics",
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"skilly {__version__}",
    )

    parsed_args = parser.parse_args(args)

    target_path = Path(parsed_args.target).resolve()
    if not target_path.exists():
        msg = f"Error: Target path does not exist: {target_path}"
        if HAVE_RICH:
            console.print(f"[bold red]{msg}[/bold red]")
        else:
            print(msg, file=sys.stderr)
        sys.exit(1)

    # Load enterprise config
    from skilly_core.config import SkillyConfig

    # Handle --init before running analysis
    if parsed_args.init:
        cfg_out = target_path / ".skilly.json"
        if cfg_out.exists():
            msg = f".skilly.json already exists at: {cfg_out}"
            if HAVE_RICH:
                console.print(f"[yellow]{msg}[/yellow]")
            else:
                print(msg)
            return
        starter = SkillyConfig()
        cfg_out.write_text(json.dumps(starter.to_dict(), indent=2) + "\n", encoding="utf-8")
        msg = f"[OK] Created starter configuration at: {cfg_out}"
        if HAVE_RICH:
            console.print(f"[bold green]{msg}[/bold green]")
        else:
            print(msg)
        return

    config = SkillyConfig.load(target_path, explicit_config_path=parsed_args.config_path)
    if parsed_args.no_cache:
        config.use_cache = False
    if parsed_args.workers:
        config.max_workers = parsed_args.workers
    if parsed_args.fail_on_grade:
        config.fail_on_grade = parsed_args.fail_on_grade
    if parsed_args.fail_on_cycles:
        config.fail_on_cycles = True
    if parsed_args.fail_on_doc_coverage is not None:
        config.min_doc_coverage = parsed_args.fail_on_doc_coverage
    if parsed_args.no_inject_ai:
        config.inject_ai = False
    elif parsed_args.inject_ai:
        config.inject_ai = True
    if parsed_args.ai_targets:
        config.ai_targets = [t.strip() for t in parsed_args.ai_targets.split(",")]

    # Handle --mcp stdio server mode before printing any banners to stdout
    if parsed_args.mcp:
        from skilly_core.mcp_server import SkillyMCPServer
        SkillyMCPServer(target_path, config=config).serve_stdio()
        return

    is_query_mode = bool(parsed_args.impact_target or parsed_args.query_text or parsed_args.path_pair)

    if not parsed_args.quiet and not parsed_args.json_summary and not is_query_mode:
        print_banner()
        if HAVE_RICH:
            console.print(f"[bold green][*] Analyzing project:[/bold green] [yellow]{target_path}[/yellow]")
        else:
            print(f"[*] Analyzing project: {target_path}")

    # Run analysis with config
    analyzer = ProjectAnalyzer(target_path, config=config)

    if HAVE_RICH and not parsed_args.quiet and not parsed_args.json_summary and not is_query_mode:
        with Progress(
            SpinnerColumn(style="cyan"),
            TextColumn("[progress.description]{task.description}"),
            transient=True,
        ) as progress:
            task = progress.add_task("Parsing ASTs, manifests, routes, and call graphs...", total=None)
            result = analyzer.analyze()
            progress.update(task, description="Building knowledge graph & PageRank topology...")
    else:
        result = analyzer.analyze()

    # Handle read-only query modes (--impact, --query, --path)
    if is_query_mode:
        engine = getattr(analyzer, "last_engine", None)
        if parsed_args.impact_target:
            impact = engine.compute_impact(parsed_args.impact_target) if engine else {"found": False}
            if parsed_args.json_summary:
                print(json.dumps(impact, indent=2))
            elif not impact.get("found"):
                print(f"No symbol or file matched '{parsed_args.impact_target}'.")
            else:
                node = impact["node"]
                print(f"Impact Analysis for {node['label']} ({node['id']}):")
                print(f"  PageRank: {node['importance_score']} | Betweenness: {node.get('betweenness_centrality', 0)}")
                print(f"  Direct Inbound ({len(impact['direct_inbound'])}): {', '.join(x['label'] for x in impact['direct_inbound'][:10]) or 'None'}")
                print(f"  Direct Outbound ({len(impact['direct_outbound'])}): {', '.join(x['label'] for x in impact['direct_outbound'][:10]) or 'None'}")
                print(f"  Transitive Blast Radius: {impact['blast_radius_count']} upstream nodes")
                for item in impact["blast_radius"][:15]:
                    print(f"    [hop {item['hops']}] {item['label']} ({item['id']})")
            return

        if parsed_args.query_text:
            q = parsed_args.query_text.lower().strip()
            matches = [
                s.to_dict() for s in result.skills
                if q in " ".join([s.id, s.name, s.description, s.location, " ".join(s.tags)]).lower()
            ]
            if parsed_args.json_summary:
                print(json.dumps({"query": parsed_args.query_text, "count": len(matches), "skills": matches}, indent=2))
            else:
                print(f"Found {len(matches)} skills matching '{parsed_args.query_text}':")
                for m in matches[:25]:
                    print(f"  * [{m['category']}] {m['name']} ({m['location']}) - {m['description']}")
            return

        if parsed_args.path_pair:
            src, dst = parsed_args.path_pair
            path_res = engine.find_dependency_path(src, dst) if engine else {"found": False}
            if parsed_args.json_summary:
                print(json.dumps(path_res, indent=2))
            elif not path_res.get("found"):
                print(f"No directed dependency path found from '{src}' to '{dst}'.")
            else:
                chain = " -> ".join(f"{step['label']} ({step['edge_to_next']})" if step["edge_to_next"] else step["label"] for step in path_res["path"])
                print(f"Shortest Path ({path_res['hops']} hops): {chain}")
            return

    # Compute optional architectural diff against baseline BEFORE overwriting artifacts
    diff_report: Optional[Dict[str, Any]] = None
    if parsed_args.diff_baseline:
        diff_report = _compute_baseline_diff(Path(parsed_args.diff_baseline).resolve(), result)

    # Determine what to write
    out_dir = Path(parsed_args.output_dir).resolve() if parsed_args.output_dir else target_path

    if parsed_args.skills_only:
        written = analyzer.write_artifacts(result, output_dir=out_dir, include_skills=True, include_graph=False)
    elif parsed_args.graph_only:
        written = analyzer.write_artifacts(result, output_dir=out_dir, include_skills=False, include_graph=True)
    else:
        written = analyzer.write_artifacts(result, output_dir=out_dir, include_skills=True, include_graph=True)

    if parsed_args.sarif_path:
        from skilly_core.generators.sarif_generator import SARIFGenerator
        sarif_out = Path(parsed_args.sarif_path).resolve()
        sarif_out.parent.mkdir(parents=True, exist_ok=True)
        sarif_out.write_text(SARIFGenerator().generate(result), encoding="utf-8")
        written["sarif"] = sarif_out

    core_artifacts = {k: v for k, v in written.items() if not k.startswith("ai:")}
    ai_artifacts = {k[3:]: v for k, v in written.items() if k.startswith("ai:")}

    # Output Summary Table
    if not parsed_args.quiet and not parsed_args.json_summary:
        summary = result.summary
        if HAVE_RICH:
            table = Table(title="[bold cyan]Analysis & Graph Summary[/bold cyan]", border_style="dim")
            table.add_column("Category", style="cyan")
            health = getattr(result, "health", None)
            if health:
                grade_color = "green" if "A" in health.grade else ("yellow" if "B" in health.grade else "red")
                table.add_row("Architecture Health", f"[{grade_color}]{health.grade} ({health.score}/100)[/{grade_color}] - {health.summary_text}")

            table.add_row("Files Scanned", f"{summary.total_files} files ({summary.total_lines:,} lines)")
            table.add_row("Languages", ", ".join(f"{k} ({v})" for k, v in summary.languages.items()) or "Generic")
            table.add_row("Frameworks", ", ".join(summary.frameworks) or "Standard Library")
            table.add_row("Skills Extracted", f"[bold green]{len(result.skills)}[/bold green]")
            table.add_row("Graph Nodes", f"{summary.total_nodes} nodes")
            table.add_row("Graph Edges", f"{summary.total_edges} relations")
            table.add_row("Architectural Clusters", f"{len(result.clusters)} clusters")
            if result.circular_dependencies:
                table.add_row("Circular References", f"[bold yellow]{len(result.circular_dependencies)} detected[/bold yellow]")
            else:
                table.add_row("Circular References", "[green]None (Acyclic)[/green]")

            if parsed_args.verbose:
                cm = result.coupling_metrics or {}
                table.add_row("Coupling Density", f"{cm.get('density', 0)} (avg fan-in {cm.get('avg_fan_in', 0)}, fan-out {cm.get('avg_fan_out', 0)})")
                table.add_row("Orphan Source Files", f"{len(result.orphan_files)}")
                table.add_row("Untested Modules", f"{len(result.untested_modules)}")
                table.add_row("Risk Hotspots", f"{len(result.hotspots)}")

            console.print(table)

            if diff_report:
                console.print("\n[bold cyan][DIFF] Architectural Delta vs Baseline:[/bold cyan]")
                console.print(
                    f"  * Skills: {diff_report['skills_delta']:+d} "
                    f"(+{len(diff_report['skills_added'])} / -{len(diff_report['skills_removed'])})"
                )
                console.print(f"  * Graph Nodes: {diff_report['nodes_delta']:+d} | Edges: {diff_report['edges_delta']:+d}")
                if diff_report.get("health_score_delta") is not None:
                    console.print(f"  * Health Score Delta: {diff_report['health_score_delta']:+d}")

            console.print("\n[bold green][OK] Successfully Generated Core Artifacts:[/bold green]")
            for key, path in core_artifacts.items():
                console.print(f"  * [bold cyan]{path.name}[/bold cyan] -> [dim]{path}[/dim]")

            if ai_artifacts:
                console.print("\n[bold magenta][AI] Autonomously Injected Context into AI Assistants:[/bold magenta]")
                for tool_name, path in ai_artifacts.items():
                    console.print(f"  * [bold white]{tool_name}[/bold white] -> [dim]{path}[/dim]")

            console.print(f"\n[dim]Synthesized by Skilly v{__version__}[/dim]")
        else:
            print("\nAnalysis Summary:")
            print(f"- Files Scanned: {summary.total_files}")
            print(f"- Skills Cataloged: {len(result.skills)}")
            print(f"- Knowledge Graph: {summary.total_nodes} nodes, {summary.total_edges} edges")
            if diff_report:
                print(f"- Diff vs Baseline: nodes {diff_report['nodes_delta']:+d}, edges {diff_report['edges_delta']:+d}, skills {diff_report['skills_delta']:+d}")
            print("\nGenerated Artifacts:")
            for key, path in core_artifacts.items():
                print(f"  * {path.name} -> {path}")
            if ai_artifacts:
                print("\nInjected AI Assistant Instructions:")
                for tool_name, path in ai_artifacts.items():
                    print(f"  * {tool_name} -> {path}")
            print(f"\nSynthesized by Skilly v{__version__}")

    # Output JSON summary if requested (e.g. for CI pipelines or scripts)
    if parsed_args.json_summary:
        payload = {
            "version": __version__,
            "summary": result.summary.to_dict(),
            "health": result.health.to_dict(),
            "coupling_metrics": result.coupling_metrics,
            "orphan_files": result.orphan_files,
            "untested_modules": result.untested_modules,
            "hotspots": result.hotspots,
            "artifacts": {k: str(v) for k, v in written.items()},
        }
        if diff_report is not None:
            payload["diff"] = diff_report
        print(json.dumps(payload, indent=2))

    # CI Quality Gate Check
    if config.fail_on_cycles and result.circular_dependencies:
        msg = f"CI Quality Gate Failed: {len(result.circular_dependencies)} circular dependency cycles detected."
        if HAVE_RICH:
            console.print(f"\n[bold red][FAIL][/bold red] {msg}")
        else:
            print(f"\n[FAIL] {msg}", file=sys.stderr)
        sys.exit(2)

    if config.min_doc_coverage > 0 and result.health.doc_coverage_percent < config.min_doc_coverage:
        msg = (
            f"CI Quality Gate Failed: Documentation coverage {result.health.doc_coverage_percent:.1f}% "
            f"is below required {config.min_doc_coverage:.1f}%."
        )
        if HAVE_RICH:
            console.print(f"\n[bold red][FAIL][/bold red] {msg}")
        else:
            print(f"\n[FAIL] {msg}", file=sys.stderr)
        sys.exit(2)

    if config.fail_on_grade:
        threshold = config.fail_on_grade.upper()
        # Grade hierarchy: A+ > A > B > C > D
        grades = ["D", "C", "B", "A", "A+"]
        current_idx = grades.index(result.health.grade) if result.health.grade in grades else 0
        thresh_idx = grades.index(threshold) if threshold in grades else 2
        if current_idx < thresh_idx:
            msg = f"CI Quality Gate Failed: Architecture grade '{result.health.grade}' is below required '{threshold}'."
            if HAVE_RICH:
                console.print(f"\n[bold red][FAIL][/bold red] {msg}")
            else:
                print(f"\n[FAIL] {msg}", file=sys.stderr)
            sys.exit(2)

    # Handle --watch mode
    if parsed_args.watch:
        _run_watch_loop(analyzer, out_dir, parsed_args, config)
        return

    # Handle --serve
    if parsed_args.serve and "graph_html" in written:
        html_file = written["graph_html"]
        serve_dir = html_file.parent
        port = parsed_args.port

        class QuietHandler(SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=str(serve_dir), **kwargs)
            def log_message(self, format, *args):
                pass  # suppress request logging

        url = f"http://localhost:{port}/{html_file.name}"
        if HAVE_RICH:
            console.print(f"\n[bold green]>> Serving interactive Knowledge Graph at:[/bold green] [underline cyan]{url}[/underline cyan]")
            console.print("[dim]Press Ctrl+C to stop the server.[/dim]")
        else:
            print(f"\nServing interactive Knowledge Graph at: {url}")
            print("Press Ctrl+C to stop.")

        webbrowser.open(url)
        try:
            httpd = HTTPServer(("localhost", port), QuietHandler)
            httpd.serve_forever()
        except KeyboardInterrupt:
            if HAVE_RICH:
                console.print("\n[yellow]Server stopped.[/yellow]")
            else:
                print("\nServer stopped.")


def _compute_baseline_diff(baseline_path: Path, current_result: Any) -> Dict[str, Any]:
    """Compare current analysis result against a baseline JSON artifact."""
    if not baseline_path.is_file():
        return {
            "error": f"Baseline file not found: {baseline_path}",
            "skills_delta": 0,
            "nodes_delta": 0,
            "edges_delta": 0,
            "skills_added": [],
            "skills_removed": [],
        }
    try:
        base_data = json.loads(baseline_path.read_text(encoding="utf-8", errors="ignore"))
    except Exception as exc:
        return {
            "error": f"Failed to parse baseline JSON: {exc}",
            "skills_delta": 0,
            "nodes_delta": 0,
            "edges_delta": 0,
            "skills_added": [],
            "skills_removed": [],
        }

    base_summary = base_data.get("summary") or base_data.get("project") or {}
    base_skills_raw = base_data.get("skills", [])
    base_skill_ids = {s.get("id") for s in base_skills_raw if isinstance(s, dict) and s.get("id")}
    curr_skill_ids = {s.id for s in current_result.skills}

    added = sorted(curr_skill_ids - base_skill_ids) if base_skill_ids else []
    removed = sorted(base_skill_ids - curr_skill_ids) if base_skill_ids else []

    base_total_skills = base_summary.get("total_skills", len(base_skill_ids))
    base_total_nodes = base_summary.get("total_nodes", len(base_data.get("nodes", [])))
    base_total_edges = base_summary.get("total_edges", len(base_data.get("edges", [])))
    base_health_score = (base_data.get("health") or {}).get("score")

    return {
        "baseline": str(baseline_path),
        "skills_delta": len(current_result.skills) - base_total_skills,
        "nodes_delta": current_result.summary.total_nodes - base_total_nodes,
        "edges_delta": current_result.summary.total_edges - base_total_edges,
        "health_score_delta": (
            current_result.health.score - base_health_score if base_health_score is not None else None
        ),
        "cycles_delta": len(current_result.circular_dependencies) - len(base_data.get("circular_dependencies", [])),
        "skills_added": added,
        "skills_removed": removed,
    }


def _snapshot_mtimes(analyzer: ProjectAnalyzer) -> Dict[str, int]:
    """Capture mtime_ns snapshot of all tracked source files."""
    snap: Dict[str, int] = {}
    for p in analyzer.scan_files():
        try:
            snap[str(p)] = p.stat().st_mtime_ns
        except Exception:
            pass
    return snap


def _run_watch_loop(analyzer: ProjectAnalyzer, out_dir: Path, parsed_args: Any, config: Any) -> None:
    """Poll project files and regenerate artifacts on detected changes."""
    interval = max(0.5, float(getattr(config, "watch_interval", 1.5)))
    if not parsed_args.quiet:
        msg = f"[WATCH] Watching {analyzer.target_dir} every {interval:.1f}s (Ctrl+C to stop)..."
        if HAVE_RICH:
            console.print(f"\n[bold cyan]{msg}[/bold cyan]")
        else:
            print(f"\n{msg}")

    last_snap = _snapshot_mtimes(analyzer)
    try:
        while True:
            time.sleep(interval)
            curr_snap = _snapshot_mtimes(analyzer)
            if curr_snap != last_snap:
                last_snap = curr_snap
                result = analyzer.analyze()
                if parsed_args.skills_only:
                    analyzer.write_artifacts(result, output_dir=out_dir, include_skills=True, include_graph=False)
                elif parsed_args.graph_only:
                    analyzer.write_artifacts(result, output_dir=out_dir, include_skills=False, include_graph=True)
                else:
                    analyzer.write_artifacts(result, output_dir=out_dir, include_skills=True, include_graph=True)
                if not parsed_args.quiet:
                    msg = f"[WATCH] Regenerated artifacts ({len(result.skills)} skills, {result.summary.total_nodes} nodes)."
                    if HAVE_RICH:
                        console.print(f"[green]{msg}[/green]")
                    else:
                        print(msg)
    except KeyboardInterrupt:
        if not parsed_args.quiet:
            if HAVE_RICH:
                console.print("\n[yellow]Watch stopped.[/yellow]")
            else:
                print("\nWatch stopped.")


if __name__ == "__main__":
    main()
