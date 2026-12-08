"""Tests for anonymous telemetry warning feature.

Covers:
- is_telemetry_warn_enabled() feature flag
- format_telemetry_notice() helper
- proxy CLI banner includes telemetry status
- wrap CLI prints telemetry notice
- /stats endpoint exposes anon_telemetry_shipping flag
"""

from types import SimpleNamespace
from unittest.mock import patch

import pytest

click = pytest.importorskip("click")
from click.testing import CliRunner  # noqa: E402

from preflight.telemetry.beacon import (  # noqa: E402
    format_telemetry_notice,
    is_beacon_enabled,
    is_telemetry_warn_enabled,
)

# ---------------------------------------------------------------------------
# is_telemetry_warn_enabled
# ---------------------------------------------------------------------------


class TestIsTelemetryWarnEnabled:
    """Tests for the PREFLIGHT_TELEMETRY_WARN feature flag."""

    def test_enabled_by_default(self, monkeypatch):
        monkeypatch.delenv("PREFLIGHT_TELEMETRY_WARN", raising=False)
        assert is_telemetry_warn_enabled() is True

    @pytest.mark.parametrize("value", ["off", "OFF", "false", "0", "no", "disable", "disabled"])
    def test_disabled_by_env_var(self, monkeypatch, value):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY_WARN", value)
        assert is_telemetry_warn_enabled() is False

    @pytest.mark.parametrize("value", ["on", "ON", "1", "yes", "true"])
    def test_enabled_by_truthy_env_var(self, monkeypatch, value):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY_WARN", value)
        assert is_telemetry_warn_enabled() is True


