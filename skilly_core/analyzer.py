"""
Core Analyzer Orchestrator for Skilly.
Walks codebase, coordinates AST and manifest extractors, runs graph engine,
and generates skills.md, knowledge_graph.html, knowledge_graph.json, and knowledge_graph.md.
Purely deterministic, zero LLM dependencies.
"""

import fnmatch
import json
import os
import re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import threading
from typing import Dict, List, Optional, Set, Tuple
from skilly_core.cache import AnalysisCache
from skilly_core.config import SkillyConfig
from skilly_core.extractors.manifest_extractor import ManifestExtractor
from skilly_core.extractors.python_extractor import PythonASTExtractor
from skilly_core.extractors.javascript_extractor import JavaScriptExtractor
from skilly_core.extractors.polyglot_extractor import PolyglotExtractor
from skilly_core.extractors.universal_engine import UniversalPolyglotExtractor
from skilly_core.graph_engine import KnowledgeGraphEngine
from skilly_core.generators.skills_generator import SkillsGenerator
from skilly_core.generators.graph_markdown_generator import GraphMarkdownGenerator
from skilly_core.generators.html_visualizer import HTMLVisualizer
from skilly_core.models import (
    EdgeType,
    GraphEdge,
    GraphNode,
    NodeType,
    ProjectAnalysisResult,
    ProjectSummary,
    Skill,
)

DEFAULT_IGNORE_DIRS = {
    ".git",
    ".svn",
    ".hg",
    "node_modules",
    "venv",
    ".venv",
    "env",
    ".env",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    "dist",
    "build",
    "out",
    ".next",
    ".nuxt",
    "target",
    "obj",
    ".idea",
    ".vscode",
    "coverage",
    ".turbo",
    ".cache",
    "fixtures",
}

LANGUAGE_EXTENSIONS = {
    # Scripting & Web
    ".py": "Python",
    ".js": "JavaScript",
    ".jsx": "JavaScript (React)",
    ".ts": "TypeScript",
    ".tsx": "TypeScript (React)",
    ".html": "HTML",
    ".css": "CSS",
    ".scss": "SCSS",
    ".vue": "Vue",
    ".svelte": "Svelte",
    ".php": "PHP",
    ".rb": "Ruby",
    ".lua": "Lua",
    ".jl": "Julia",
    ".sh": "Shell",
    ".bash": "Bash",
    ".zsh": "Zsh",
    ".ps1": "PowerShell",
    # Systems & Native
    ".c": "C",
    ".h": "C Header",
    ".cpp": "C++",
    ".hpp": "C++ Header",
    ".cc": "C++",
    ".cxx": "C++",
    ".rs": "Rust",
    ".go": "Go",
    ".zig": "Zig",
    ".nim": "Nim",
    # Managed & Enterprise
    ".java": "Java",
    ".kt": "Kotlin",
    ".kts": "Kotlin Script",
    ".cs": "C#",
    ".scala": "Scala",
    ".swift": "Swift",
    ".dart": "Dart",
    # Functional & Dynamic
    ".ex": "Elixir",
    ".exs": "Elixir Script",
    ".erl": "Erlang",
    ".clj": "Clojure",
    ".hs": "Haskell",
    ".r": "R",
    # Schemas & Smart Contracts
    ".sol": "Solidity",
    ".sql": "SQL",
    ".graphql": "GraphQL",
    ".gql": "GraphQL",
    ".proto": "Protobuf",
    ".prisma": "Prisma",
}


