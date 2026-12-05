from __future__ import annotations

from datetime import datetime, time, timedelta

from sqlalchemy import select

from .cuny import UNDERGRADUATE_CAMPUS_CODES, campus_full_name, campus_label
from .extensions import db
from .models import (
    ROLE_MEMBER,
    ROLE_OFFICER,
    Announcement,
    AvailabilityWindow,
    Club,
    Event,
    EventRsvp,
    Membership,
    Notification,
    NotificationPreference,
    User,
    UserPreference,
)
from .seed_data.cuny_clubs import CUNY_CLUB_NAMES, infer_category


CATEGORY_STYLE = {
    "Technology": ("#2563eb", "images/club-cs.svg"),
    "AI/ML": ("#7c3aed", "images/club-ai.svg"),
    "Business": ("#059669", "images/club-finance.svg"),
    "Arts": ("#db2777", "images/club-photo.svg"),
    "Culture": ("#d97706", "images/club-debate.svg"),
    "Health": ("#0891b2", "images/club-wellness.svg"),
    "Service": ("#16a34a", "images/club-green.svg"),
    "Sports": ("#ea580c", "images/club-sports.svg"),
    "Gaming": ("#7c3aed", "images/club-gaming.svg"),
    "Other": ("#64748b", "images/club-generic.svg"),
}

CLUB_IMAGE_OVERRIDES = {
    ("BMCC", "Computer Programming Club"): "images/club-logos/bmcc-programming.png",
    ("BMCC", "Business and Entrepreneurship Club"): "images/club-logos/bmcc-business.png",
    ("BMCC", "Economics, Equality and Environment Academic Club"): "images/club-logos/bmcc-eee.png",
    ("BMCC", "Photography Club"): "images/club-logos/bmcc-photography.png",
    ("BMCC", "Anime Club"): "images/club-logos/bmcc-anime.png",
    ("BMCC", "FinTech and Innovation Society"): "images/club-logos/bmcc-fintech.png",
    ("BARUCH", "Accounting Society"): "images/club-logos/baruch-accounting.png",
    ("BARUCH", "Actuarial Society"): "images/club-logos/baruch-actuarial.png",
    ("BARUCH", "American Marketing Association"): "images/club-logos/baruch-marketing.png",
    ("BARUCH", "Association for Information Systems"): "images/club-logos/baruch-ais.png",
    ("BARUCH", "Alternative Investment Club"): "images/club-logos/baruch-alternative-investment.png",
    ("CCNY", "American Society of Civil Engineers CCNY Student Chapter"): "images/club-logos/ccny-asce.png",
    ("CCNY", "American Institute of Chemical Engineers"): "images/club-logos/ccny-aiche.png",
    ("BRONX", "BCC Student Government Association"): "images/club-logos/bronx-sga.png",
    ("BRONX", "Muslim Student Association"): "images/club-logos/bronx-msa.png",
    ("BRONX", "African Student Association"): "images/club-logos/bronx-african-student-association.png",
    ("BRONX", "Hip Hop Club"): "images/club-logos/bronx-hip-hop.png",
    ("BRONX", "Phi Theta Kappa"): "images/club-logos/bronx-phi-theta-kappa.png",
    ("BRONX", "Spoken Word Club"): "images/club-logos/bronx-spoken-word.png",
}

CATEGORY_DESCRIPTIONS = {
    "Technology": "A student-led technology community for building projects, learning new tools, and meeting peers who enjoy computing, engineering, and innovation.",
    "AI/ML": "Explore artificial intelligence, data, and machine learning through demos, discussions, and hands-on projects.",
    "Business": "Professional development, finance, entrepreneurship, and career-focused programming for students interested in business and economics.",
    "Arts": "A creative community for visual art, performance, media, and hands-on creative practice.",
    "Culture": "Celebrate identity, culture, language, and community through events, discussion, and shared traditions.",
    "Health": "Wellness, healthcare, fitness, and peer support programming for a healthier campus community.",
    "Service": "Community service, sustainability, advocacy, and projects that create visible campus and neighborhood impact.",
    "Sports": "Recreation, fitness, and team-based activities for students who want to stay active and build community.",
    "Gaming": "Games, anime, fandom, and playful community events for students with shared interests.",
    "Other": "A student organization connecting members through shared interests, leadership, and campus activities.",
}

MEETING_DAYS = [2, 3, 4, 1, 0, 5]
MEETING_TIMES = [time(17, 0), time(18, 0), time(16, 0), time(19, 0), time(15, 0), time(12, 0)]
CAMPUS_LOCATIONS = ["Student Center", "Library", "Campus Commons", "Club Lounge", "Room 2A", "Room 4B"]


