"""Campus color palettes and derived CSS tokens."""

from __future__ import annotations

from collections import OrderedDict

from .cuny import DEFAULT_CAMPUS, is_valid_campus


CAMPUS_PALETTES: "OrderedDict[str, dict[str, str]]" = OrderedDict(
    [
        ("BARUCH", {"primary": "#05336B", "secondary": "#FFA400", "hover": "#03264F", "active": "#021B39"}),
        ("BMCC", {"primary": "#0058A4", "secondary": "#FF6600", "hover": "#004A8C", "active": "#002F5A"}),
        ("BRONX", {"primary": "#008375", "secondary": "#FFD100", "hover": "#00695E", "active": "#00443D"}),
        ("BROOKLYN", {"primary": "#861F41", "secondary": "#F1BE48"}),
        ("CCNY", {"primary": "#7D55C7", "secondary": "#F3D03E", "hover": "#6843B0", "active": "#3D256B"}),
        ("CITYTECH", {"primary": "#4760A9", "secondary": "#F7B11A"}),
        ("CSI", {"primary": "#1F6F96", "secondary": "#6A737B"}),
        ("GUTTMAN", {"primary": "#005DAA", "secondary": "#F26822"}),
        ("HOSTOS", {"primary": "#193768", "secondary": "#DA9F27"}),
        ("HUNTER", {"primary": "#4F2D7F", "secondary": "#C6A34F"}),
        ("JOHNJAY", {"primary": "#002D72", "secondary": "#FFC72C"}),
        ("KINGSBOROUGH", {"primary": "#0055A5", "secondary": "#F58025"}),
        ("LAGUARDIA", {"primary": "#C4262E", "secondary": "#1F2937"}),
        ("LEHMAN", {"primary": "#0047AB", "secondary": "#C5B358"}),
        ("MACAULAY", {"primary": "#C73A22", "secondary": "#7E8083"}),
        ("MEDGAR", {"primary": "#8A6A14", "secondary": "#D4AF37"}),
        ("QUEENS", {"primary": "#003366", "secondary": "#C8102E"}),
        ("QUEENSBOROUGH", {"primary": "#1C3056", "secondary": "#FFB339"}),
        ("YORK", {"primary": "#C8102E", "secondary": "#111111"}),
    ]
)


def _rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[index : index + 2], 16) for index in (0, 2, 4))


def _hex(rgb: tuple[int, int, int]) -> str:
    return "#" + "".join(f"{channel:02X}" for channel in rgb)


def _mix(first: str, second: str, first_weight: float) -> str:
    first_rgb = _rgb(first)
    second_rgb = _rgb(second)
    return _hex(
        tuple(
            round(first_rgb[index] * first_weight + second_rgb[index] * (1 - first_weight))
            for index in range(3)
        )
    )


def _rgba(value: str, alpha: float) -> str:
    red, green, blue = _rgb(value)
    return f"rgba({red}, {green}, {blue}, {alpha})"


def campus_theme(code: str | None) -> dict[str, str]:
    selected = code if is_valid_campus(code) else DEFAULT_CAMPUS
    palette = CAMPUS_PALETTES[selected]
    primary = palette["primary"]
    secondary = palette["secondary"]
    hover = palette.get("hover") or _mix(primary, "#000000", 0.82)
    active = palette.get("active") or _mix(primary, "#000000", 0.62)
    return {
        "accent": primary,
        "accent_strong": hover,
        "accent_soft": _mix(primary, "#FFFFFF", 0.10),
        "accent_wash": _mix(primary, "#FFFFFF", 0.05),
        "accent_border": _mix(primary, "#FFFFFF", 0.45),
        "accent_light": _mix(primary, "#FFFFFF", 0.62),
        "accent_ink": _mix(primary, "#000000", 0.72),
        "accent_selection": _mix(primary, "#FFFFFF", 0.78),
        "accent_glow": _rgba(primary, 0.28),
        "accent_glow_soft": _rgba(primary, 0.08),
        "accent_glow_strong": _rgba(primary, 0.35),
        "secondary": secondary,
        "on_accent": "#FFFFFF",
        # Carbon Web Components follow the selected campus as well.
        "cds_button_primary": primary,
        "cds_button_primary_hover": hover,
        "cds_button_primary_active": active,
        "sidebar_from": _mix(primary, "#071A33", 0.28),
        "sidebar_to": _mix(primary, "#04101F", 0.08),
        "sidebar_glow": _rgba(primary, 0.22),
        "hero_from": _mix(primary, "#071A33", 0.55),
        "hero_to": _mix(primary, "#000000", 0.92),
    }


def theme_style(theme: dict[str, str]) -> str:
    return "; ".join(f"--{name.replace('_', '-')}: {value}" for name, value in theme.items())


def relative_luminance(value: str) -> float:
    channels = []
    for channel in _rgb(value):
        normalized = channel / 255
        channels.append(
            normalized / 12.92
            if normalized <= 0.04045
            else ((normalized + 0.055) / 1.055) ** 2.4
        )
    red, green, blue = channels
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(first: str, second: str) -> float:
    first_luminance = relative_luminance(first)
    second_luminance = relative_luminance(second)
    lighter = max(first_luminance, second_luminance)
    darker = min(first_luminance, second_luminance)
    return (lighter + 0.05) / (darker + 0.05)
