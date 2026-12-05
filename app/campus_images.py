"""Local campus hero photographs and their Wikimedia Commons attribution."""

from __future__ import annotations

from collections import OrderedDict


CAMPUS_PHOTO_CREDITS: "OrderedDict[str, dict[str, str]]" = OrderedDict(
    [
        (
            "BARUCH",
            {
                "file": "baruch.jpg",
                "title": "Baruch College - Newman Vertical Campus from the ESB",
                "author": "Tony Hisgett",
                "license": "CC BY 2.0",
                "source": "https://commons.wikimedia.org/wiki/File:Baruch_College_-_Newman_Vertical_Campus_from_the_ESB_(4693812275).jpg",
            },
        ),
        (
            "BMCC",
            {
                "file": "bmcc.jpg",
                "title": "Borough of Manhattan Community College",
                "author": "Kidfly182",
                "license": "CC BY 4.0",
                "source": "https://commons.wikimedia.org/wiki/File:Borough_of_Manhattan_Comminity_College_001.jpg",
            },
        ),
        (
            "BRONX",
            {
                "file": "bronx.jpg",
                "title": "Bronx Community College campus",
                "author": "Hugo L. González",
                "license": "CC BY-SA 4.0",
                "source": "https://commons.wikimedia.org/wiki/File:Bronx_Community_College_campus_IMG_5212a_HLG.jpg",
            },
        ),
        (
            "BROOKLYN",
            {
                "file": "brooklyn.jpg",
                "title": "Brooklyn College campus",
                "author": "Beyond My Ken",
                "license": "CC BY-SA 4.0",
                "source": "https://commons.wikimedia.org/wiki/File:2016_Brooklyn_College_campus.jpg",
            },
        ),
        (
            "CCNY",
            {
                "file": "ccny.jpg",
                "title": "City College of New York",
                "author": "AllanMarcus2468",
                "license": "CC BY-SA 4.0",
                "source": "https://commons.wikimedia.org/wiki/File:City_College_of_New_York_(CCNY).jpg",
            },
        ),
        (
            "CITYTECH",
            {
                "file": "citytech.jpg",
                "title": "City Tech academic complex on Jay Street",
                "author": "Tdorante10",
                "license": "CC BY-SA 4.0",
                "source": "https://commons.wikimedia.org/wiki/File:Jay_St_Bklyn_td_44_-_City_Tech.jpg",
            },
        ),
        (
            "CSI",
            {
                "file": "csi.jpg",
                "title": "College of Staten Island campus",
                "author": "CUNY Academic Commons",
                "license": "CC BY 2.0",
                "source": "https://commons.wikimedia.org/wiki/File:College_of_Staten_Island_Campus_(6560390369).jpg",
            },
        ),
        (
            "GUTTMAN",
            {
                "file": "guttman.jpg",
                "title": "Guttman Community College",
                "author": "Rah neezy",
                "license": "CC BY-SA 3.0",
                "source": "https://commons.wikimedia.org/wiki/File:Guttman_Community_College.jpg",
            },
        ),
        (
            "HOSTOS",
            {
                "file": "hostos.jpg",
                "title": "Hostos Community College pedestrian walkway",
                "author": "Bigtimepeace",
                "license": "Public domain",
                "source": "https://commons.wikimedia.org/wiki/File:Hostos_Community_College_pedestrian_walkway.JPG",
            },
        ),
        (
            "HUNTER",
            {
                "file": "hunter.jpg",
                "title": "Hunter College Manhattan",
                "author": "J.S. Campbell, Jenmedia",
                "license": "CC BY-SA 4.0",
                "source": "https://commons.wikimedia.org/wiki/File:Jenmedia_images_hunter_college_manhattan_cropped_1.jpg",
            },
        ),
        (
            "JOHNJAY",
            {
                "file": "johnjay.jpg",
                "title": "John Jay College of Criminal Justice exterior",
                "author": "Professorcornbread",
                "license": "CC BY-SA 4.0",
                "source": "https://commons.wikimedia.org/wiki/File:John_Jay_College_of_Criminal_Justice_Exterior.jpg",
            },
        ),
        (
            "KINGSBOROUGH",
            {
                "file": "kingsborough.jpg",
                "title": "Kingsborough Community College",
                "author": "Jim.henderson",
                "license": "Public domain",
                "source": "https://commons.wikimedia.org/wiki/File:Kingsborough_CC_jeh.JPG",
            },
        ),
        (
            "LAGUARDIA",
            {
                "file": "laguardia.jpg",
                "title": "LaGuardia Community College campus",
                "author": "Tdorante10",
                "license": "CC BY-SA 4.0",
                "source": "https://commons.wikimedia.org/wiki/File:LaGuardia_Community_College_td_(2022-05-11)_14_-_Middle_College_High_School.jpg",
            },
        ),
        (
            "LEHMAN",
            {
                "file": "lehman.jpg",
                "title": "Lehman College South Field",
                "author": "Tdorante10",
                "license": "CC BY-SA 4.0",
                "source": "https://commons.wikimedia.org/wiki/File:From_the_4_Train_td_(2019-03-29)_13_-_Lehman_College_South_Field.jpg",
            },
        ),
        (
            "MACAULAY",
            {
                "file": "macaulay.jpg",
                "title": "Macaulay Honors College",
                "author": "Jim.henderson",
                "license": "CC BY-SA 4.0",
                "source": "https://commons.wikimedia.org/wiki/File:Macaulay_2_jeh.jpg",
            },
        ),
        (
            "MEDGAR",
            {
                "file": "medgar.jpg",
                "title": "Medgar Evers College Student Services Building",
                "author": "Tdorante10",
                "license": "CC BY-SA 4.0",
                "source": "https://commons.wikimedia.org/wiki/File:Medgar_Evers_College_td_(2022-04-09)_05_-_Student_Services_Building.jpg",
            },
        ),
        (
            "QUEENS",
            {
                "file": "queens.jpg",
                "title": "Frese Hall, Queens College",
                "author": "Nkabouris",
                "license": "CC0",
                "source": "https://commons.wikimedia.org/wiki/File:Frese_Hall.JPG",
            },
        ),
        (
            "QUEENSBOROUGH",
            {
                "file": "queensborough.jpg",
                "title": "Queensborough Community College",
                "author": "Jim.henderson",
                "license": "CC0",
                "source": "https://commons.wikimedia.org/wiki/File:Queensborough_CC_56Av_TdQ_jeh.jpg",
            },
        ),
        (
            "YORK",
            {
                "file": "york.jpg",
                "title": "York College campus view",
                "author": "The Theory of Knowledge",
                "license": "CC BY-SA 4.0",
                "source": "https://commons.wikimedia.org/wiki/File:York_College_Campus_View.jpg",
            },
        ),
    ]
)


def campus_hero_photo(code: str | None) -> dict[str, str] | None:
    """Return the local hero photo and credit for a campus code."""
    return CAMPUS_PHOTO_CREDITS.get(code or "")
