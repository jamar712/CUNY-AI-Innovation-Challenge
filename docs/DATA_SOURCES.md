# Data Sources

## Primary source

**CUNY Student Organizations Directory**  
https://www.cuny.edu/about/administration/offices/student-affairs/programs-services/student-life/student-organizations-directory/  
Directory data endpoint: `https://www.cuny.edu/wp-content/uploads/sites/4/cuny-dtables/b0bb123a565de45276c0494eb233edea.json`  
Retrieved: December 4, 2026.

The directory lists student organizations across CUNY colleges. This project uses the directory to select six representative demo clubs for each of the 19 undergraduate colleges:

- 11 senior colleges
- 7 community colleges
- Macaulay Honors College

Graduate and professional schools in the directory are excluded from the campus picker because the product scope is undergraduate clubs.

## Seed dataset

`app/seed_data/cuny_clubs.py` contains the selected names. Duplicate directory rows and obvious typos are normalized for display. Descriptions, meeting schedules, locations, categories, and artwork are generated demo data because the directory does not provide those fields.

### BMCC requirement

The BMCC demo includes the requested clubs:

- Business and Entrepreneurship Club — directory source name: “Business & Entrepreneur Club”
- Economics, Equality and Environment Academic Club
- Anime Club
- Computer Programming Club — directory source spelling normalized for display
- Photography Club
- FinTech and Innovation Society

### Display-name normalization

- CCNY's directory entry "ACM Association for Computing Machinery" and Medgar Evers College's "Association for Computer Machinery (ACM)" are both displayed as "Association for Computing Machinery (ACM)".
- BMCC's computer club is displayed as "Computer Programming Club" from a misspelled directory source.
- Guttman's media club is displayed as "Guttman Media Club" from a misspelled directory source.
- The BMCC business club is displayed as the requested "Business and Entrepreneurship Club"; the directory source is "Business & Entrepreneur Club".

### Six demo clubs per college

| CUNY college | Selected demo clubs |
|---|---|
| BMCC | Business and Entrepreneurship Club; Economics, Equality and Environment Academic Club; Anime Club; Computer Programming Club; Photography Club; FinTech and Innovation Society |
| Baruch College | Accounting Society; Actuarial Society; Alternative Investment Club; American Marketing Association; Archery Club; Association for Information Systems |
| Bronx Community College | African Student Association; BCC Student Government Association; Hip Hop Club; Muslim Student Association; Phi Theta Kappa; Spoken Word Club |
| Brooklyn College | Accounting Society; American Sign Language Club; American Medical Students Association; Anime and Manga Corps; Anthropology Club; Badminton Club |
| The City College of New York | Association for Computing Machinery (ACM); American Institute of Architecture Students; American Institute of Chemical Engineers; American Society of Civil Engineers CCNY Student Chapter; Arab Student Association of CCNY; Association for Ethnic Minority Issues |
| New York City College of Technology | American Society of Civil Engineers; American Society of Mechanical Engineers; Bangladesh Student Association; City Tech Pride Club; Data Science and Technology Innovation Club; Economics Club |
| College of Staten Island | African International Club; ALPFA CSI; Asian American Pacific Islander Club; Black Student Union; Japanese Visual Cultural Club; League of Historians |
| Guttman Community College | Abilities Club; Gaming Grizzlies; Guttman Media Club; Muslim Student Association; Phi Theta Kappa Honor Society; Stonewall LGBTQ+ Club |
| Hostos Community College | Animation Club; Caiman Swim Club; English Club; Hostos Environmental Club; The Rainbow Club; The Scholarship Club at Hostos |
| Hunter College | Accounting Society; Asian Student Union; Association of Business Students; Black Student Union; Dance Now; Girls Who Code |
| John Jay College of Criminal Justice | African Student Association; Artist United; Computer Science Society; Criminology Club; Forensic Science Society; International Criminal Justice |
| Kingsborough Community College | Art Club; Art History Club; International Student Union; Kingsborough Theater Club; Photo Club; Recreation Club |
| LaGuardia Community College | Entrepreneur Club; Film Club; International Students Club; Nutrition & Culinary Management Club; STEM Club; Theatre Club |
| Lehman College | African Students Association; Afrobeats Dance Club; Anime & Storytelling Club; Dance Ensemble; Film & Theatre Club; Hana Maru Club |
| Macaulay Honors College | Book Club; Chamber Music Society; Chess Club; Comedy Collective; D&D Guild; Macaulay Business Club |
| Medgar Evers College | Association for Computing Machinery (ACM); Caribbean Village; Creative Soul Art Club; Entrepreneurship & Technology Club; Haitian American Student Association; MEC Allstars Dance Team |
| Queens College | Anime Club; Arabian Club; Ascend Queens College Chapter; Business and Liberal Arts Student Association; Caribbean Student Association; Ceramics Club |
| Queensborough Community College | Art and Design Development Club; Bangladesh Student Association; Chemistry Club; Creative Writing Club; Criminal Justice Club; Health Sciences Student Club |
| York College | CUNY Coalition for Students with Disabilities at York College; Muslim Student Organization; National Association of Black Accountants; York College Music Club; York College Nursing Club; York Student Occupational Therapy Association |

## Generated account and event data

- Each campus has a demo officer account (`<campus>_officer`) and member account (`<campus>_member`).
- BMCC retains the primary demo accounts: `officer` and `member`.
- Each campus has one event and one announcement for campus-filtered demos.
- BMCC has three events plus sample in-app/SMS/calendar delivery records.
- All user, contact, meeting, location, and event details are fictional demo data.

## Images and flyer fixture

- Club artwork is locally generated SVG in `app/static/images/` unless a club-specific logo is configured.
- `tests/fixtures/sample_flyer.png` is a generated flyer used for OCR and review-flow tests.

## Campus hero photographs

Campus hero photographs are locally stored in `app/static/images/campuses/` and were downloaded from Wikimedia Commons. Each image is resized for web use. Author, license, and source links are recorded in `app/campus_images.py` and shown on the in-app Photo Credits page.

The 19 landscape campus photos use CC BY, CC BY-SA, CC0, or public-domain licenses. Attribution is provided in the app and each card links back to its Wikimedia Commons file page.

## Club logos

Nineteen clubs use logo crops supplied in the CUNY ClubHub logo boards. The trimmed PNG files live in `app/static/images/club-logos/` and are mapped to their clubs in `CLUB_IMAGE_OVERRIDES` in `app/seed.py`.

Source boards are stored in `data/source/` for reference.
