"""neural/fabric/ops_cognition_mesh — operational cognition mesh builder"""

from __future__ import annotations

import uuid
from datetime import datetime

from neural.fabric.schemas import OperationalCognitionMesh


class OperationalCognitionMeshBuilder:
    """Builds operational cognition mesh connecting real-time ops intelligence."""

    def build(self, data: dict | None = None) -> dict:
        payload = data or {}
        cognitive_nodes = payload.get("cognitive_nodes", [])
        ops_intelligence = payload.get("ops_intelligence", [])
        active_services = payload.get("active_services", len(cognitive_nodes))
        real_time_connections = payload.get(
            "real_time_connections", len(cognitive_nodes) * 2
        )

        latency_ms = payload.get("latency_ms", 0.0)
        throughput = payload.get("throughput_per_second", 0.0)

        if active_services == 0:
            mesh_health = "critical"
        elif latency_ms > 500:
            mesh_health = "degraded"
        else:
            mesh_health = "healthy"

        return {
            "active_services": active_services,
            "cognitive_nodes": cognitive_nodes,
            "ops_intelligence": ops_intelligence,
            "real_time_connections": real_time_connections,
            "latency_ms": latency_ms,
            "mesh_health": mesh_health,
            "throughput_per_second": throughput,
            "last_pulse_at": datetime.utcnow(),
        }

    def to_schema(self, result: dict) -> OperationalCognitionMesh:
        return OperationalCognitionMesh(
            id=result.get("id", uuid.uuid4().hex),
            mesh_name=result.get("mesh_name", "operational-cognition-mesh"),
            active_services=result.get("active_services", 0),
            cognitive_nodes=result.get("cognitive_nodes", []),
            ops_intelligence=result.get("ops_intelligence", []),
            real_time_connections=result.get("real_time_connections", 0),
            latency_ms=result.get("latency_ms", 0.0),
            mesh_health=result.get("mesh_health", "healthy"),
            throughput_per_second=result.get("throughput_per_second", 0.0),
            last_pulse_at=result.get("last_pulse_at", datetime.utcnow()),
        )
