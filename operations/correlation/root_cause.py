"""operations/correlation/root_cause — root cause ranking via graph-based analysis"""

from __future__ import annotations

from operations.correlation.schemas import AlertCluster, CrossServiceDependency, RootCauseRanking


class RootCauseRanker:
    """Ranks potential root causes using service dependency graph analysis.

    Services with high in-degree (many services depend on them) are ranked higher
    as potential root causes because their failure would cascade broadly.
    """

    @staticmethod
    def build_dependency_graph(
        service_map: dict[str, list[str]]
    ) -> dict[str, CrossServiceDependency]:
        """Build a bidirectional dependency graph from a service->dependencies map.

        service_map: {service_name: [list of services it depends on]}
        """
        graph: dict[str, CrossServiceDependency] = {}

        # First pass: create nodes
        all_services = set(service_map.keys())
        for deps in service_map.values():
            all_services.update(deps)

        for svc in all_services:
            graph[svc] = CrossServiceDependency(
                service_name=svc,
                depends_on=service_map.get(svc, []),
                depended_on_by=[],
            )

        # Second pass: compute depended_on_by (reverse edges)
        for svc, deps in service_map.items():
            for dep in deps:
                if dep in graph:
                    graph[dep].depended_on_by.append(svc)

        return graph

    def rank(
        self,
        clusters: list[AlertCluster],
        dependency_graph: dict[str, CrossServiceDependency] | None = None,
    ) -> list[RootCauseRanking]:
        """Rank services by likelihood of being the root cause.

        Higher rank = more things depend on it + it appears in more alert clusters.
        """
        if not clusters:
            return []

        graph = dependency_graph or {}

        # Count service appearances in clusters
        service_counts: dict[str, int] = {}
        for cluster in clusters:
            svc = cluster.root_alert.service
            service_counts[svc] = service_counts.get(svc, 0) + cluster.count

        # Score: in_degree * alert_frequency
        rankings: list[RootCauseRanking] = []
        for svc, count in service_counts.items():
            dep_info = graph.get(svc)
            in_degree = len(dep_info.depended_on_by) if dep_info else 0
            score = float(in_degree + 1) * float(count)
            rankings.append(RootCauseRanking(
                candidate_service=svc,
                score=round(score, 4),
                evidence=[
                    f"Appears in {count} alert cluster(s)",
                    f"Depended on by {in_degree} service(s)",
                ],
                rank=0,
            ))

        # Sort by score descending and assign ranks
        rankings.sort(key=lambda r: r.score, reverse=True)
        for i, ranking in enumerate(rankings):
            ranking.rank = i + 1

        return rankings
