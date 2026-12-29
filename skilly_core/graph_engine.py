"""
Knowledge Graph Engine for Skilly.
Builds directed graph, computes PageRank, centrality, architectural clusters,
detects circular dependencies, and formats graph output for visualization.
Uses NetworkX with deterministic pure-Python algorithms.
"""

from collections import defaultdict
from typing import Any, Dict, List, Optional, Set, Tuple
import networkx as nx
from skilly_core.models import EdgeType, GraphEdge, GraphNode, NodeType


class KnowledgeGraphEngine:
    """Constructs and analyzes the project knowledge graph."""

    def __init__(self):
        self.graph = nx.DiGraph()
        self.nodes_by_id: Dict[str, GraphNode] = {}
        self.edges_list: List[GraphEdge] = []

    def build_graph(
        self,
        nodes: List[GraphNode],
        edges: List[GraphEdge],
        custom_clusters: Optional[Dict[str, str]] = None,
    ) -> Tuple[List[GraphNode], List[GraphEdge], Dict[str, List[str]], List[GraphNode], List[List[str]]]:
        """
        Builds the graph, calculates PageRank and metrics, clusters nodes,
        and identifies architectural hubs and circular dependencies.
        """
        # Deduplicate and register nodes
        for node in nodes:
            if node.id not in self.nodes_by_id:
                self.nodes_by_id[node.id] = node
                self.graph.add_node(
                    node.id,
                    label=node.label,
                    type=node.type.value if isinstance(node.type, NodeType) else str(node.type),
                    file_path=node.file_path,
                )
            else:
                # Merge descriptions if richer
                existing = self.nodes_by_id[node.id]
                if node.description and (not existing.description or len(node.description) > len(existing.description)):
                    existing.description = node.description

        # Deduplicate and register edges
        edge_seen: Set[Tuple[str, str, str]] = set()
        cleaned_edges: List[GraphEdge] = []

        for edge in edges:
            key = (edge.source, edge.target, edge.type.value if isinstance(edge.type, EdgeType) else str(edge.type))
            if key in edge_seen:
                continue
            edge_seen.add(key)

            # Ensure source and target exist as nodes
            if edge.source not in self.nodes_by_id:
                placeholder = GraphNode(id=edge.source, label=edge.source.split("/")[-1], type=NodeType.MODULE)
                self.nodes_by_id[edge.source] = placeholder
                self.graph.add_node(edge.source, label=placeholder.label, type=str(placeholder.type))

            if edge.target not in self.nodes_by_id:
                target_type = NodeType.DEPENDENCY if edge.target.startswith("dep:") else NodeType.MODULE
                target_label = edge.target
                if target_label.startswith("dep:"):
                    target_label = target_label[4:]
                if target_label.startswith("class:"):
                    target_label = target_label[6:]
                target_label = target_label.replace("\\", "/").split("/")[-1]
                placeholder = GraphNode(id=edge.target, label=target_label, type=target_type)
                self.nodes_by_id[edge.target] = placeholder
                self.graph.add_node(edge.target, label=placeholder.label, type=str(placeholder.type))

            self.graph.add_edge(edge.source, edge.target, type=key[2], weight=edge.weight)
            cleaned_edges.append(edge)

        self.edges_list = cleaned_edges

        # 1. Compute PageRank & Betweenness Centrality
        try:
            if len(self.graph) > 0:
                pagerank = nx.pagerank(self.graph, alpha=0.85, max_iter=100)
            else:
                pagerank = {}
        except Exception:
            pagerank = {n: 1.0 / max(1, len(self.graph)) for n in self.graph.nodes}

        try:
            n_count = len(self.graph)
            if n_count == 0:
                betweenness = {}
            elif n_count <= 200:
                betweenness = nx.betweenness_centrality(self.graph)
            elif n_count <= 1000:
                betweenness = nx.betweenness_centrality(self.graph, k=24, seed=42)
            else:
                betweenness = nx.betweenness_centrality(self.graph, k=12, seed=42)
        except Exception:
            betweenness = {}

        # 2. Update node metrics
        for n_id, node in self.nodes_by_id.items():
            node.importance_score = pagerank.get(n_id, 0.0)
            node.betweenness_centrality = betweenness.get(n_id, 0.0)
            node.in_degree = self.graph.in_degree(n_id) if self.graph.has_node(n_id) else 0
            node.out_degree = self.graph.out_degree(n_id) if self.graph.has_node(n_id) else 0

        # 3. Community / Cluster Detection (respecting custom_clusters prefixes)
        clusters = self._detect_clusters(custom_clusters=custom_clusters)
        for cluster_name, node_ids in clusters.items():
            for nid in node_ids:
                if nid in self.nodes_by_id:
                    self.nodes_by_id[nid].cluster = cluster_name

        # 4. Identify Top Architectural Hubs (nodes with highest PageRank & degrees)
        sorted_nodes = sorted(
            self.nodes_by_id.values(),
            key=lambda x: (x.importance_score, x.in_degree + x.out_degree),
            reverse=True,
        )
        hubs = [n for n in sorted_nodes if n.type not in (NodeType.DEPENDENCY, NodeType.CONFIG)][:15]

        # 5. Detect Circular Dependencies (cycles in graph)
        circular_deps = self._detect_cycles()

        return list(self.nodes_by_id.values()), cleaned_edges, clusters, hubs, circular_deps

    def _detect_clusters(
        self, custom_clusters: Optional[Dict[str, str]] = None
    ) -> Dict[str, List[str]]:
        """Group nodes into architectural clusters based on custom prefixes, topology, and directory semantics."""
        clusters: Dict[str, List[str]] = defaultdict(list)
        assigned: Set[str] = set()

        # Apply explicit custom_clusters prefix mapping first (longest prefix wins)
        if custom_clusters:
            sorted_prefixes = sorted(
                ((p.replace("\\", "/").strip("/"), label) for p, label in custom_clusters.items()),
                key=lambda x: len(x[0]),
                reverse=True,
            )
            for nid, node in self.nodes_by_id.items():
                if node.file_path:
                    norm_fp = node.file_path.replace("\\", "/").lstrip("/")
                    for prefix, cname in sorted_prefixes:
                        if norm_fp == prefix or norm_fp.startswith(f"{prefix}/"):
                            clusters[cname].append(nid)
                            assigned.add(nid)
                            break

        # Try community detection on undirected projection for remaining nodes
        remaining_ids = [nid for nid in self.nodes_by_id if nid not in assigned]
        if not remaining_ids:
            return dict(clusters)

        try:
            undirected = self.graph.subgraph(remaining_ids).to_undirected()
            communities = nx.community.greedy_modularity_communities(undirected)
            for idx, comm in enumerate(communities):
                comm_name = f"Cluster {idx + 1}"
                # Derive meaningful cluster label from predominant directory or type
                paths = [self.nodes_by_id[nid].file_path for nid in comm if self.nodes_by_id[nid].file_path]
                if paths:
                    dir_counts = defaultdict(int)
                    for p in paths:
                        norm_p = p.replace("\\", "/")
                        first_dir = norm_p.split("/")[0] if "/" in norm_p else "root"
                        dir_counts[first_dir] += 1
                    top_dir = max(dir_counts.items(), key=lambda x: x[1])[0]
                    comm_name = f"{top_dir.capitalize()} Domain"
                for nid in comm:
                    clusters[comm_name].append(nid)
            return dict(clusters)
        except Exception:
            pass

        # Fallback: cluster by top-level directory or node category
        for nid in remaining_ids:
            node = self.nodes_by_id[nid]
            if node.file_path:
                norm_fp = node.file_path.replace("\\", "/")
                first_dir = norm_fp.split("/")[0] if "/" in norm_fp else "core"
                clusters[f"{first_dir.capitalize()} Module"].append(nid)
            elif node.type == NodeType.DEPENDENCY:
                clusters["External Dependencies"].append(nid)
            elif node.type == NodeType.CONFIG:
                clusters["Configurations"].append(nid)
            else:
                clusters["System Core"].append(nid)

        return dict(clusters)

    def _detect_cycles(self) -> List[List[str]]:
        """Find circular dependencies among files and modules using Tarjan SCC partitioning."""
        cycles = []
        try:
            # Build file/module level dependency subgraph to avoid false positives on intra-file calls
            file_nodes = {
                n for n, d in self.graph.nodes(data=True)
                if n.startswith("file:") or d.get("type") in ("file", "module")
            }
            subgraph = self.graph.subgraph(file_nodes) if file_nodes else self.graph

            # Find strongly connected components with > 1 node (Tarjan's algorithm O(V+E))
            sccs = [scc for scc in nx.strongly_connected_components(subgraph) if len(scc) > 1]
            for scc in sccs:
                scc_sub = subgraph.subgraph(scc)
                for cycle in nx.simple_cycles(scc_sub):
                    if len(cycle) >= 2:
                        cycles.append(cycle)
                    if len(cycles) >= 10:
                        break
                if len(cycles) >= 10:
                    break
        except Exception:
            pass
        return cycles

    def compute_health_report(
        self, skills: list, clusters: dict, cycles: list
    ):
        """Computes architectural health, acyclic integrity, and documentation quality."""
        from skilly_core.models import HealthReport

        circ_count = len(cycles)
        cycle_penalty = min(40, circ_count * 15)

        doc_count = sum(1 for s in skills if getattr(s, "description", None) and not s.description.startswith("Callable") and not s.description.startswith("Function"))
        doc_pct = (doc_count / max(1, len(skills))) * 100

        base_score = 95 - cycle_penalty
        if doc_pct < 35:
            base_score -= 10
        elif doc_pct > 65:
            base_score += 5

        score = max(35, min(100, int(base_score)))
        if score >= 95:
            grade = "A+"
        elif score >= 88:
            grade = "A"
        elif score >= 75:
            grade = "B"
        elif score >= 60:
            grade = "C"
        else:
            grade = "D"

        summary = f"Grade {grade} ({score}/100): " + ("Acyclic architecture with high integrity." if circ_count == 0 else f"{circ_count} circular dependency cycles detected.")
        return HealthReport(
            grade=grade,
            score=score,
            modularity_score=min(1.0, max(0.6, len(clusters) / max(1, len(self.nodes_by_id) ** 0.45))),
            doc_coverage_percent=doc_pct,
            circular_count=circ_count,
            summary_text=summary,
        )

    def detect_orphan_files(self) -> List[str]:
        """Identify source files that have zero inbound references and expose no entrypoints."""
        entry_names = {
            "__init__.py", "main.py", "cli.py", "app.py", "server.py",
            "skilly.py", "setup.py", "index.js", "index.ts", "server.js",
            "server.ts", "app.js", "app.ts", "main.go", "main.rs", "main.c",
        }
        orphans: List[str] = []
        for nid, node in self.nodes_by_id.items():
            if node.type != NodeType.FILE or not node.file_path:
                continue
            fp = node.file_path.replace("\\", "/")
            fname = fp.rsplit("/", 1)[-1].lower()
            if (
                fname in entry_names
                or "test" in fname
                or fp.startswith("tests/")
                or fp.startswith("scripts/")
                or fp.startswith("bin/")
            ):
                continue
            if node.in_degree > 0:
                continue
            # Check if any symbol exposed by this file is referenced externally or is an endpoint/CLI
            exposed_referenced = False
            for _, target, edata in self.graph.out_edges(nid, data=True):
                tnode = self.nodes_by_id.get(target)
                if tnode and tnode.type in (NodeType.ENDPOINT, NodeType.CLI):
                    exposed_referenced = True
                    break
                if tnode and tnode.in_degree > 1:
                    exposed_referenced = True
                    break
            if not exposed_referenced:
                orphans.append(fp)
        return sorted(orphans)

    def compute_coupling_metrics(self) -> Dict[str, Any]:
        """Compute graph-wide coupling and blast-radius metrics."""
        n_nodes = len(self.nodes_by_id)
        if n_nodes == 0:
            return {
                "density": 0.0,
                "avg_fan_in": 0.0,
                "avg_fan_out": 0.0,
                "max_fan_in": 0,
                "max_fan_out": 0,
            }
        in_degrees = [n.in_degree for n in self.nodes_by_id.values()]
        out_degrees = [n.out_degree for n in self.nodes_by_id.values()]
        return {
            "density": round(nx.density(self.graph), 5),
            "avg_fan_in": round(sum(in_degrees) / n_nodes, 2),
            "avg_fan_out": round(sum(out_degrees) / n_nodes, 2),
            "max_fan_in": max(in_degrees),
            "max_fan_out": max(out_degrees),
        }

    def resolve_node_ids(self, query: str) -> List[str]:
        """Resolve a node ID, file path, or symbol label to matching graph node IDs."""
        q = query.strip()
        if not q:
            return []
        if q in self.nodes_by_id:
            return [q]
        if f"file:{q}" in self.nodes_by_id:
            return [f"file:{q}"]

        q_lower = q.lower().replace("\\", "/")
        exact_label: List[str] = []
        suffix_match: List[str] = []
        partial_match: List[str] = []

        for nid, node in self.nodes_by_id.items():
            nid_l = nid.lower()
            lbl_l = node.label.lower()
            fp_l = (node.file_path or "").lower().replace("\\", "/")
            if lbl_l == q_lower or fp_l == q_lower:
                exact_label.append(nid)
            elif nid_l.endswith(f":{q_lower}") or nid_l.endswith(f"/{q_lower}") or fp_l.endswith(f"/{q_lower}"):
                suffix_match.append(nid)
            elif q_lower in lbl_l or q_lower in nid_l:
                partial_match.append(nid)

        return exact_label or suffix_match or partial_match

    def compute_impact(self, query: str, max_depth: int = 4) -> Dict[str, Any]:
        """Compute direct dependents, outbound dependencies, and transitive blast radius for a symbol or file."""
        matches = self.resolve_node_ids(query)
        if not matches:
            return {"query": query, "found": False, "matches": [], "blast_radius": []}

        # Prefer highest-importance match as primary root, include all matches in BFS
        matches_sorted = sorted(
            matches,
            key=lambda nid: self.nodes_by_id[nid].importance_score,
            reverse=True,
        )
        primary_id = matches_sorted[0]
        primary = self.nodes_by_id[primary_id]

        direct_in = [
            {"id": u, "label": self.nodes_by_id[u].label, "type": self.nodes_by_id[u].type.value, "relation": d.get("type", "")}
            for u, _, d in self.graph.in_edges(primary_id, data=True)
            if u in self.nodes_by_id
        ]
        direct_out = [
            {"id": v, "label": self.nodes_by_id[v].label, "type": self.nodes_by_id[v].type.value, "relation": d.get("type", "")}
            for _, v, d in self.graph.out_edges(primary_id, data=True)
            if v in self.nodes_by_id
        ]

        # Transitive upstream blast radius via BFS on reversed graph
        rev = self.graph.reverse(copy=False)
        visited: Dict[str, int] = {primary_id: 0}
        queue: List[Tuple[str, int]] = [(primary_id, 0)]
        blast: List[Dict[str, Any]] = []

        while queue:
            curr, depth = queue.pop(0)
            if depth >= max_depth:
                continue
            for nbr in rev.neighbors(curr):
                if nbr not in visited:
                    visited[nbr] = depth + 1
                    queue.append((nbr, depth + 1))
                    n_obj = self.nodes_by_id.get(nbr)
                    if n_obj:
                        blast.append({
                            "id": nbr,
                            "label": n_obj.label,
                            "type": n_obj.type.value if hasattr(n_obj.type, "value") else str(n_obj.type),
                            "file_path": n_obj.file_path,
                            "hops": depth + 1,
                        })

        blast.sort(key=lambda x: (x["hops"], x["label"]))
        return {
            "query": query,
            "found": True,
            "node": primary.to_dict(),
            "other_matches": matches_sorted[1:10],
            "direct_inbound": direct_in,
            "direct_outbound": direct_out,
            "blast_radius_count": len(blast),
            "blast_radius": blast[:50],
        }

    def find_dependency_path(self, source_query: str, target_query: str) -> Dict[str, Any]:
        """Find shortest dependency path between two symbols or files."""
        src_matches = self.resolve_node_ids(source_query)
        tgt_matches = self.resolve_node_ids(target_query)
        if not src_matches or not tgt_matches:
            return {
                "found": False,
                "source_matches": src_matches[:5],
                "target_matches": tgt_matches[:5],
                "path": [],
            }

        best_path: Optional[List[str]] = None
        for s in src_matches[:5]:
            for t in tgt_matches[:5]:
                try:
                    p = nx.shortest_path(self.graph, s, t)
                    if best_path is None or len(p) < len(best_path):
                        best_path = p
                except nx.NetworkXNoPath:
                    continue

        if best_path is None:
            return {
                "found": False,
                "source": src_matches[0],
                "target": tgt_matches[0],
                "path": [],
            }

        detailed = []
        for idx, nid in enumerate(best_path):
            node = self.nodes_by_id.get(nid)
            edge_type = None
            if idx + 1 < len(best_path):
                edge_data = self.graph.get_edge_data(nid, best_path[idx + 1]) or {}
                edge_type = edge_data.get("type")
            detailed.append({
                "id": nid,
                "label": node.label if node else nid,
                "type": node.type.value if node and hasattr(node.type, "value") else "module",
                "edge_to_next": edge_type,
            })

        return {
            "found": True,
            "source": best_path[0],
            "target": best_path[-1],
            "hops": len(best_path) - 1,
            "path": detailed,
        }

    def detect_untested_modules(self) -> List[str]:
        """Identify source files that are not imported or exercised by any test file."""
        source_exts = (".py", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".go", ".rs", ".java", ".kt")
        ignore_names = {"__init__.py", "setup.py", "conftest.py"}
        test_file_nodes: List[str] = []
        candidate_files: Dict[str, str] = {}  # file_node_id -> file_path

        for nid, node in self.nodes_by_id.items():
            if node.type != NodeType.FILE or not node.file_path:
                continue
            fp = node.file_path.replace("\\", "/")
            fname = fp.rsplit("/", 1)[-1].lower()
            is_test = (
                fname.startswith("test_")
                or "_test." in fname
                or ".test." in fname
                or ".spec." in fname
                or "_spec." in fname
                or fname == "tests.py"
                or fp.startswith("tests/")
                or "/tests/" in fp
                or "/__tests__/" in fp
            )
            if is_test:
                test_file_nodes.append(nid)
            elif fp.endswith(source_exts) and fname not in ignore_names and not fp.startswith("scripts/"):
                candidate_files[nid] = fp

        if not test_file_nodes:
            return []

        tested_file_ids: Set[str] = set()
        for t_nid in test_file_nodes:
            # Direct imports & calls from test file
            for _, target in self.graph.out_edges(t_nid):
                tnode = self.nodes_by_id.get(target)
                if not tnode:
                    continue
                if tnode.type == NodeType.FILE:
                    tested_file_ids.add(target)
                elif tnode.file_path:
                    tested_file_ids.add(f"file:{tnode.file_path}")
            # Also check symbols defined in test file calling into source files
            for _, sym in self.graph.out_edges(t_nid):
                for _, callee in self.graph.out_edges(sym):
                    cnode = self.nodes_by_id.get(callee)
                    if cnode and cnode.file_path:
                        tested_file_ids.add(f"file:{cnode.file_path}")

        untested = [
            fp for nid, fp in candidate_files.items()
            if nid not in tested_file_ids
        ]
        return sorted(untested)

    def detect_hotspots(self, top_n: int = 10) -> List[Dict[str, Any]]:
        """Identify architectural risk hotspots combining PageRank centrality, coupling, and complexity."""
        scored: List[Dict[str, Any]] = []
        for nid, node in self.nodes_by_id.items():
            if node.type in (NodeType.DEPENDENCY, NodeType.CONFIG):
                continue
            complexity = int((node.metadata or {}).get("complexity", 1) or 1)
            lines = int((node.metadata or {}).get("lines", 0) or 0)
            degree = node.in_degree + node.out_degree
            if degree == 0 and complexity <= 2:
                continue
            # Deterministic risk score: centrality + degree + cyclomatic complexity
            risk = round(
                (node.importance_score * 100.0)
                + (node.betweenness_centrality * 50.0)
                + (degree * 0.4)
                + (max(0, complexity - 1) * 0.8),
                2,
            )
            scored.append({
                "id": nid,
                "label": node.label,
                "type": node.type.value if hasattr(node.type, "value") else str(node.type),
                "file_path": node.file_path,
                "line": node.line,
                "risk_score": risk,
                "complexity": complexity,
                "lines": lines,
                "in_degree": node.in_degree,
                "out_degree": node.out_degree,
                "pagerank": round(node.importance_score, 5),
            })

        scored.sort(key=lambda x: x["risk_score"], reverse=True)
        return scored[:top_n]
