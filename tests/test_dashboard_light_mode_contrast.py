"""Regression tests for light-mode dashboard contrast."""

from __future__ import annotations

import re

from preflight.dashboard import STATIC_DIR, get_dashboard_html


def _relative_luminance(hex_color: str) -> float:
    channels = [int(hex_color[index : index + 2], 16) / 255 for index in (1, 3, 5)]
    linear = [
        value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
        for value in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def _contrast_ratio(foreground: str, background: str) -> float:
    lighter, darker = sorted(
        (_relative_luminance(foreground), _relative_luminance(background)),
        reverse=True,
    )
    return (lighter + 0.05) / (darker + 0.05)


def test_savings_profile_badge_is_readable_in_light_mode() -> None:
    html = get_dashboard_html()
    css = (STATIC_DIR / "console.css").read_text()

    assert 'href="/dashboard/static/console.css"' in html
    assert 'class="console-profile"' in html
    assert re.search(
        r"\.console-profile \{[^}]*background: var\(--console-accent-soft\);"
        r"[^}]*color: var\(--console-accent\);",
        css,
    )
    light_theme = css.split(":root.dark", 1)[0]
    palette = dict(re.findall(r"--console-([\w-]+): (#[\da-f]{6});", light_theme))

    # WCAG AA requires at least 4.5:1 for normal-sized text.
    assert _contrast_ratio(palette["accent"], palette["accent-soft"]) >= 4.5
    assert _contrast_ratio(palette["muted"], palette["surface"]) >= 4.5
    assert _contrast_ratio(palette["muted"], palette["bg"]) >= 4.5
