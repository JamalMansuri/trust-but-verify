import cli
from api import handle_status
from core import describe, get_ctx


def test_get_ctx_defaults():
    ctx = get_ctx(env={})
    assert ctx == {"app_name": "svc", "debug": False, "region": "us-east-1"}


def test_get_ctx_reads_env():
    ctx = get_ctx(env={"APP_NAME": "billing", "DEBUG": "1", "REGION": "eu-west-1"})
    assert ctx["app_name"] == "billing"
    assert ctx["debug"] is True
    assert ctx["region"] == "eu-west-1"


def test_describe_flags_debug():
    ctx = get_ctx(env={"DEBUG": "1"})
    assert describe(ctx).endswith("[debug]")


def test_status_handler():
    body = handle_status(env={"APP_NAME": "billing"})
    assert body["status"] == "ok"
    assert "billing" in body["service"]


def test_cli_status(capsys):
    assert cli.main(["status"]) == 0
    assert capsys.readouterr().out.strip()