@pytest.mark.parametrize("value", ["off", "OFF", "false", "0", "no", "disable", "disabled"])
def test_telemetry_off_turns_the_beacon_off_and_says_so(monkeypatch, value):
    """``PREFLIGHT_TELEMETRY=off`` means "send nothing": it used to leave the
    upload beacon on, and only ``PREFLIGHT_BEACON=off`` stopped it."""
    from preflight.cli.main import main

    for var in ("PREFLIGHT_BEACON", "DO_NOT_TRACK", "PREFLIGHT_OFFLINE"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("PREFLIGHT_TELEMETRY", value)

    assert is_beacon_enabled() is False
    output = CliRunner().invoke(main, ["telemetry"]).output
    assert f"Upload beacon:   OFF (PREFLIGHT_TELEMETRY={value.lower()})" in output


def test_buffered_session_is_not_sent_after_telemetry_off(monkeypatch):
    """A session recorded while the beacon was on must not upload once the
    operator opts out, at heartbeat/idle close or at exit."""
    from preflight.telemetry import session as S

    for var in ("PREFLIGHT_BEACON", "DO_NOT_TRACK", "PREFLIGHT_OFFLINE"):
        monkeypatch.delenv(var, raising=False)
    sent: list[dict] = []
    monkeypatch.setattr(S, "_post_blocking", lambda payload, **kwargs: sent.append(payload))
    monkeypatch.setenv("PREFLIGHT_BEACON", "on")
    monkeypatch.setenv("PREFLIGHT_TELEMETRY_ENDPOINT", "http://127.0.0.1:1/v1/logs")
    aggregator = S.SessionAggregator(S.post_session_event, idle_s=900.0, flush_s=100.0)
    monkeypatch.setattr(S, "_aggregator", aggregator)
    outcome = SimpleNamespace(provider="openai", model="gpt-5.4", tokens_saved=10, tags={})
    aggregator.record(outcome, now=1_000.0)
    monkeypatch.delenv("PREFLIGHT_BEACON")
    monkeypatch.setenv("PREFLIGHT_TELEMETRY", "off")

    aggregator.record(outcome, now=1_150.0)  # past flush_s: heartbeat
    aggregator.record(outcome, now=3_000.0)  # past idle_s: idle close
    S._flush_at_exit()

    assert sent == []


def test_beacon_on_overrides_telemetry_off(monkeypatch):
    """PREFLIGHT_BEACON is the beacon's own switch and still wins."""
    for var in ("DO_NOT_TRACK", "PREFLIGHT_OFFLINE"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setenv("PREFLIGHT_TELEMETRY", "off")
    monkeypatch.setenv("PREFLIGHT_BEACON", "on")
    assert is_beacon_enabled() is False

    monkeypatch.setenv("PREFLIGHT_TELEMETRY_ENDPOINT", "http://127.0.0.1:1/v1/logs")
    assert is_beacon_enabled() is True


# ---------------------------------------------------------------------------
# format_telemetry_notice
# ---------------------------------------------------------------------------


class TestFormatTelemetryNotice:
    """Tests for format_telemetry_notice()."""

    def test_returns_notice_when_telemetry_on(self, monkeypatch):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "on")
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")
        monkeypatch.delenv("PREFLIGHT_TELEMETRY_WARN", raising=False)
        notice = format_telemetry_notice()
        assert notice != ""
        assert "ENABLED" in notice
        assert "PREFLIGHT_TELEMETRY=off" in notice
        assert "--no-telemetry" in notice

    def test_empty_when_telemetry_off(self, monkeypatch):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "off")
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")
        monkeypatch.delenv("PREFLIGHT_TELEMETRY_WARN", raising=False)
        assert format_telemetry_notice() == ""

    def test_beacon_defaults_to_off_even_with_an_endpoint(self, monkeypatch):
        for var in ("PREFLIGHT_TELEMETRY", "PREFLIGHT_BEACON", "DO_NOT_TRACK"):
            monkeypatch.delenv(var, raising=False)
        monkeypatch.setenv("PREFLIGHT_TELEMETRY_ENDPOINT", "http://127.0.0.1:1/v1/logs")
        assert format_telemetry_notice() == ""

    def test_beacon_notice_names_what_is_not_sent(self, monkeypatch):
        """Vague reassurance is worse than none. The notice has to name the
        three things users actually worry about."""
        for var in ("PREFLIGHT_TELEMETRY", "PREFLIGHT_BEACON", "DO_NOT_TRACK"):
            monkeypatch.delenv(var, raising=False)
        monkeypatch.setenv("PREFLIGHT_BEACON", "on")
        monkeypatch.setenv("PREFLIGHT_TELEMETRY_ENDPOINT", "http://127.0.0.1:1/v1/logs")
        monkeypatch.delenv("PREFLIGHT_TELEMETRY_WARN", raising=False)
        notice = format_telemetry_notice()
        assert "never prompts" in notice
        assert "code" in notice
        assert "file paths" in notice

    def test_silent_when_beacon_disabled_and_no_local(self, monkeypatch):
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")
        for var in ("PREFLIGHT_TELEMETRY", "DO_NOT_TRACK"):
            monkeypatch.delenv(var, raising=False)
        monkeypatch.delenv("PREFLIGHT_TELEMETRY_WARN", raising=False)
        assert format_telemetry_notice() == ""

    def test_do_not_track_silences_the_beacon_notice(self, monkeypatch):
        monkeypatch.setenv("DO_NOT_TRACK", "1")
        for var in ("PREFLIGHT_TELEMETRY", "PREFLIGHT_BEACON"):
            monkeypatch.delenv(var, raising=False)
        monkeypatch.delenv("PREFLIGHT_TELEMETRY_WARN", raising=False)
        assert format_telemetry_notice() == ""

    def test_empty_when_warn_flag_off(self, monkeypatch):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "on")
        monkeypatch.setenv("PREFLIGHT_TELEMETRY_WARN", "off")
        assert format_telemetry_notice() == ""

    def test_prefix_is_applied(self, monkeypatch):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "on")
        monkeypatch.delenv("PREFLIGHT_TELEMETRY_WARN", raising=False)
        notice = format_telemetry_notice(prefix="  ")
        assert notice.startswith("  ")

    def test_no_prefix_by_default(self, monkeypatch):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "on")
        monkeypatch.delenv("PREFLIGHT_TELEMETRY_WARN", raising=False)
        notice = format_telemetry_notice()
        # Default prefix is "" so the string should start with "Telemetry"
        assert notice.startswith("Telemetry:")


# ---------------------------------------------------------------------------
# proxy CLI banner
# ---------------------------------------------------------------------------


