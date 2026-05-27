"""operations/correlation/cross_service — cross-service dependency correlation and cascading failure detection"""

from __future__ import annotations

from operations.correlation.schemas import AlertRecord, CrossServiceDependency


class CrossServiceCorrelator:
    """Analyzes cross-service dependencies and detects cascading failures."""

    @staticmethod
    def build_dependency_graph(
        service_map: dict[str, list[str]]
    ) -> dict[str, CrossServiceDependency]:
        """Build bidirectional dependency graph from a service->dependencies map."""
        graph: dict[str, CrossServiceDependency] = {}
        all_services = set(service_map.keys())
        for deps in service_map.values():
            all_services.update(deps)

        for svc in all_services:
            graph[svc] = CrossServiceDependency(
                service_name=svc,
                depends_on=service_map.get(svc, []),
                depended_on_by=[],
            )

        for svc, deps in service_map.items():
            for dep in deps:
                if dep in graph:
                    graph[dep].depended_on_by.append(svc)

        return graph

    @staticmethod
    def find_cascading_failures(
        alerts: list[AlertRecord],
        graph: dict[str, CrossServiceDependency],
    ) -> list[list[str]]:
        """Find chains of failures that follow dependency edges.

        A cascading failure is a sequence where service A depends on B,
        and both A and B have alerts in temporal order.
        """
        if len(alerts) < 2:
            return []

        # Sort alerts by timestamp
        sorted_alerts = sorted(alerts, key=lambda a: a.timestamp)
        alert_services = [a.service for a in sorted_alerts]

        cascades: list[list[str]] = []
        visited_chains: set[str] = set()

        for i, svc_a in enumerate(alert_services):
            for j in range(i + 1, len(alert_services)):
                svc_b = alert_services[j]
                chain_key = f"{svc_a}->{svc_b}"

                if chain_key in visited_chains:
                    continue

                dep_info = graph.get(svc_b)
                if dep_info and svc_a in dep_info.depends_on:
                    cascade = [svc_b, svc_a]
                    # Continue following the chain forward
                    current = svc_a
                    for k in range(j + 1, len(alert_services)):
                        next_svc = alert_services[k]
                        current_dep = graph.get(next_svc)
                        if current_dep and current in current_dep.depends_on:
                            cascade.append(next_svc)
                            current = next_svc

                    cascades.append(cascade)
                    visited_chains.add(chain_key)

        return cascades
