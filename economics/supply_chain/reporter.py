from __future__ import annotations

import json
import os
from typing import Any, Optional

from economics.supply_chain.schemas import SupplyChainReport


class SupplyChainReporter:
    """Exports supply chain reports in multiple formats: JSON, Markdown, HTML, Grafana."""

    def __init__(self, output_dir: str) -> None:
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _resolve_path(self, filename: str) -> str:
        return os.path.join(self.output_dir, filename)

    def export_json(self, report: SupplyChainReport) -> str:
        path = self._resolve_path("supply_chain_report.json")
        data = report.model_dump(mode="json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return path

    def export_markdown(self, report: SupplyChainReport) -> str:
        path = self._resolve_path("supply_chain_report.md")
        risk = report.risk_assessment
        cost = report.cost_optimization
        supplier = report.supplier_prediction
        inventory = report.inventory_linkage
        shock = report.shock_simulation
        procurement = report.procurement_strategy
        logistics = report.logistics_resilience

        lines = [
            f"# Supply Chain Cognition Report",
            f"",
            f"**Report ID:** {report.report_id}",
            f"**Generated At:** {report.generated_at}",
            f"**Overall Score:** {(report.overall_supply_chain_score):.4f}",
            f"",
            f"## Summary",
            f"",
            f"{report.summary}",
            f"",
            f"## Risk Assessment",
            f"",
            f"- **Category:** {(risk.risk_category if risk else 'N/A')}",
            f"- **Risk Score:** {(risk.risk_score if risk else 0.0):.4f}",
            f"- **Affected Suppliers:** {(', '.join(risk.affected_suppliers) if risk and risk.affected_suppliers else 'None')}",
            f"- **Mitigation Strategies:** {(', '.join(risk.mitigation_strategies) if risk and risk.mitigation_strategies else 'None')}",
            f"",
            f"## Cost Optimization",
            f"",
            f"- **Category:** {(cost.cost_category if cost else 'N/A')}",
            f"- **Cost Before:** {(cost.cost_before if cost else 0.0):.4f}",
            f"- **Cost After:** {(cost.cost_after if cost else 0.0):.4f}",
            f"- **Savings:** {(cost.savings_percentage if cost else 0.0):.4f}",
            f"",
            f"## Supplier Prediction",
            f"",
            f"- **Supplier ID:** {(supplier.supplier_id if supplier else 'N/A')}",
            f"- **Predicted Reliability:** {(supplier.predicted_reliability if supplier else 0.0):.4f}",
            f"- **Predicted Delivery Time:** {(supplier.predicted_delivery_time if supplier else 0.0):.4f}",
            f"- **Confidence:** {(supplier.behavior_confidence if supplier else 0.0):.4f}",
            f"",
            f"## Inventory Linkage",
            f"",
            f"- **Linked Warehouses:** {(', '.join(inventory.linked_warehouses) if inventory and inventory.linked_warehouses else 'None')}",
            f"- **Sync Score:** {(inventory.inventory_sync_score if inventory else 0.0):.4f}",
            f"- **Stockout Risk:** {(inventory.stockout_risk if inventory else 0.0):.4f}",
            f"",
            f"## Economic Shock Simulation",
            f"",
            f"- **Shock Type:** {(shock.shock_type if shock else 'N/A')}",
            f"- **Magnitude:** {(shock.shock_magnitude if shock else 0.0):.4f}",
            f"- **Impacted Nodes:** {(', '.join(shock.impacted_nodes) if shock and shock.impacted_nodes else 'None')}",
            f"- **Recovery Time (days):** {(shock.recovery_time_estimate if shock else 0.0):.4f}",
            f"",
            f"## Procurement Strategy",
            f"",
            f"- **Strategy:** {(procurement.strategy_name if procurement else 'N/A')}",
            f"- **Cost Efficiency:** {(procurement.cost_efficiency if procurement else 0.0):.4f}",
            f"- **Supplier Diversification:** {(procurement.supplier_diversification if procurement else 0.0):.4f}",
            f"- **Lead Time Reduction:** {(procurement.lead_time_reduction if procurement else 0.0):.4f}",
            f"",
            f"## Logistics Resilience",
            f"",
            f"- **Transport Mode:** {(logistics.transport_mode if logistics else 'N/A')}",
            f"- **Resilience Score:** {(logistics.resilience_score if logistics else 0.0):.4f}",
            f"- **Disruption Recovery Hours:** {(logistics.disruption_recovery_hours if logistics else 0.0):.4f}",
            f"- **Alternative Routes:** {(logistics.alternative_routes if logistics else 0)}",
        ]

        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return path

    def export_html(self, report: SupplyChainReport) -> str:
        path = self._resolve_path("supply_chain_report.html")
        risk = report.risk_assessment
        cost = report.cost_optimization
        supplier = report.supplier_prediction
        inventory = report.inventory_linkage
        shock = report.shock_simulation
        procurement = report.procurement_strategy
        logistics = report.logistics_resilience

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Supply Chain Cognition Report</title>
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
<h1>Supply Chain Cognition Report</h1>
<p><strong>Report ID:</strong> {report.report_id}</p>
<p><strong>Generated At:</strong> {report.generated_at}</p>
<p class="score">Overall Score: {(report.overall_supply_chain_score):.2f}</p>

<div class="section">
<h2>Summary</h2>
<p>{report.summary}</p>
</div>

<div class="section">
<h2>Risk Assessment</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Risk Category</td><td>{(risk.risk_category if risk else 'N/A')}</td></tr>
<tr><td>Risk Score</td><td>{(risk.risk_score if risk else 0.0):.2f}</td></tr>
<tr><td>Affected Suppliers</td><td>{(', '.join(risk.affected_suppliers) if risk and risk.affected_suppliers else 'None')}</td></tr>
<tr><td>Mitigation Strategies</td><td>{(', '.join(risk.mitigation_strategies) if risk and risk.mitigation_strategies else 'None')}</td></tr>
<tr><td>Risk Hash</td><td>{(risk.risk_hash if risk else 'N/A')}</td></tr>
</table>
</div>

<div class="section">
<h2>Cost Optimization</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Category</td><td>{(cost.cost_category if cost else 'N/A')}</td></tr>
<tr><td>Cost Before</td><td>{(cost.cost_before if cost else 0.0):.2f}</td></tr>
<tr><td>Cost After</td><td>{(cost.cost_after if cost else 0.0):.2f}</td></tr>
<tr><td>Savings</td><td>{(cost.savings_percentage if cost else 0.0):.2f}</td></tr>
<tr><td>Optimization Hash</td><td>{(cost.optimization_hash if cost else 'N/A')}</td></tr>
</table>
</div>

<div class="section">
<h2>Supplier Behavior Prediction</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Supplier ID</td><td>{(supplier.supplier_id if supplier else 'N/A')}</td></tr>
<tr><td>Predicted Reliability</td><td>{(supplier.predicted_reliability if supplier else 0.0):.2f}</td></tr>
<tr><td>Predicted Delivery Time</td><td>{(supplier.predicted_delivery_time if supplier else 0.0):.2f}</td></tr>
<tr><td>Confidence</td><td>{(supplier.behavior_confidence if supplier else 0.0):.2f}</td></tr>
<tr><td>Prediction Hash</td><td>{(supplier.prediction_hash if supplier else 'N/A')}</td></tr>
</table>
</div>

<div class="section">
<h2>Global Inventory Linkage</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Linked Warehouses</td><td>{(', '.join(inventory.linked_warehouses) if inventory and inventory.linked_warehouses else 'None')}</td></tr>
<tr><td>Sync Score</td><td>{(inventory.inventory_sync_score if inventory else 0.0):.2f}</td></tr>
<tr><td>Stockout Risk</td><td>{(inventory.stockout_risk if inventory else 0.0):.2f}</td></tr>
<tr><td>Linkage Hash</td><td>{(inventory.linkage_hash if inventory else 'N/A')}</td></tr>
</table>
</div>

<div class="section">
<h2>Economic Shock Simulation</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Shock Type</td><td>{(shock.shock_type if shock else 'N/A')}</td></tr>
<tr><td>Magnitude</td><td>{(shock.shock_magnitude if shock else 0.0):.2f}</td></tr>
<tr><td>Impacted Nodes</td><td>{(', '.join(shock.impacted_nodes) if shock and shock.impacted_nodes else 'None')}</td></tr>
<tr><td>Recovery Time (days)</td><td>{(shock.recovery_time_estimate if shock else 0.0):.2f}</td></tr>
<tr><td>Simulation Hash</td><td>{(shock.simulation_hash if shock else 'N/A')}</td></tr>
</table>
</div>

<div class="section">
<h2>Procurement Strategy</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Strategy Name</td><td>{(procurement.strategy_name if procurement else 'N/A')}</td></tr>
<tr><td>Cost Efficiency</td><td>{(procurement.cost_efficiency if procurement else 0.0):.2f}</td></tr>
<tr><td>Supplier Diversification</td><td>{(procurement.supplier_diversification if procurement else 0.0):.2f}</td></tr>
<tr><td>Lead Time Reduction</td><td>{(procurement.lead_time_reduction if procurement else 0.0):.2f}</td></tr>
<tr><td>Strategy Hash</td><td>{(procurement.strategy_hash if procurement else 'N/A')}</td></tr>
</table>
</div>

<div class="section">
<h2>Logistics Resilience</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>Transport Mode</td><td>{(logistics.transport_mode if logistics else 'N/A')}</td></tr>
<tr><td>Resilience Score</td><td>{(logistics.resilience_score if logistics else 0.0):.2f}</td></tr>
<tr><td>Disruption Recovery Hours</td><td>{(logistics.disruption_recovery_hours if logistics else 0.0):.2f}</td></tr>
<tr><td>Alternative Routes</td><td>{(logistics.alternative_routes if logistics else 0)}</td></tr>
<tr><td>Logistics Hash</td><td>{(logistics.logistics_hash if logistics else 'N/A')}</td></tr>
</table>
</div>

</body>
</html>"""

        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        return path

    def export_grafana(self, report: SupplyChainReport) -> str:
        path = self._resolve_path("supply_chain_grafana.json")
        risk = report.risk_assessment
        cost = report.cost_optimization
        supplier = report.supplier_prediction
        inventory = report.inventory_linkage
        shock = report.shock_simulation
        procurement = report.procurement_strategy
        logistics = report.logistics_resilience

        dashboard = {
            "dashboard": {
                "title": "Supply Chain Cognition Dashboard",
                "panels": [
                    {
                        "title": "Overall Supply Chain Score",
                        "type": "gauge",
                        "value": round((report.overall_supply_chain_score) * 100, 4),
                        "max": 100,
                    },
                    {
                        "title": "Risk Score",
                        "type": "gauge",
                        "value": round(((risk.risk_score if risk else 0.0)) * 100, 4),
                        "max": 100,
                    },
                    {
                        "title": "Savings Percentage",
                        "type": "gauge",
                        "value": round(((cost.savings_percentage if cost else 0.0)) * 100, 4),
                        "max": 100,
                    },
                    {
                        "title": "Supplier Reliability",
                        "type": "gauge",
                        "value": round(((supplier.predicted_reliability if supplier else 0.0)) * 100, 4),
                        "max": 100,
                    },
                    {
                        "title": "Inventory Sync Score",
                        "type": "gauge",
                        "value": round(((inventory.inventory_sync_score if inventory else 0.0)) * 100, 4),
                        "max": 100,
                    },
                    {
                        "title": "Shock Magnitude",
                        "type": "gauge",
                        "value": round(((shock.shock_magnitude if shock else 0.0)) * 100, 4),
                        "max": 100,
                    },
                    {
                        "title": "Cost Efficiency",
                        "type": "gauge",
                        "value": round(((procurement.cost_efficiency if procurement else 0.0)) * 100, 4),
                        "max": 100,
                    },
                    {
                        "title": "Resilience Score",
                        "type": "gauge",
                        "value": round(((logistics.resilience_score if logistics else 0.0)) * 100, 4),
                        "max": 100,
                    },
                ],
            }
        }

        with open(path, "w", encoding="utf-8") as f:
            json.dump(dashboard, f, indent=2, default=str)
        return path