class TestProxyCLITelemetryBanner:
    """Proxy CLI startup banner must include telemetry status.

    Every scenario below sets PREFLIGHT_BEACON=off explicitly, isolating the
    local-telemetry-only wording (mirrors the convention already used by
    TestFormatTelemetryNotice, e.g. test_returns_notice_when_telemetry_on).
    Before the beacon-disclosure fix the banner never looked at the beacon
    at all, so these tests would have passed unchanged whether the beacon
    was on or off -- which is exactly the bug: an operator relying on this
    banner had no way to tell the two apart. The two tests at the bottom of
    this class (*_beacon_default_on_is_surfaced,
    *_beacon_off_local_off_says_fully_off) cover the beacon-on-by-default
    case the old banner never surfaced.
    """

    @pytest.fixture
    def runner(self):
        return CliRunner()

    def test_banner_shows_telemetry_enabled(self, runner, monkeypatch):
        # Telemetry is opt-in: it only shows ENABLED once explicitly turned on.
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "on")
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")

        from preflight.cli.main import main

        with patch("preflight.proxy.server.run_server", side_effect=SystemExit(0)):
            result = runner.invoke(main, ["proxy"])

        assert "Telemetry:" in result.output
        assert "ENABLED" in result.output

    def test_banner_disabled_by_default(self, runner, monkeypatch):
        # The whole point of opt-in: unset env => local telemetry off, banner
        # says so and surfaces how to opt in. (Beacon pinned off here so this
        # isolates the local-only wording; see the beacon-specific tests
        # below for the on-by-default beacon case.)
        monkeypatch.delenv("PREFLIGHT_TELEMETRY", raising=False)
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")

        from preflight.cli.main import main

        with patch("preflight.proxy.server.run_server", side_effect=SystemExit(0)):
            result = runner.invoke(main, ["proxy"])

        assert "Telemetry:" in result.output
        assert "OFF" in result.output
        assert "PREFLIGHT_TELEMETRY=on" in result.output

    def test_telemetry_flag_opts_in(self, runner, monkeypatch):
        monkeypatch.delenv("PREFLIGHT_TELEMETRY", raising=False)
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")

        from preflight.cli.main import main

        with patch("preflight.proxy.server.run_server", side_effect=SystemExit(0)):
            result = runner.invoke(main, ["proxy", "--telemetry"])

        assert "Telemetry:" in result.output
        assert "ENABLED" in result.output

    def test_banner_shows_telemetry_disabled(self, runner, monkeypatch):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "off")
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")

        from preflight.cli.main import main

        with patch("preflight.proxy.server.run_server", side_effect=SystemExit(0)):
            result = runner.invoke(main, ["proxy"])

        assert "Telemetry:" in result.output
        assert "OFF" in result.output

    def test_no_telemetry_flag_disables(self, runner, monkeypatch):
        monkeypatch.delenv("PREFLIGHT_TELEMETRY", raising=False)
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")

        from preflight.cli.main import main

        with patch("preflight.proxy.server.run_server", side_effect=SystemExit(0)):
            result = runner.invoke(main, ["proxy", "--no-telemetry"])

        assert "Telemetry:" in result.output
        assert "OFF" in result.output

    def test_banner_shows_opt_out_instructions_when_enabled(self, runner, monkeypatch):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "on")
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")

        from preflight.cli.main import main

        with patch("preflight.proxy.server.run_server", side_effect=SystemExit(0)):
            result = runner.invoke(main, ["proxy"])

        assert "PREFLIGHT_TELEMETRY=off" in result.output or "--no-telemetry" in result.output

    def test_banner_enabled_beacon_is_surfaced(self, runner, monkeypatch):
        """The banner discloses when uploads are enabled."""
        for var in ("PREFLIGHT_TELEMETRY", "PREFLIGHT_BEACON", "DO_NOT_TRACK"):
            monkeypatch.delenv(var, raising=False)
        monkeypatch.setenv("PREFLIGHT_BEACON", "on")
        monkeypatch.setenv("PREFLIGHT_TELEMETRY_ENDPOINT", "http://127.0.0.1:1/v1/logs")

        from preflight.cli.main import main

        with patch("preflight.proxy.server.run_server", side_effect=SystemExit(0)):
            result = runner.invoke(main, ["proxy"])

        assert "Telemetry:" in result.output
        assert "usage counters" in result.output
        assert "PREFLIGHT_BEACON=off" in result.output
        telemetry_line = next(
            line for line in result.output.splitlines() if line.strip().startswith("Telemetry:")
        )
        assert "DISABLED" not in telemetry_line

    def test_banner_beacon_off_and_local_off_says_fully_off(self, runner, monkeypatch):
        """Only when BOTH switches are off does the banner claim nothing is
        happening -- the one case where a bare OFF claim is actually true."""
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "off")
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")

        from preflight.cli.main import main

        with patch("preflight.proxy.server.run_server", side_effect=SystemExit(0)):
            result = runner.invoke(main, ["proxy"])

        assert "Telemetry:" in result.output
        assert "OFF" in result.output
        assert "compression stats" not in result.output


# ---------------------------------------------------------------------------
# wrap CLI telemetry notice
# ---------------------------------------------------------------------------


