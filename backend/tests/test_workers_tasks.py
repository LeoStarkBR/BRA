"""Tests for Celery tasks smoke (no broker running)."""
from workers import tasks as tasks_mod


def test_tasks_module_import():
    # ensure module imports without a running broker
    assert hasattr(tasks_mod, 'sync_camara')
