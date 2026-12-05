import re

from app.campus_themes import (
    CAMPUS_PALETTES,
    campus_theme,
    contrast_ratio,
)

HEX = re.compile(r"^#[0-9A-Fa-f]{6}$")
REQUIRED = {
    "accent",
    "accent_strong",
    "accent_soft",
    "accent_wash",
    "accent_border",
    "accent_light",
    "accent_ink",
    "accent_selection",
    "accent_glow",
    "accent_glow_soft",
    "accent_glow_strong",
    "secondary",
    "on_accent",
    "sidebar_from",
    "sidebar_to",
    "sidebar_glow",
    "hero_from",
    "hero_to",
}


def test_all_campus_themes_have_required_tokens():
    assert len(CAMPUS_PALETTES) == 19
    for code in CAMPUS_PALETTES:
        theme = campus_theme(code)
        assert REQUIRED <= theme.keys(), code
        for key in ("accent", "accent_strong", "accent_soft", "secondary", "on_accent"):
            assert HEX.match(theme[key]), (code, key, theme[key])


def test_campus_theme_contrast():
    for code in CAMPUS_PALETTES:
        theme = campus_theme(code)
        assert contrast_ratio(theme["accent"], theme["on_accent"]) >= 4.5, code
        assert contrast_ratio(theme["accent_ink"], theme["accent_soft"]) >= 4.5, code
        assert contrast_ratio("#dbe7f5", theme["sidebar_from"]) >= 4.5, code
        assert contrast_ratio("#9fb4cd", theme["sidebar_from"]) >= 4.5, code
        assert contrast_ratio("#9fb4cd", theme["sidebar_to"]) >= 4.5, code


def test_campus_theme_falls_back_to_bmcc():
    assert campus_theme("NOT_A_COLLEGE") == campus_theme("BMCC")


def test_dashboard_theme_changes_with_campus(member_client):
    member_client.post("/profile/campus", data={"campus": "HUNTER", "next": "/"})
    response = member_client.get("/")
    assert response.status_code == 200
    assert b'data-campus="HUNTER"' in response.data
    assert b"--accent: #4F2D7F" in response.data
    assert b"--sidebar-from:" in response.data

    member_client.post("/profile/campus", data={"campus": "LEHMAN", "next": "/"})
    response = member_client.get("/")
    assert response.status_code == 200
    assert b'data-campus="LEHMAN"' in response.data
    assert b"--accent: #0047AB" in response.data
    assert b"--accent: #4F2D7F" not in response.data
