"""tests for apps/worker/celery_app.py and task definitions"""
import pytest


celery = pytest.importorskip("celery", reason="Celery not installed")


class TestCeleryApp:
    """Test Celery app configuration without requiring a running broker."""

    def test_celery_app_created(self):
        from apps.worker.celery_app import celery_app
        assert celery_app is not None

    def test_celery_app_name(self):
        from apps.worker.celery_app import celery_app
        assert celery_app.main == "quality_ai_copilot"

    def test_celery_config_values(self):
        from apps.worker.celery_app import celery_app
        conf = celery_app.conf
        assert conf.task_serializer == "json"
        assert conf.timezone == "Asia/Shanghai"
        assert conf.enable_utc is True
        assert conf.task_track_started is True
        assert conf.task_acks_late is True

    def test_beat_schedule_configured(self):
        from apps.worker.celery_app import celery_app
        beat = celery_app.conf.beat_schedule
        assert "sync-mes-data-every-5-minutes" in beat
        assert "generate-daily-brief-every-morning" in beat
        assert "check-overdue-capas-every-hour" in beat

    def test_task_registrations(self):
        from apps.worker.celery_app import celery_app
        expected_tasks = [
            "apps.worker.tasks.report_tasks.generate_report_async",
            "apps.worker.tasks.alert_tasks.dispatch_risk_alert",
            "apps.worker.tasks.etl_tasks.sync_mes_data",
            "apps.worker.tasks.brief_tasks.generate_daily_briefs",
        ]
        for task_name in expected_tasks:
            assert task_name in celery_app.tasks, f"Task {task_name} not registered"


class TestScheduler:
    def test_trigger_manual_valid_task(self):
        from apps.worker.scheduler import trigger_manual
        result = trigger_manual("apps.worker.tasks.etl_tasks.sync_mes_data", factory_id="lonhua")
        assert result is not None
        assert hasattr(result, "id")

    def test_trigger_manual_invalid_task(self):
        from apps.worker.scheduler import trigger_manual
        with pytest.raises(ValueError, match="not found"):
            trigger_manual("nonexistent.task.name")