def _add_preferences(user: User, campus: str, *, officer: bool = False) -> None:
    interests = (
        "Business, Entrepreneurship, Computer Science"
        if officer
        else "Culture, Arts, Technology, Community"
    )
    preference = UserPreference(
        user_id=user.id,
        interests=interests,
        free_text=(
            "Leadership, campus events, and building communities"
            if officer
            else "Creative projects, social impact, and meeting new people"
        ),
        commitment=4 if officer else 3,
        meeting_style="In person",
        timezone="America/New_York",
        campus=campus,
    )
    db.session.add(preference)
    db.session.flush()
    for day in (1, 3):
        db.session.add(
            AvailabilityWindow(
                preference_id=preference.id,
                day_of_week=day,
                start_time=time(16, 0),
                end_time=time(21, 0),
            )
        )
    db.session.add(
        NotificationPreference(
            user_id=user.id,
            sms_opt_in=False,
            phone="",
            calendar_email_opt_in=False,
            email="",
            event_alerts=True,
            announcement_alerts=True,
        )
    )


def _user(
    username: str,
    display_name: str,
    password: str,
    campus: str,
    *,
    officer: bool = False,
    admin: bool = False,
) -> User:
    user = User(
        username=username,
        username_key=username.lower(),
        display_name=display_name,
        is_admin=admin,
    )
    user.set_password(password)
    db.session.add(user)
    db.session.flush()
    _add_preferences(user, campus, officer=officer)
    return user


def _campus_users(campus: str, campus_index: int):
    short = campus_label(campus)
    if campus == "BMCC":
        officer = _user("officer", "Denzell R.", "Officer123!", campus, officer=True)
        members = [
            _user("member", "Maya Chen", "Member123!", campus),
            _user("jordan", "Jordan Lee", "Member123!", campus),
            _user("priya", "Priya Patel", "Member123!", campus),
        ]
        # Keep the BMCC demo accounts opted into SMS + calendar email.
        for user in [officer, *members]:
            preference = user.notification_preference
            preference.sms_opt_in = True
            preference.phone = "+12125550147" if user is officer else "+12125550188"
            preference.calendar_email_opt_in = True
            preference.email = f"{user.username}@example.com"
        return officer, members

    slug = campus.lower()
    officer = _user(f"{slug}_officer", f"{short} Officer", "Officer123!", campus, officer=True)
    member = _user(f"{slug}_member", f"{short} Student", "Member123!", campus)
    return officer, [member]


def _club_for(campus: str, name: str, index: int, officer: User) -> Club:
    category = infer_category(campus, name)
    accent, category_image = CATEGORY_STYLE.get(category, CATEGORY_STYLE["Other"])
    image = CLUB_IMAGE_OVERRIDES.get((campus, name), category_image)
    return Club(
        name=name,
        category=category,
        campus=campus,
        description=f"{CATEGORY_DESCRIPTIONS.get(category, CATEGORY_DESCRIPTIONS['Other'])} Join {name} at {campus_full_name(campus)}.",
        meeting_day=MEETING_DAYS[index % len(MEETING_DAYS)],
        meeting_start=MEETING_TIMES[index % len(MEETING_TIMES)],
        meeting_end=(datetime.combine(datetime.today(), MEETING_TIMES[index % len(MEETING_TIMES)]) + timedelta(hours=1, minutes=30)).time(),
        location=f"{CAMPUS_LOCATIONS[index % len(CAMPUS_LOCATIONS)]}, {campus_label(campus)}",
        contact_email="",
        accent=accent,
        image=image,
        created_by_id=officer.id,
    )


def sync_club_images() -> None:
    changed = False
    for (campus, name), image in CLUB_IMAGE_OVERRIDES.items():
        club = db.session.scalar(
            select(Club).where(Club.campus == campus, Club.name == name)
        )
        if club and club.image != image:
            club.image = image
            changed = True
    if changed:
        db.session.commit()


def ensure_demo_admin() -> None:
    if db.session.scalar(select(User).where(User.is_admin.is_(True))):
        return
    _user(
        "admin",
        "CUNY Administrator",
        "Admin123!",
        "BMCC",
        admin=True,
    )
    db.session.commit()


