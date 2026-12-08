"""Telemetry state for Preflight.

Two independent switches, because they answer two different questions:

``PREFLIGHT_TELEMETRY`` — **off by default, opt-in.** Aggregates stats locally
for the in-process collector and the ``/stats`` / ``/v1/telemetry`` endpoints.
Never leaves the machine.

``PREFLIGHT_BEACON`` — **off by default.** Set it to ``on`` and set
``PREFLIGHT_TELEMETRY_ENDPOINT`` to send anonymous session counters. Disable with
``PREFLIGHT_BEACON=off``, ``PREFLIGHT_TELEMETRY=off``, ``DO_NOT_TRACK=1``, or
offline mode. See
:mod:`preflight.telemetry.session` for the exact payload and
``deploy/beacon/worker.js`` for what the receiver does with it.

Operational metrics are separate again, and go to *your own* OpenTelemetry
collector via ``PREFLIGHT_OTEL_METRICS_*``. The collector is configured separately.

Keeping these separate matters: an operator who turned on local stats has not
thereby agreed to upload anything, and must not start doing so on upgrade. The
one crossing is deliberate and only ever turns the upload off: an explicit
``PREFLIGHT_TELEMETRY=off`` reads as "send nothing", so the beacon honours it.
"""

from __future__ import annotations

import os

_OFF_VALUES = frozenset(("off", "false", "0", "no", "disable", "disabled"))
_ON_VALUES = frozenset(("on", "true", "1", "yes", "enable", "enabled"))


def is_telemetry_enabled() -> bool:
    """Check if local telemetry collection is enabled (off by default, opt-in).

    Fail-closed: only enabled when PREFLIGHT_TELEMETRY is set to an explicit
    on-value (on/true/1/yes/enable/enabled). Anything else — including unset,
    empty, or an unrecognized value — leaves it disabled. Local collection only
    feeds the in-process collector and the ``/stats`` endpoint; nothing is
    transmitted to the upload endpoint.
    """
    from preflight.offline import is_offline

    if is_offline():
        return False
    val = os.environ.get("PREFLIGHT_TELEMETRY", "").lower().strip()
    return val in _ON_VALUES


BEACON_DEFAULT_ON = False


def beacon_endpoint() -> str | None:
    """Return the operator-configured receiver, if any."""
    return os.environ.get("PREFLIGHT_TELEMETRY_ENDPOINT", "").strip() or None


def beacon_off_reason() -> str | None:
    """Name the setting that turns the anonymous upload beacon off, or ``None`` when on.

    Default is :data:`BEACON_DEFAULT_ON`. Checked in this order, first match wins:

    * offline mode — no network is no network;
    * ``DO_NOT_TRACK`` — the cross-tool convention, honoured because a user who
      has already stated this preference should not have to state it again;
    * ``PREFLIGHT_BEACON`` — the beacon's own switch; an explicit on-value keeps
      the beacon on even when local stats are off;
    * ``PREFLIGHT_TELEMETRY=off`` (or false/0/no/disable/disabled) — people set
      the telemetry switch to mean "send nothing", so an explicit off stops the
      upload too.

    Only an explicit *off* on ``PREFLIGHT_TELEMETRY`` reaches the beacon. Its
    *on* still means only "aggregate stats locally": turning on local stats must
    never be read as agreeing to upload.

    The result is what ``preflight telemetry`` prints, so it is the variable and
    value as the operator wrote them (lowercased), e.g. ``PREFLIGHT_TELEMETRY=off``.
    """
    from preflight.offline import OFFLINE_ENV, is_offline

    if is_offline():
        return f"{OFFLINE_ENV} (offline mode)"
    dnt = os.environ.get("DO_NOT_TRACK", "").lower().strip()
    if dnt and dnt not in _OFF_VALUES:
        return f"DO_NOT_TRACK={dnt}"
    raw = os.environ.get("PREFLIGHT_BEACON", "").lower().strip()
    if raw in _OFF_VALUES:
        return f"PREFLIGHT_BEACON={raw}"
    if raw in _ON_VALUES:
        return None if beacon_endpoint() else "PREFLIGHT_TELEMETRY_ENDPOINT is unset"
    local = os.environ.get("PREFLIGHT_TELEMETRY", "").lower().strip()
    if local in _OFF_VALUES:
        return f"PREFLIGHT_TELEMETRY={local}"
    return None if BEACON_DEFAULT_ON else "default (opt-in)"


def is_beacon_enabled() -> bool:
    """Check if the anonymous upload beacon is enabled; see :func:`beacon_off_reason`.

    Uploads require explicit opt-in and a configured endpoint.
    """
    return beacon_off_reason() is None


def is_telemetry_warn_enabled() -> bool:
    """Check if telemetry warnings are enabled (feature flag, on by default).

    Set PREFLIGHT_TELEMETRY_WARN=off to suppress startup/wrap notices.
    This is a build/pack-time feature flag intended for operators who want
    to disable the notice without disabling telemetry itself.
    """
    val = os.environ.get("PREFLIGHT_TELEMETRY_WARN", "on").lower().strip()
    return val not in _OFF_VALUES


def format_telemetry_notice(*, prefix: str = "") -> str:
    """Return a single-line telemetry notice suitable for CLI output.

    Args:
        prefix: Optional leading whitespace / box-drawing prefix.

    Returns an empty string when telemetry or warnings are disabled so callers
    can unconditionally include the result in their output.
    """
    if not is_telemetry_warn_enabled():
        return ""

    beacon = is_beacon_enabled()
    local = is_telemetry_enabled()
    if not beacon and not local:
        return ""

    if beacon:
        return (
            f"{prefix}Telemetry:    anonymous usage counters — never prompts, code, or file "
            "paths. See: preflight telemetry --show | Off: PREFLIGHT_BEACON=off"
        )
    return (
        f"{prefix}Telemetry:    ENABLED (local aggregate stats only — nothing sent externally) | "
        "Disable: PREFLIGHT_TELEMETRY=off or --no-telemetry"
    )
