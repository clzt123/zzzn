from __future__ import annotations

import json
import os
from typing import Any, Optional

from planetary.supply_network.schemas import PlanetarySupplyNetworkReport


class PlanetarySupplyNetworkReporter:
    """Exports planetary supply network reports in multiple formats: JSON, Markdown, HTML, Grafana."""

    def __init__(self, output_dir: str) -> None:
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _resolve_path(self, filename: str) -> str:
        return os.path.join(self.output_dir, filename)

    def export_json(self, report: PlanetarySupplyNetworkReport) -> str:
        path = self._resolve_path("planetary_supply_report.json")
        data = report.model_dump(mode="json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return path

    def export_markdown(self, report: PlanetarySupplyNetworkReport) -> str:
        path = self._resolve_path("planetary_supply_report.md")
        geo = report.geopolitical_shock
        rr = report.regional_risk
        ib = report.inventory_balance
        fed = report.federation
        cg = report.cognitive_graph
        tr = report.trade_route
        rs = report.resource_scarcity

        lines = [
            "# Planetary Supply Network Report",
            "",
            f"**Report ID:** {report.report_id}",
            f"**Generated At:** {report.generated_at}",
            f"**Overall Score:** {(report.overall_planetary_supply_score):.4f}",
            "",
            "## Summary",
            "",
            f"{report.summary}",
            "",
            "## Geopolitical Shock Propagation",
            "",
            f"- **Source Region:** {(geo.source_region if geo else 'N/A')}",
            f"- **Propagation Speed:** {(geo.propagation_speed if geo else 0.0):.4f}",
            f"- **Disruption Magnitude:** {(geo.disruption_magnitude if geo else 0.0):.4f}",
            f"- **Cascading Depth:** {(geo.cascading_depth if geo else 0)}",
            f"- **Trade Route Impact (%):** {(geo.trade_route_impact_pct if geo else 0.0):.4f}",
            f"- **Recovery Timeline (days):** {(geo.recovery_timeline_days if geo else 0)}",
            f"- **Confidence Interval:** [{(geo.confidence_interval_lower if geo else 0.0):.4f}, {(geo.confidence_interval_upper if geo else 0.0):.4f}]",
            f"- **Affected Regions:** {(', '.join(geo.affected_regions) if geo and geo.affected_regions else 'None')}",
            "",
            "## Regional Risk Correlation",
            "",
            f"- **Region A:** {(rr.region_a if rr else 'N/A')}",
            f"- **Region B:** {(rr.region_b if rr else 'N/A')}",
            f"- **Correlation Coefficient:** {(rr.correlation_coefficient if rr else 0.0):.4f}",
            f"- **Shared Supply Nodes:** {(', '.join(rr.shared_supply_nodes) if rr and rr.shared_supply_nodes else 'None')}",
            f"- **Risk Transmission Lag (days):** {(rr.risk_transmission_lag_days if rr else 0)}",
            f"- **Statistical Significance (p-value):** {(rr.statistical_significance_p_value if rr else 0.0):.4f}",
            f"- **Correlation Confidence:** {(rr.correlation_confidence if rr else 0.0):.4f}",
            "",
            "## Global Inventory Dynamic Balance",
            "",
            f"- **Current Balance Score:** {(ib.current_balance_score if ib else 0.0):.4f}",
            f"- **Stockout Risk (%):** {(ib.stockout_risk_pct if ib else 0.0):.4f}",
            f"- **Rebalancing Cost Estimate:** {(ib.rebalancing_cost_estimate if ib else 0.0):.4f}",
            f"- **Surplus Regions:** {(', '.join(ib.surplus_regions) if ib and ib.surplus_regions else 'None')}",
            f"- **Deficit Regions:** {(', '.join(ib.deficit_regions) if ib and ib.deficit_regions else 'None')}",
            f"- **Inventory Nodes:** {(', '.join(ib.inventory_nodes) if ib and ib.inventory_nodes else 'None')}",
            "",
            "## Multi-Continent Federation Optimization",
            "",
            f"- **Optimization Objective:** {(fed.optimization_objective if fed else 'N/A')}",
            f"- **Current Efficiency:** {(fed.current_efficiency if fed else 0.0):.4f}",
            f"- **Optimized Efficiency:** {(fed.optimized_efficiency if fed else 0.0):.4f}",
            f"- **Efficiency Gain (%):** {(fed.efficiency_gain_pct if fed else 0.0):.4f}",
            f"- **Trade Barrier Impact:** {(fed.trade_barrier_impact if fed else 0.0):.4f}",
            f"- **Federation Round:** {(fed.federation_round if fed else 0)}",
            f"- **Participating Continents:** {(', '.join(fed.participating_continents) if fed and fed.participating_continents else 'None')}",
            "",
            "## Supply Chain Cognitive Graph",
            "",
            f"- **Nodes Count:** {(cg.nodes_count if cg else 0)}",
            f"- **Edges Count:** {(cg.edges_count if cg else 0)}",
            f"- **Redundancy Score:** {(cg.redundancy_score if cg else 0.0):.4f}",
            f"- **Resilience Index:** {(cg.resilience_index if cg else 0.0):.4f}",
            f"- **Graph Density:** {(cg.graph_density if cg else 0.0):.4f}",
            f"- **Critical Paths:** {(', '.join(cg.critical_paths) if cg and cg.critical_paths else 'None')}",
            f"- **Bottleneck Nodes:** {(', '.join(cg.bottleneck_nodes) if cg and cg.bottleneck_nodes else 'None')}",
            "",
            "## Trade Route Disruption Model",
            "",
            f"- **Route Identifier:** {(tr.route_identifier if tr else 'N/A')}",
            f"- **Disruption Probability:** {(tr.disruption_probability if tr else 0.0):.4f}",
            f"- **Chokepoint Vulnerability:** {(tr.chokepoint_vulnerability_score if tr else 0.0):.4f}",
            f"- **Geopolitical Stability:** {(tr.geopolitical_stability_index if tr else 0.0):.4f}",
            f"- **Transit Time Increase (%):** {(tr.transit_time_increase_pct if tr else 0.0):.4f}",
            f"- **Cost Increase (%):** {(tr.cost_increase_pct if tr else 0.0):.4f}",
            f"- **Alternative Routes:** {(', '.join(tr.alternative_routes) if tr and tr.alternative_routes else 'None')}",
            "",
            "## Resource Scarcity Projection",
            "",
            f"- **Resource Type:** {(rs.resource_type if rs else 'N/A')}",
            f"- **Current Availability Index:** {(rs.current_availability_index if rs else 0.0):.4f}",
            f"- **Projected Scarcity Timeline (months):** {(rs.projected_scarcity_timeline_months if rs else 0)}",
            f"- **Demand Growth Rate:** {(rs.demand_growth_rate if rs else 0.0):.4f}",
            f"- **Supply Elasticity:** {(rs.supply_elasticity if rs else 0.0):.4f}",
            f"- **Sustainability Score:** {(rs.sustainability_score if rs else 0.0):.4f}",
            f"- **Alternative Sources:** {(', '.join(rs.alternative_sources) if rs and rs.alternative_sources else 'None')}",
        ]

        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return path

    def export_html(self, report: PlanetarySupplyNetworkReport) -> str:
        path = self._resolve_path("planetary_supply_report.html")
        geo = report.geopolitical_shock
        rr = report.regional_risk
        ib = report.inventory_balance
        fed = report.federation
        cg = report.cognitive_graph
        tr = report.trade_route
        rs = report.resource_scarcity

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Planetary Supply Network Report</title>
<style>
body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
h1 {{ color: #1a1a2e; }}
h2 {{ color: #16213e; border-bottom: 2px solid #0f3460; padding-bottom: 5px; }}
.section {{ background: white; padding: 15px; margin: 10px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
.score {{ font-size: 24px; font-weight: bold; color: #0f3460; }}
table {{ border-collapse: collapse; width: 100%; }}
td, th {{ padding: 8px; text-align: left; border-bottom: 1px solid #ddd; }}
th {{ background: #0f3460; color: white; }}
</style>
</head>
<body>
<h1>Planetary Supply Network Report</h1>
<p><strong>Report ID:</strong> {report.report_id}</p>
<p><strong>Generated At:</strong> {report.generated_at}</p>
<p class="score">Overall Score: {(report.overall_planetary_supply_score):.2f}</p>

<div class="section">
<h2>Summary</h2>
<p>{report.summary}</p>
</div>

<div class="section">
<h2>Geopolitical Shock Propagation</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Source Region</td><td>{(geo.source_region if geo else 'N/A')}</td></tr>
<tr><td>Propagation Speed</td><td>{(geo.propagation_speed if geo else 0.0):.2f}</td></tr>
<tr><td>Disruption Magnitude</td><td>{(geo.disruption_magnitude if geo else 0.0):.2f}</td></tr>
<tr><td>Cascading Depth</td><td>{(geo.cascading_depth if geo else 0)}</td></tr>
<tr><td>Trade Route Impact (%)</td><td>{(geo.trade_route_impact_pct if geo else 0.0):.2f}</td></tr>
<tr><td>Recovery Timeline (days)</td><td>{(geo.recovery_timeline_days if geo else 0)}</td></tr>
<tr><td>Confidence Interval Lower</td><td>{(geo.confidence_interval_lower if geo else 0.0):.2f}</td></tr>
<tr><td>Confidence Interval Upper</td><td>{(geo.confidence_interval_upper if geo else 0.0):.2f}</td></tr>
<tr><td>Affected Regions</td><td>{(', '.join(geo.affected_regions) if geo and geo.affected_regions else 'None')}</td></tr>
<tr><td>Shock Hash</td><td>{(geo.shock_hash if geo else 'N/A')}</td></tr>
</table>
</div>

<div class="section">
<h2>Regional Risk Correlation</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Region A</td><td>{(rr.region_a if rr else 'N/A')}</td></tr>
<tr><td>Region B</td><td>{(rr.region_b if rr else 'N/A')}</td></tr>
<tr><td>Correlation Coefficient</td><td>{(rr.correlation_coefficient if rr else 0.0):.2f}</td></tr>
<tr><td>Shared Supply Nodes</td><td>{(', '.join(rr.shared_supply_nodes) if rr and rr.shared_supply_nodes else 'None')}</td></tr>
<tr><td>Risk Transmission Lag (days)</td><td>{(rr.risk_transmission_lag_days if rr else 0)}</td></tr>
<tr><td>P-Value</td><td>{(rr.statistical_significance_p_value if rr else 0.0):.2f}</td></tr>
<tr><td>Correlation Confidence</td><td>{(rr.correlation_confidence if rr else 0.0):.2f}</td></tr>
<tr><td>Correlation Hash</td><td>{(rr.correlation_hash if rr else 'N/A')}</td></tr>
</table>
</div>

<div class="section">
<h2>Global Inventory Dynamic Balance</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Current Balance Score</td><td>{(ib.current_balance_score if ib else 0.0):.2f}</td></tr>
<tr><td>Stockout Risk (%)</td><td>{(ib.stockout_risk_pct if ib else 0.0):.2f}</td></tr>
<tr><td>Rebalancing Cost Estimate</td><td>{(ib.rebalancing_cost_estimate if ib else 0.0):.2f}</td></tr>
<tr><td>Surplus Regions</td><td>{(', '.join(ib.surplus_regions) if ib and ib.surplus_regions else 'None')}</td></tr>
<tr><td>Deficit Regions</td><td>{(', '.join(ib.deficit_regions) if ib and ib.deficit_regions else 'None')}</td></tr>
<tr><td>Inventory Nodes</td><td>{(', '.join(ib.inventory_nodes) if ib and ib.inventory_nodes else 'None')}</td></tr>
<tr><td>Balance Hash</td><td>{(ib.balance_hash if ib else 'N/A')}</td></tr>
</table>
</div>

<div class="section">
<h2>Multi-Continent Federation Optimization</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Optimization Objective</td><td>{(fed.optimization_objective if fed else 'N/A')}</td></tr>
<tr><td>Current Efficiency</td><td>{(fed.current_efficiency if fed else 0.0):.2f}</td></tr>
<tr><td>Optimized Efficiency</td><td>{(fed.optimized_efficiency if fed else 0.0):.2f}</td></tr>
<tr><td>Efficiency Gain (%)</td><td>{(fed.efficiency_gain_pct if fed else 0.0):.2f}</td></tr>
<tr><td>Trade Barrier Impact</td><td>{(fed.trade_barrier_impact if fed else 0.0):.2f}</td></tr>
<tr><td>Federation Round</td><td>{(fed.federation_round if fed else 0)}</td></tr>
<tr><td>Participating Continents</td><td>{(', '.join(fed.participating_continents) if fed and fed.participating_continents else 'None')}</td></tr>
<tr><td>Federation Hash</td><td>{(fed.federation_hash if fed else 'N/A')}</td></tr>
</table>
</div>

<div class="section">
<h2>Supply Chain Cognitive Graph</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Nodes Count</td><td>{(cg.nodes_count if cg else 0)}</td></tr>
<tr><td>Edges Count</td><td>{(cg.edges_count if cg else 0)}</td></tr>
<tr><td>Redundancy Score</td><td>{(cg.redundancy_score if cg else 0.0):.2f}</td></tr>
<tr><td>Resilience Index</td><td>{(cg.resilience_index if cg else 0.0):.2f}</td></tr>
<tr><td>Graph Density</td><td>{(cg.graph_density if cg else 0.0):.2f}</td></tr>
<tr><td>Critical Paths</td><td>{(', '.join(cg.critical_paths) if cg and cg.critical_paths else 'None')}</td></tr>
<tr><td>Bottleneck Nodes</td><td>{(', '.join(cg.bottleneck_nodes) if cg and cg.bottleneck_nodes else 'None')}</td></tr>
<tr><td>Graph Hash</td><td>{(cg.graph_hash if cg else 'N/A')}</td></tr>
</table>
</div>

<div class="section">
<h2>Trade Route Disruption Model</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Route Identifier</td><td>{(tr.route_identifier if tr else 'N/A')}</td></tr>
<tr><td>Disruption Probability</td><td>{(tr.disruption_probability if tr else 0.0):.2f}</td></tr>
<tr><td>Chokepoint Vulnerability</td><td>{(tr.chokepoint_vulnerability_score if tr else 0.0):.2f}</td></tr>
<tr><td>Geopolitical Stability</td><td>{(tr.geopolitical_stability_index if tr else 0.0):.2f}</td></tr>
<tr><td>Transit Time Increase (%)</td><td>{(tr.transit_time_increase_pct if tr else 0.0):.2f}</td></tr>
<tr><td>Cost Increase (%)</td><td>{(tr.cost_increase_pct if tr else 0.0):.2f}</td></tr>
<tr><td>Alternative Routes</td><td>{(', '.join(tr.alternative_routes) if tr and tr.alternative_routes else 'None')}</td></tr>
<tr><td>Model Hash</td><td>{(tr.model_hash if tr else 'N/A')}</td></tr>
</table>
</div>

<div class="section">
<h2>Resource Scarcity Projection</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Resource Type</td><td>{(rs.resource_type if rs else 'N/A')}</td></tr>
<tr><td>Current Availability Index</td><td>{(rs.current_availability_index if rs else 0.0):.2f}</td></tr>
<tr><td>Scarcity Timeline (months)</td><td>{(rs.projected_scarcity_timeline_months if rs else 0)}</td></tr>
<tr><td>Demand Growth Rate</td><td>{(rs.demand_growth_rate if rs else 0.0):.2f}</td></tr>
<tr><td>Supply Elasticity</td><td>{(rs.supply_elasticity if rs else 0.0):.2f}</td></tr>
<tr><td>Sustainability Score</td><td>{(rs.sustainability_score if rs else 0.0):.2f}</td></tr>
<tr><td>Alternative Sources</td><td>{(', '.join(rs.alternative_sources) if rs and rs.alternative_sources else 'None')}</td></tr>
<tr><td>Projection Hash</td><td>{(rs.projection_hash if rs else 'N/A')}</td></tr>
</table>
</div>

</body>
</html>"""

        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        return path

    def export_grafana(self, report: PlanetarySupplyNetworkReport) -> str:
        path = self._resolve_path("planetary_supply_grafana.json")
        geo = report.geopolitical_shock
        rr = report.regional_risk
        ib = report.inventory_balance
        fed = report.federation
        cg = report.cognitive_graph
        tr = report.trade_route
        rs = report.resource_scarcity

        dashboard = {
            "dashboard": {
                "title": "Planetary Supply Network Dashboard",
                "panels": [
                    {
                        "title": "Overall Planetary Supply Score",
                        "type": "gauge",
                        "value": round(
                            (report.overall_planetary_supply_score) * 100, 4
                        ),
                        "max": 100,
                    },
                    {
                        "title": "Disruption Magnitude",
                        "type": "gauge",
                        "value": round(
                            ((geo.disruption_magnitude if geo else 0.0)) * 100, 4
                        ),
                        "max": 100,
                    },
                    {
                        "title": "Correlation Confidence",
                        "type": "gauge",
                        "value": round(
                            ((rr.correlation_confidence if rr else 0.0)) * 100, 4
                        ),
                        "max": 100,
                    },
                    {
                        "title": "Inventory Balance Score",
                        "type": "gauge",
                        "value": round(
                            ((ib.current_balance_score if ib else 0.0)) * 100, 4
                        ),
                        "max": 100,
                    },
                    {
                        "title": "Federation Efficiency",
                        "type": "gauge",
                        "value": round(
                            ((fed.optimized_efficiency if fed else 0.0)) * 100, 4
                        ),
                        "max": 100,
                    },
                    {
                        "title": "Resilience Index",
                        "type": "gauge",
                        "value": round(
                            ((cg.resilience_index if cg else 0.0)) * 100, 4
                        ),
                        "max": 100,
                    },
                    {
                        "title": "Disruption Probability",
                        "type": "gauge",
                        "value": round(
                            ((tr.disruption_probability if tr else 0.0)) * 100, 4
                        ),
                        "max": 100,
                    },
                    {
                        "title": "Resource Availability",
                        "type": "gauge",
                        "value": round(
                            ((rs.current_availability_index if rs else 0.0)) * 100, 4
                        ),
                        "max": 100,
                    },
                ],
            }
        }

        with open(path, "w", encoding="utf-8") as f:
            json.dump(dashboard, f, indent=2, default=str)
        return path