def seed_demo(force: bool = False) -> bool:
    if db.session.query(User).count() > 0 and not force:
        return False
    if force:
        for table in reversed(db.metadata.sorted_tables):
            db.session.execute(table.delete())
        db.session.commit()

    campus_order = ["BMCC", *[code for code in UNDERGRADUATE_CAMPUS_CODES if code != "BMCC"]]
    campus_data = {}
    all_clubs: dict[str, list[Club]] = {}

    for campus_index, campus in enumerate(campus_order):
        officer, members = _campus_users(campus, campus_index)
        clubs = []
        for index, name in enumerate(CUNY_CLUB_NAMES[campus]):
            club = _club_for(campus, name, index, officer)
            db.session.add(club)
            clubs.append(club)
        db.session.flush()
        all_clubs[campus] = clubs

        for club in clubs:
            db.session.add(Membership(user_id=officer.id, club_id=club.id, role=ROLE_OFFICER))
            for member in members:
                db.session.add(Membership(user_id=member.id, club_id=club.id, role=ROLE_MEMBER))
        campus_data[campus] = {"officer": officer, "members": members, "clubs": clubs}

    now = datetime.now().replace(minute=0, second=0, microsecond=0)
    events_by_campus: dict[str, list[Event]] = {}

    # BMCC gets three events so the primary demo stays rich.
    bmcc = campus_data["BMCC"]
    bmcc_events = [
        (bmcc["clubs"][0], "BMCC Welcome Club Mixer", 2, time(18, 0), time(20, 0), "BMCC Student Center", "Business"),
        (bmcc["clubs"][1], "Economics, Equality & Environment Forum", 4, time(17, 0), time(19, 0), "BMCC Library", "Business"),
        (bmcc["clubs"][2], "Anime Club Kickoff", 6, time(17, 0), time(19, 0), "BMCC Club Lounge", "Gaming"),
    ]
    bmcc_event_objects = []
    for club, title, days, start, end, location, category in bmcc_events:
        day = now + timedelta(days=days)
        event = Event(
            club_id=club.id,
            title=title,
            description=f"Meet students, learn about {club.name}, and find your place at BMCC.",
            start_at=datetime.combine(day.date(), start),
            end_at=datetime.combine(day.date(), end),
            location=location,
            category=category,
            created_by_id=bmcc["officer"].id,
        )
        db.session.add(event)
        bmcc_event_objects.append(event)
    events_by_campus["BMCC"] = bmcc_event_objects
    db.session.flush()

    for campus_index, campus in enumerate(campus_order[1:], start=1):
        data = campus_data[campus]
        club = data["clubs"][0]
        day = now + timedelta(days=2 + campus_index)
        start = time(18, 0)
        end = time(20, 0)
        event = Event(
            club_id=club.id,
            title=f"{campus_label(campus)} Club Fair",
            description=f"Discover student organizations at {campus_full_name(campus)} and meet club leaders.",
            start_at=datetime.combine(day.date(), start),
            end_at=datetime.combine(day.date(), end),
            location=f"{campus_label(campus)} Student Center",
            category=club.category,
            created_by_id=data["officer"].id,
        )
        db.session.add(event)
        events_by_campus[campus] = [event]
    db.session.flush()

    for campus in campus_order:
        data = campus_data[campus]
        club = data["clubs"][0]
        db.session.add(
            Announcement(
                club_id=club.id,
                title=f"Welcome to {club.name}",
                body=f"Join this club to hear about meetings, events, and opportunities at {campus_full_name(campus)}.",
                author_id=data["officer"].id,
            )
        )

    # Event RSVPs keep the demo dashboard populated.
    for event in events_by_campus["BMCC"][:2]:
        db.session.add(EventRsvp(event_id=event.id, user_id=campus_data["BMCC"]["members"][0].id))
    for campus in campus_order[1:]:
        event = events_by_campus[campus][0]
        db.session.add(EventRsvp(event_id=event.id, user_id=campus_data[campus]["members"][0].id))

    bmcc_member = campus_data["BMCC"]["members"][0]
    first_event = events_by_campus["BMCC"][0]
    db.session.add(
        Notification(
            user_id=bmcc_member.id,
            club_id=first_event.club_id,
            event_id=first_event.id,
            kind="event",
            channel="IN_APP",
            title=f"Event reminder: {first_event.title}",
            body=f"{first_event.title} is coming up at {first_event.location}.",
            status="SIMULATED",
        )
    )
    db.session.add(
        Notification(
            user_id=bmcc_member.id,
            club_id=bmcc["clubs"][0].id,
            kind="announcement",
            channel="IN_APP",
            title=f"{bmcc['clubs'][0].name} posted an update",
            body=f"Welcome to {bmcc['clubs'][0].name}. Check the club page for upcoming events.",
            status="SIMULATED",
        )
    )
    for channel in ("SMS", "CALENDAR_EMAIL"):
        db.session.add(
            Notification(
                user_id=bmcc_member.id,
                club_id=first_event.club_id,
                event_id=first_event.id,
                kind="event",
                channel=channel,
                title=f"New event: {first_event.title}",
                body=f"{first_event.club.name} · {first_event.date_label} · {first_event.time_label} · {first_event.location}",
                status="SIMULATED",
                attempts=1,
            )
        )

    _user("admin", "CUNY Administrator", "Admin123!", "BMCC", admin=True)
    db.session.commit()
    return True
