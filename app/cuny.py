"""CUNY undergraduate colleges used by the campus picker and seed data."""

from __future__ import annotations

from collections import OrderedDict


DEFAULT_CAMPUS = "BMCC"

# Order: alphabetically by short label for the Carbon menu.
CUNY_CAMPUSES: "OrderedDict[str, dict[str, str]]" = OrderedDict(
    [
        ("BARUCH", {"short": "Baruch", "full": "Baruch College", "group": "senior"}),
        ("BMCC", {"short": "BMCC", "full": "Borough of Manhattan Community College", "group": "community"}),
        ("BRONX", {"short": "Bronx CC", "full": "Bronx Community College", "group": "community"}),
        ("BROOKLYN", {"short": "Brooklyn", "full": "Brooklyn College", "group": "senior"}),
        ("CCNY", {"short": "CCNY", "full": "The City College of New York", "group": "senior"}),
        ("CITYTECH", {"short": "City Tech", "full": "New York City College of Technology", "group": "senior"}),
        ("CSI", {"short": "CSI", "full": "College of Staten Island", "group": "senior"}),
        ("GUTTMAN", {"short": "Guttman", "full": "Stella and Charles Guttman Community College", "group": "community"}),
        ("HOSTOS", {"short": "Hostos", "full": "Hostos Community College", "group": "community"}),
        ("HUNTER", {"short": "Hunter", "full": "Hunter College", "group": "senior"}),
        ("JOHNJAY", {"short": "John Jay", "full": "John Jay College of Criminal Justice", "group": "senior"}),
        ("KINGSBOROUGH", {"short": "Kingsborough", "full": "Kingsborough Community College", "group": "community"}),
        ("LAGUARDIA", {"short": "LaGuardia", "full": "LaGuardia Community College", "group": "community"}),
        ("LEHMAN", {"short": "Lehman", "full": "Lehman College", "group": "senior"}),
        ("MACAULAY", {"short": "Macaulay", "full": "Macaulay Honors College", "group": "senior"}),
        ("MEDGAR", {"short": "Medgar Evers", "full": "Medgar Evers College", "group": "senior"}),
        ("QUEENS", {"short": "Queens", "full": "Queens College", "group": "senior"}),
        ("QUEENSBOROUGH", {"short": "Queensborough", "full": "Queensborough Community College", "group": "community"}),
        ("YORK", {"short": "York", "full": "York College", "group": "senior"}),
    ]
)

UNDERGRADUATE_CAMPUS_CODES = tuple(CUNY_CAMPUSES.keys())
CAMPUS_CODES = tuple(CUNY_CAMPUSES.keys())

# Directory "College" values map to our campus codes.
DIRECTORY_COLLEGE_CODES = {
    "Baruch College": "BARUCH",
    "BMCC": "BMCC",
    "Bronx Community College": "BRONX",
    "Brooklyn College": "BROOKLYN",
    "CCNY": "CCNY",
    "City Tech": "CITYTECH",
    "College of Staten Island": "CSI",
    "Guttman Community College": "GUTTMAN",
    "Hostos Community College": "HOSTOS",
    "Hunter College": "HUNTER",
    "John Jay College": "JOHNJAY",
    "Kingsborough Community College": "KINGSBOROUGH",
    "Laguardia Community College": "LAGUARDIA",
    "LaGuardia Community College": "LAGUARDIA",
    "Lehman College": "LEHMAN",
    "Macaulay Honors College": "MACAULAY",
    "Medgar Evers College": "MEDGAR",
    "Queens College": "QUEENS",
    "Queensborough Community College": "QUEENSBOROUGH",
    "York College": "YORK",
}


def campus_label(code: str | None, fallback: str = "BMCC") -> str:
    return CUNY_CAMPUSES.get(code or "", {}).get("short", fallback)


def campus_full_name(code: str | None, fallback: str = "Borough of Manhattan Community College") -> str:
    return CUNY_CAMPUSES.get(code or "", {}).get("full", fallback)


def is_valid_campus(code: str | None) -> bool:
    return bool(code) and code in CUNY_CAMPUSES


def resolved_campus(code: str | None) -> str:
    return code if is_valid_campus(code) else DEFAULT_CAMPUS


def campus_options() -> list[dict[str, str]]:
    return [
        {
            "code": code,
            "short": value["short"],
            "full": value["full"],
            "group": value["group"],
        }
        for code, value in CUNY_CAMPUSES.items()
    ]