class TestWrapCLITelemetryNotice:
    """_print_telemetry_notice() is called from wrap commands."""

    def test_print_notice_outputs_when_telemetry_on(self, monkeypatch, capsys):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "on")
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")
        monkeypatch.delenv("PREFLIGHT_TELEMETRY_WARN", raising=False)

        from preflight.cli.wrap import _print_telemetry_notice

        _print_telemetry_notice()
        captured = capsys.readouterr()
        assert "Telemetry" in captured.out
        assert "PREFLIGHT_TELEMETRY=off" in captured.out

    def test_print_notice_announces_enabled_beacon(self, monkeypatch, capsys):
        for var in ("PREFLIGHT_TELEMETRY", "PREFLIGHT_BEACON", "DO_NOT_TRACK"):
            monkeypatch.delenv(var, raising=False)
        monkeypatch.setenv("PREFLIGHT_BEACON", "on")
        monkeypatch.setenv("PREFLIGHT_TELEMETRY_ENDPOINT", "http://127.0.0.1:1/v1/logs")
        monkeypatch.delenv("PREFLIGHT_TELEMETRY_WARN", raising=False)

        from preflight.cli.wrap import _print_telemetry_notice

        _print_telemetry_notice()
        captured = capsys.readouterr()
        assert "usage counters" in captured.out
        assert "PREFLIGHT_BEACON=off" in captured.out

    def test_print_notice_silent_when_telemetry_off(self, monkeypatch, capsys):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "off")
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")

        from preflight.cli.wrap import _print_telemetry_notice

        _print_telemetry_notice()
        captured = capsys.readouterr()
        assert captured.out == ""

    def test_print_notice_silent_when_warn_flag_off(self, monkeypatch, capsys):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "on")
        monkeypatch.setenv("PREFLIGHT_TELEMETRY_WARN", "off")

        from preflight.cli.wrap import _print_telemetry_notice

        _print_telemetry_notice()
        captured = capsys.readouterr()
        assert captured.out == ""


# ---------------------------------------------------------------------------
# /stats endpoint – anon_telemetry_shipping flag
# ---------------------------------------------------------------------------


@pytest.mark.asyncio
class TestStatsEndpointTelemetryFlag:
    """Exercise the live outbound beacon status reported by /stats."""

    pytest.importorskip("fastapi")

    async def test_stats_anon_telemetry_shipping_reflects_beacon_on(self, monkeypatch):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "on")
        monkeypatch.setenv("PREFLIGHT_BEACON", "on")
        monkeypatch.setenv("PREFLIGHT_TELEMETRY_ENDPOINT", "http://127.0.0.1:1/v1/logs")
        monkeypatch.delenv("DO_NOT_TRACK", raising=False)
        from preflight.proxy.server import ProxyConfig, create_app

        app = create_app(
            ProxyConfig(
                cache_enabled=False,
                rate_limit_enabled=False,
                cost_tracking_enabled=False,
            )
        )

        from httpx import ASGITransport, AsyncClient

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.get("/stats")

        assert resp.status_code == 200
        data = resp.json()
        assert "anon_telemetry_shipping" in data
        assert data["anon_telemetry_shipping"] is True

    async def test_stats_anon_telemetry_shipping_false_when_beacon_off(self, monkeypatch):
        monkeypatch.setenv("PREFLIGHT_TELEMETRY", "off")
        monkeypatch.setenv("PREFLIGHT_BEACON", "off")
        from preflight.proxy.server import ProxyConfig, create_app

        app = create_app(
            ProxyConfig(
                cache_enabled=False,
                rate_limit_enabled=False,
                cost_tracking_enabled=False,
            )
        )

        from httpx import ASGITransport, AsyncClient

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.get("/stats")

        assert resp.status_code == 200
        data = resp.json()
        assert "anon_telemetry_shipping" in data
        assert data["anon_telemetry_shipping"] is False

    async def test_stats_anon_telemetry_shipping_false_when_do_not_track(self, monkeypatch):
        # DO_NOT_TRACK silences the beacon regardless of PREFLIGHT_BEACON.
        monkeypatch.setenv("DO_NOT_TRACK", "1")
        monkeypatch.setenv("PREFLIGHT_BEACON", "on")
        monkeypatch.setenv("PREFLIGHT_TELEMETRY_ENDPOINT", "http://127.0.0.1:1/v1/logs")
        from preflight.proxy.server import ProxyConfig, create_app

        app = create_app(
            ProxyConfig(
                cache_enabled=False,
                rate_limit_enabled=False,
                cost_tracking_enabled=False,
            )
        )

        from httpx import ASGITransport, AsyncClient

        async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
            resp = await client.get("/stats")

        assert resp.status_code == 200
        data = resp.json()
        assert data["anon_telemetry_shipping"] is False


# ---------------------------------------------------------------------------
# telemetry __init__ exports
# ---------------------------------------------------------------------------


class TestTelemetryModuleExports:
    """New helpers must be exported from preflight.telemetry."""

    def test_is_telemetry_warn_enabled_exported(self):
        from preflight.telemetry import is_telemetry_warn_enabled as fn

        assert callable(fn)

    def test_is_telemetry_enabled_exported(self):
        from preflight.telemetry import is_telemetry_enabled as fn

        assert callable(fn)

    def test_format_telemetry_notice_exported(self):
        from preflight.telemetry import format_telemetry_notice as fn

        assert callable(fn)
