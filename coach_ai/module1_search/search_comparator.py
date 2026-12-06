"""
Module 1: Search Comparator & Quality Analysis
Analyzes search quality vs runtime trade-offs between Uninformed and Heuristic search.
"""

from typing import List, Dict, Any
import pandas as pd


class SearchQualityComparator:
    """
    Compares search efficiency, solution optimality, and resource utilization.
    """

    @staticmethod
    def analyze_results(benchmark_records: List[Dict[str, Any]]) -> Dict[str, Any]:
        df = pd.DataFrame(benchmark_records)
        summary = {}

        for size in df["input_size"].unique():
            subset = df[df["input_size"] == size]
            bfs_row = subset[subset["algorithm"].str.contains("BFS")].iloc[0] if len(subset[subset["algorithm"].str.contains("BFS")]) else None
            astar_row = subset[subset["algorithm"].str.contains(r"A\*", regex=True)].iloc[0] if len(subset[subset["algorithm"].str.contains(r"A\*", regex=True)]) else None
            ucs_row = subset[subset["algorithm"].str.contains("UCS")].iloc[0] if len(subset[subset["algorithm"].str.contains("UCS")]) else None
            gbfs_row = subset[subset["algorithm"].str.contains("Greedy")].iloc[0] if len(subset[subset["algorithm"].str.contains("Greedy")]) else None

            entry_analysis = {
                "input_size": int(size),
                "algorithms": subset["algorithm"].tolist(),
                "fastest_algorithm": subset.sort_values("execution_time_ms").iloc[0]["algorithm"],
                "least_nodes_expanded": subset.sort_values("nodes_expanded").iloc[0]["algorithm"],
                "optimal_cost": float(astar_row["matching_cost"]) if astar_row is not None else 0.0,
            }

            if bfs_row is not None and astar_row is not None:
                bfs_nodes = max(1, bfs_row["nodes_expanded"])
                astar_nodes = astar_row["nodes_expanded"]
                node_reduction_pct = ((bfs_nodes - astar_nodes) / bfs_nodes) * 100.0
                entry_analysis["astar_node_reduction_vs_bfs_pct"] = round(node_reduction_pct, 2)

            if ucs_row is not None and astar_row is not None:
                ucs_time = max(0.001, ucs_row["execution_time_ms"])
                astar_time = max(0.001, astar_row["execution_time_ms"])
                entry_analysis["astar_speedup_vs_ucs"] = round(ucs_time / astar_time, 2)

            summary[str(size)] = entry_analysis

        return summary

    @staticmethod
    def format_markdown_table(benchmark_records: List[Dict[str, Any]]) -> str:
        headers = [
            "Input Size (N)", "Algorithm", "Nodes Expanded", "Nodes Generated",
            "Cost", "Time (ms)", "Peak Mem (KB)", "Optimal?"
        ]
        lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join(["---"] * len(headers)) + " |"]
        for r in benchmark_records:
            opt = "Yes" if r.get("optimality_guaranteed") else "No"
            row = [
                str(r["input_size"]),
                r["algorithm"],
                str(r["nodes_expanded"]),
                str(r["nodes_generated"]),
                f"{r['matching_cost']:.2f}",
                f"{r['execution_time_ms']:.2f}",
                f"{r['peak_memory_kb']:.1f}",
                opt
            ]
            lines.append("| " + " | ".join(row) + " |")
        return "\n".join(lines)
