"""Daily X Trending is manual-only and does not post Feishu failure alerts."""

from pathlib import Path

import yaml


WORKFLOW_PATH = Path(__file__).resolve().parents[1] / ".github/workflows/daily-trending.yml"


def _workflow():
    return yaml.safe_load(WORKFLOW_PATH.read_text(encoding="utf-8"))


def _triggers(workflow):
    # PyYAML 1.1 parses the bare key "on" as boolean True.
    return workflow.get("on", workflow.get(True))


def test_workflow_runs_only_on_manual_dispatch():
    triggers = _triggers(_workflow())
    assert set(triggers) == {"workflow_dispatch"}
    inputs = triggers["workflow_dispatch"]["inputs"]
    assert {"countries", "categories", "output_format", "dry_run", "retry_from_run"} <= set(inputs)
    assert "test_failure_alert" not in inputs


def test_workflow_has_no_schedule():
    text = WORKFLOW_PATH.read_text(encoding="utf-8")
    triggers = _triggers(_workflow())
    assert "schedule" not in triggers
    assert "schedule:" not in text
    assert "cron:" not in text


def test_workflow_does_not_notify_feishu_on_failure():
    text = WORKFLOW_PATH.read_text(encoding="utf-8")
    jobs = _workflow()["jobs"]
    assert "notify_failure" not in jobs
    assert "scrape" in jobs
    assert "⚠️ X 日报任务失败" not in text
    assert "X 日报失败告警测试" not in text
    assert "Notify Feishu of failed daily report" not in text
    assert "Failure alert sent to Feishu successfully." not in text
    assert "github-script@" not in text


def test_manual_run_still_scrapes_without_an_alert_probe():
    steps = _workflow()["jobs"]["scrape"]["steps"]
    assert steps[0]["name"] == "Checkout"
    assert any(step.get("run") == "python main.py" for step in steps)
    assert not any("test_failure_alert" in str(step.get("if", "")) for step in steps)
    assert not any(step.get("run") == "exit 1" for step in steps)