class ProjectAnalyzer:
    """Orchestrates whole-project capability extraction and knowledge graph synthesis."""

    def __init__(self, target_dir: Path | str, config: Optional[SkillyConfig] = None):
        self.target_dir = Path(target_dir).resolve()
        if not self.target_dir.exists():
            raise FileNotFoundError(f"Target directory does not exist: {self.target_dir}")
        self.config = config or SkillyConfig.load(self.target_dir)
        self.cache = AnalysisCache(self.target_dir / self.config.cache_dir) if self.config.use_cache else None

    def scan_files(self) -> List[Path]:
        """Walks the directory and collects all relevant source and manifest files."""
        matched_files: List[Path] = []
        gitignore_patterns = self._load_gitignore() if self.config.respect_gitignore else []
        custom_ignores = set(self.config.ignore_patterns)

        ALLOWED_DOT_DIRS = {".github", ".circleci", ".gitlab", ".agents", ".claude"}

        for root, dirs, files in os.walk(self.target_dir):
            # Prune ignored directories in-place (preserve CI dirs like .github)
            dirs[:] = [
                d for d in dirs
                if d not in custom_ignores and d not in DEFAULT_IGNORE_DIRS and (not d.startswith(".") or d in ALLOWED_DOT_DIRS)
            ]

            for file in files:
                full_path = Path(root) / file
                rel_path = full_path.relative_to(self.target_dir)

                if self._is_ignored(rel_path, gitignore_patterns):
                    continue

                # File size guard (skip minified bundles or massive files)
                try:
                    size_kb = full_path.stat().st_size / 1024
                    if size_kb > self.config.max_file_size_kb:
                        continue
                except Exception:
                    pass

                matched_files.append(full_path)

        return matched_files

    def analyze(self) -> ProjectAnalysisResult:
        """Runs all extractors and graph algorithms to produce ProjectAnalysisResult."""
        files = self.scan_files()

        # 1. Summary Statistics
        languages: Dict[str, int] = defaultdict(int)
        total_lines = 0

        for f in files:
            ext = f.suffix.lower()
            if ext in LANGUAGE_EXTENSIONS:
                languages[LANGUAGE_EXTENSIONS[ext]] += 1
            try:
                with open(f, "rb") as fp:
                    lines = sum(1 for _ in fp)
                total_lines += lines
            except Exception:
                pass

        # 2. Extractors with incremental SHA-256 caching
        all_skills: List[Skill] = []
        all_nodes: List[GraphNode] = []
        all_edges: List[GraphEdge] = []

        uncached_files: List[Tuple[Path, str, str]] = []  # (path, rel_path, file_hash)
        for f in files:
            try:
                rel_path = str(f.relative_to(self.target_dir)).replace("\\", "/")
            except ValueError:
                rel_path = str(f).replace("\\", "/")

            if self.cache:
                file_hash = AnalysisCache.compute_file_hash(f)
                cached = self.cache.get_cached(rel_path, file_hash)
                if cached is not None:
                    c_skills, c_nodes, c_edges = cached
                    all_skills.extend(c_skills)
                    all_nodes.extend(c_nodes)
                    all_edges.extend(c_edges)
                    continue
                uncached_files.append((f, rel_path, file_hash))
            else:
                uncached_files.append((f, rel_path, ""))

        if uncached_files:
            thread_local = threading.local()

            def _get_extractors():
                if not hasattr(thread_local, "extractors"):
                    thread_local.extractors = [
                        ManifestExtractor(self.target_dir),
                        PythonASTExtractor(self.target_dir),
                        JavaScriptExtractor(self.target_dir),
                        PolyglotExtractor(self.target_dir),
                        UniversalPolyglotExtractor(self.target_dir),
                    ]
                return thread_local.extractors

            def _extract_single(item: Tuple[Path, str, str]):
                fpath, rpath, fhash = item
                f_skills: List[Skill] = []
                f_nodes: List[GraphNode] = []
                f_edges: List[GraphEdge] = []
                for ext in _get_extractors():
                    try:
                        s, n, e = ext.extract([fpath])
                        f_skills.extend(s)
                        f_nodes.extend(n)
                        f_edges.extend(e)
                    except Exception:
                        pass
                return rpath, fhash, f_skills, f_nodes, f_edges

            if self.config.parallel and len(uncached_files) > 20:
                workers = self.config.max_workers or min(8, max(2, os.cpu_count() or 4))
                with ThreadPoolExecutor(max_workers=workers) as executor:
                    for rpath, fhash, f_skills, f_nodes, f_edges in executor.map(_extract_single, uncached_files):
                        all_skills.extend(f_skills)
                        all_nodes.extend(f_nodes)
                        all_edges.extend(f_edges)
                        if self.cache and fhash:
                            self.cache.store(rpath, fhash, f_skills, f_nodes, f_edges)
            else:
                for item in uncached_files:
                    rpath, fhash, f_skills, f_nodes, f_edges = _extract_single(item)
                    all_skills.extend(f_skills)
                    all_nodes.extend(f_nodes)
                    all_edges.extend(f_edges)
                    if self.cache and fhash:
                        self.cache.store(rpath, fhash, f_skills, f_nodes, f_edges)

        # Save cache
        if self.cache:
            self.cache.save()

        # Deduplicate skills deterministically (merge richest descriptions/metadata)
        unique_skills: Dict[str, Skill] = {}
        for s in all_skills:
            if s.id not in unique_skills:
                unique_skills[s.id] = s
            else:
                existing = unique_skills[s.id]
                if len(s.description or "") > len(existing.description or ""):
                    unique_skills[s.id] = s
        all_skills = list(unique_skills.values())

        # Resolve cross-file call & inheritance edges to real internal nodes (eliminate builtin noise)
        all_edges = self._resolve_graph_symbols(all_nodes, all_edges)

        # Detect Frameworks from skills and dependencies
        frameworks = self._detect_frameworks(all_skills, all_nodes)

        # 3. Knowledge Graph Engine
        engine = KnowledgeGraphEngine()
        custom_clusters = getattr(self.config, "custom_clusters", None) or {}
        nodes, edges, clusters, hubs, cycles = engine.build_graph(
            all_nodes, all_edges, custom_clusters=custom_clusters
        )
        health = engine.compute_health_report(all_skills, clusters, cycles)
        orphan_files = engine.detect_orphan_files()
        coupling_metrics = engine.compute_coupling_metrics()
        untested_modules = engine.detect_untested_modules()
        hotspots = engine.detect_hotspots()
        self.last_engine = engine

        # Determine clean project name without exposing host directory names
        proj_name = self.target_dir.name or "Project"
        pyproject_file = self.target_dir / "pyproject.toml"
        package_json = self.target_dir / "package.json"
        if pyproject_file.exists():
            try:
                try:
                    import tomllib
                except ImportError:
                    import tomli as tomllib  # type: ignore
                pyproj_data = tomllib.loads(pyproject_file.read_text(encoding="utf-8"))
                found_name = pyproj_data.get("project", {}).get("name")
                if found_name:
                    proj_name = found_name
            except Exception:
                try:
                    m = re.search(r'name\s*=\s*["\']([^"\']+)["\']', pyproject_file.read_text(encoding="utf-8"))
                    if m:
                        proj_name = m.group(1)
                except Exception:
                    pass
        elif package_json.exists():
            try:
                pkg_data = json.loads(package_json.read_text(encoding="utf-8"))
                found_name = pkg_data.get("name")
                if found_name:
                    proj_name = found_name
            except Exception:
                pass

        summary = ProjectSummary(
            name=proj_name,
            root_path=".",
            languages=dict(languages),
            frameworks=frameworks,
            total_files=len(files),
            total_lines=total_lines,
            total_skills=len(all_skills),
            total_nodes=len(nodes),
            total_edges=len(edges),
        )

        return ProjectAnalysisResult(
            summary=summary,
            skills=all_skills,
            nodes=nodes,
            edges=edges,
            clusters=clusters,
            hubs=hubs,
            circular_dependencies=cycles,
            health=health,
            orphan_files=orphan_files,
            coupling_metrics=coupling_metrics,
            untested_modules=untested_modules,
            hotspots=hotspots,
        )

    def _resolve_graph_symbols(
        self, nodes: List[GraphNode], edges: List[GraphEdge]
    ) -> List[GraphEdge]:
        """Resolve bare call/inheritance targets to concrete internal nodes and drop builtin noise."""
        defined_ids: Set[str] = {n.id for n in nodes}
        node_by_id: Dict[str, GraphNode] = {n.id: n for n in nodes}
        label_to_ids: Dict[str, List[str]] = defaultdict(list)
        class_by_name: Dict[str, str] = {}

        for n in nodes:
            if n.type in (NodeType.CLASS, NodeType.DATA_MODEL, NodeType.FUNCTION, NodeType.ENDPOINT):
                label_to_ids[n.label].append(n.id)
                if "." in n.label:
                    label_to_ids[n.label.split(".")[-1]].append(n.id)
            if n.type in (NodeType.CLASS, NodeType.DATA_MODEL):
                class_by_name.setdefault(n.label, n.id)

        # Map file -> imported file paths
        file_imports: Dict[str, Set[str]] = defaultdict(set)
        for e in edges:
            if e.type == EdgeType.IMPORTS and e.source.startswith("file:") and e.target.startswith("file:"):
                src_fp = e.source[5:]
                tgt_fp = e.target[5:]
                file_imports[src_fp].add(tgt_fp)

        resolved_edges: List[GraphEdge] = []
        for e in edges:
            if e.type == EdgeType.INHERITS and e.target.startswith("class:"):
                cls_name = e.target[6:]
                if cls_name in class_by_name:
                    resolved_edges.append(
                        GraphEdge(
                            source=e.source,
                            target=class_by_name[cls_name],
                            type=e.type,
                            label=e.label,
                            weight=e.weight,
                        )
                    )
                else:
                    resolved_edges.append(e)
                continue

            if e.type == EdgeType.CALLS:
                if e.target in defined_ids:
                    resolved_edges.append(e)
                    continue

                # Try resolving against imported files or unique project symbol
                src_node = node_by_id.get(e.source)
                src_fp = src_node.file_path if src_node else None
                imported_fps = file_imports.get(src_fp, set()) if src_fp else set()

                target_sym = e.target
                # Handle "file.py:Class.method" or "file.py:Symbol.method"
                if ":" in target_sym and "." in target_sym.split(":", 1)[1]:
                    fp_part, sym_part = target_sym.split(":", 1)
                    method_only = sym_part.split(".")[-1]
                    cands = [
                        nid for nid in label_to_ids.get(method_only, [])
                        if node_by_id.get(nid) and node_by_id[nid].file_path == fp_part
                    ]
                    if len(cands) == 1:
                        resolved_edges.append(
                            GraphEdge(source=e.source, target=cands[0], type=e.type, label=e.label, weight=e.weight)
                        )
                        continue
                    # Link to the imported class/symbol itself if defined
                    base_sym_id = f"{fp_part}:{sym_part.split('.')[0]}"
                    if base_sym_id in defined_ids:
                        resolved_edges.append(
                            GraphEdge(source=e.source, target=base_sym_id, type=e.type, label=e.label, weight=e.weight)
                        )
                        continue

                candidates = label_to_ids.get(target_sym, [])
                if candidates:
                    # Prefer candidates in the same file or imported files
                    in_scope = [
                        cid for cid in candidates
                        if node_by_id[cid].file_path == src_fp or node_by_id[cid].file_path in imported_fps
                    ]
                    chosen = in_scope[0] if len(in_scope) == 1 else (candidates[0] if len(candidates) == 1 else None)
                    if chosen and chosen != e.source:
                        resolved_edges.append(
                            GraphEdge(source=e.source, target=chosen, type=e.type, label=e.label, weight=e.weight)
                        )
                # Drop unresolved bare builtin/external calls so they don't pollute graph with fake module nodes
                continue

            resolved_edges.append(e)

        return resolved_edges

    def write_artifacts(
        self,
        result: ProjectAnalysisResult,
        output_dir: Optional[Path | str] = None,
        skills_file: str = "skills.md",
        graph_html_file: str = "knowledge_graph.html",
        graph_json_file: str = "knowledge_graph.json",
        graph_md_file: str = "knowledge_graph.md",
        include_skills: bool = True,
        include_graph: bool = True,
        inject_ai: Optional[bool] = None,
    ) -> Dict[str, Path]:
        """Generates and writes artifacts selectively to the output directory."""
        out_path = Path(output_dir).resolve() if output_dir else self.target_dir
        out_path.mkdir(parents=True, exist_ok=True)

        paths: Dict[str, Path] = {}

        # 1. skills.md & skills.json
        if include_skills:
            skills_gen = SkillsGenerator()
            skills_content = skills_gen.generate(result)
            p_skills = out_path / skills_file
            p_skills.write_text(skills_content, encoding="utf-8")
            paths["skills_md"] = p_skills

            if getattr(self.config, "generate_skills_json", True):
                skills_json_name = getattr(self.config, "skills_json_filename", "skills.json")
                p_skills_json = out_path / skills_json_name
                p_skills_json.write_text(skills_gen.generate_json(result), encoding="utf-8")
                paths["skills_json"] = p_skills_json

        # 2-4. Knowledge Graph Artifacts
        if include_graph:
            html_gen = HTMLVisualizer()
            html_content = html_gen.generate(result)
            p_html = out_path / graph_html_file
            p_html.write_text(html_content, encoding="utf-8")
            paths["graph_html"] = p_html

            graph_data = {
                "summary": result.summary.to_dict(),
                "health": result.health.to_dict(),
                "coupling_metrics": result.coupling_metrics,
                "orphan_files": result.orphan_files,
                "untested_modules": result.untested_modules,
                "hotspots": result.hotspots,
                "nodes": [n.to_dict() for n in result.nodes],
                "edges": [e.to_dict() for e in result.edges],
                "clusters": result.clusters,
                "hubs": [h.to_dict() for h in result.hubs],
                "circular_dependencies": result.circular_dependencies,
            }
            p_json = out_path / graph_json_file
            p_json.write_text(json.dumps(graph_data, indent=2), encoding="utf-8")
            paths["graph_json"] = p_json

            md_gen = GraphMarkdownGenerator()
            graph_md_content = md_gen.generate(result)
            p_md = out_path / graph_md_file
            p_md.write_text(graph_md_content, encoding="utf-8")
            paths["graph_md"] = p_md

        # 5. AI Assistant Auto-Injection (Claude, Copilot, Cursor, Antigravity, Codex, Windsurf, Cline)
        should_inject = inject_ai if inject_ai is not None else getattr(self.config, "inject_ai", True)
        if should_inject and include_skills:
            from skilly_core.injectors.ai_injector import AIInjector
            targets = getattr(self.config, "ai_targets", ["all"])
            injector = AIInjector(targets=targets)
            target_injection_dir = out_path if output_dir else self.target_dir
            injected = injector.inject_all(target_injection_dir, result)
            for k, p in injected.items():
                paths[f"ai:{k}"] = p

        return paths

    def _load_gitignore(self) -> List[str]:
        gi = self.target_dir / ".gitignore"
        patterns = []
        if gi.exists():
            try:
                for line in gi.read_text(encoding="utf-8", errors="ignore").splitlines():
                    line = line.strip()
                    if line and not line.startswith("#"):
                        patterns.append(line.rstrip("/"))
            except Exception:
                pass
        return patterns

    def _is_ignored(self, rel_path: Path, patterns: List[str]) -> bool:
        rel_str = str(rel_path).replace("\\", "/")
        parts = rel_path.parts
        for p in patterns:
            p_clean = p.rstrip("/")
            if p.startswith("/"):
                p_match = p.lstrip("/")
                if fnmatch.fnmatch(rel_str, p_match) or fnmatch.fnmatch(rel_str, f"{p_match}/*"):
                    return True
            elif "/" in p:
                if (fnmatch.fnmatch(rel_str, p_clean) or
                    fnmatch.fnmatch(rel_str, f"{p_clean}/*") or
                    fnmatch.fnmatch(rel_str, f"*/{p_clean}/*") or
                    fnmatch.fnmatch(rel_str, f"*/{p_clean}")):
                    return True
            else:
                if any(fnmatch.fnmatch(part, p_clean) for part in parts):
                    return True
                if fnmatch.fnmatch(rel_str, p_clean):
                    return True
        return False

    def _detect_frameworks(self, skills: List[Skill], nodes: List[GraphNode]) -> List[str]:
        detected = set()
        from skilly_core.models import NodeType
        dep_labels = {n.label.lower() for n in nodes if getattr(n, "type", None) == NodeType.DEPENDENCY}
        dep_ids = {n.id.lower() for n in nodes if getattr(n, "type", None) == NodeType.DEPENDENCY}
        skill_tags = {t.lower() for s in skills for t in s.tags}

        # Tag-based framework triggers (explicitly labeled by AST extractors)
        tag_frameworks = {
            "fastapi": "FastAPI",
            "flask": "Flask",
            "django": "Django",
            "express": "Express.js",
            "nextjs": "Next.js",
            "next": "Next.js",
            "react": "React",
            "vue": "Vue",
            "svelte": "Svelte",
            "gin": "Gin (Go)",
            "spring": "Spring Boot",
            "click": "Click CLI",
            "typer": "Typer CLI",
            "pydantic": "Pydantic",
            "sqlalchemy": "SQLAlchemy",
            "prisma": "Prisma ORM",
            "docker": "Docker",
            "make": "Make",
            "cmake": "CMake",
            "pytest": "Pytest",
            "jest": "Jest",
            "vitest": "Vitest",
            "mocha": "Mocha",
        }
        for tag, name in tag_frameworks.items():
            if tag in skill_tags:
                detected.add(name)

        # Manifest dependency triggers (exact package names)
        dep_frameworks = {
            "fastapi": "FastAPI",
            "starlette": "Starlette",
            "uvicorn": "Uvicorn",
            "flask": "Flask",
            "django": "Django",
            "tornado": "Tornado",
            "sanic": "Sanic",
            "litestar": "Litestar",
            "express": "Express.js",
            "fastify": "Fastify",
            "koa": "Koa",
            "@nestjs/core": "NestJS",
            "nestjs": "NestJS",
            "next": "Next.js",
            "react": "React",
            "vue": "Vue",
            "svelte": "Svelte",
            "@angular/core": "Angular",
            "angular": "Angular",
            "gin": "Gin (Go)",
            "gin-gonic/gin": "Gin (Go)",
            "github.com/gin-gonic/gin": "Gin (Go)",
            "labstack/echo": "Echo (Go)",
            "github.com/labstack/echo": "Echo (Go)",
            "fiber": "Fiber (Go)",
            "gofiber/fiber": "Fiber (Go)",
            "github.com/gofiber/fiber": "Fiber (Go)",
            "actix": "Actix (Rust)",
            "actix-web": "Actix (Rust)",
            "axum": "Axum (Rust)",
            "rocket": "Rocket (Rust)",
            "spring-boot": "Spring Boot",
            "rails": "Ruby on Rails",
            "laravel": "Laravel (PHP)",
            "symfony": "Symfony (PHP)",
            "pytest": "Pytest",
            "jest": "Jest",
            "click": "Click CLI",
            "typer": "Typer CLI",
            "pydantic": "Pydantic",
            "sqlalchemy": "SQLAlchemy",
            "prisma": "Prisma ORM",
        }
        for dep_key, name in dep_frameworks.items():
            if any(dep_key == d or dep_key in d or f"dep:{dep_key}" in dep_ids for d in dep_labels):
                detected.add(name)

        return sorted(detected)
