# Design System

CUNY ClubHub uses a warm neutral design built on the IBM Carbon Design System v11 token model: warm gray surfaces and text, warm-neutral fallback actions, and blue-60 reserved for focus. When a student selects one of the featured colleges, the navigation, hero, primary actions, and highlights switch to that college's published brand palette. Cards stay white over a warm white page background, with photo-like category artwork and clear match/fit badges.

## Design tokens

The Carbon token map is the source of truth. It is defined in `tools/carbon/theme.scss` and compiled to `app/static/vendor/carbon/theme.css`. The app-level tokens below reference those Carbon custom properties, with the literal value shown as a fallback.

| Token | Value | Use |
|---|---|---|
| `--campus-primary` | `var(--cds-button-primary)` → `#272525` | Primary actions, links, active accents |
| `--campus-primary-hover` | `var(--cds-button-primary-hover)` → `#3c3838` | Primary action hover |
| `--campus-primary-strong` | `#171414` | Dark gradients, emphasis text |
| `--campus-primary-soft` | `var(--cds-layer-01)` → `#f7f3f2` | Secondary buttons, icon tiles |
| `--campus-accent` | `#565151` | Active-nav bar, hero eyebrow, accent dots on dark surfaces |
| `--campus-accent-strong` | `#565151` | Accent icons/text on light surfaces |
| `--campus-accent-soft` | `#e5e0df` | Accent chips, officer badges |
| `--campus-hero-a/b/c` | warm gray ramp | Hero and dark gradient surfaces |
| `--bg` | `var(--cds-background)` → `#faf9f8` | Page background |
| `--surface` | `var(--cds-layer-02)` → `#ffffff` | Cards, panels |
| `--surface-2` | `var(--cds-layer-01)` → `#f7f3f2` | Insets, hovers |
| `--text` | `var(--cds-text-primary)` → `#171414` | Primary text |
| `--muted` | `var(--cds-text-secondary)` → `#565151` | Metadata |
| `--border` | `var(--cds-border-subtle-01)` → `#e5e0df` | Borders and dividers |
| `--green` | `#0f9f6e` | Fit/match success |
| `--amber` | `#d97706` | Warnings, partial overlap |
| `--red` | `#dc2626` | Errors, conflicts |

### Campus brand palettes

The topbar campus picker sets `data-campus` on `<body>`. CSS then swaps the `--campus-*` custom properties. These four featured colleges use their published identity colors; all other campuses keep the warm neutral fallback.

| Campus | Primary | Primary hover | Accent | Accent soft |
|---|---|---|---|---|
| BMCC | `#0058a4` | `#004a8c` | `#ff6600` | `#fff0e6` |
| Baruch | `#05336b` | `#03264f` | `#ffa400` | `#fff3dd` |
| Bronx CC (BCC) | `#008375` | `#00695e` | `#ffd100` | `#fff8d6` |
| City College (CCNY) | `#7d55c7` | `#6843b0` | `#f3d03e` | `#fdf7d8` |

Sources: BMCC blue PMS 293 / orange PMS 021; Baruch Blue PMS 288 / orange PMS 137; BCC green PMS 327 / gold PMS 109; CCNY purple PMS 2665C / gold PMS 129C. The matching Carbon `--cds-button-primary*` tokens are overridden too, so Carbon web-component buttons match the app controls. Surfaces, borders, and text remain on the warm Carbon map so the campus colors never reduce readability. `$focus` stays blue-60.

### Carbon theme map

| Carbon token | Value | Carbon source |
|---|---|---|
| `$background` | `#faf9f8` | Custom warm white base |
| `$layer-01` | `#f7f3f2` | `warm-gray-10` |
| `$layer-02` | `#ffffff` | `white` |
| `$layer-hover-01` | `#f0e8e6` | `warm-gray-10-hover` |
| `$layer-selected-01` | `#e5e0df` | `warm-gray-20` |
| `$field-01` | `#f7f3f2` | `warm-gray-10` |
| `$field-hover-01` | `#e5e0df` | `warm-gray-20` |
| `$border-subtle-01` | `#e5e0df` | `warm-gray-20` |
| `$border-strong-01` | `#8f8b8b` | `warm-gray-50` |
| `$text-primary` | `#171414` | `warm-gray-100` |
| `$text-secondary` | `#565151` | `warm-gray-70` |
| `$text-helper` | `#726e6e` | `warm-gray-60` |
| `$icon-primary` | `#171414` | `warm-gray-100` |
| `$button-primary` | `#272525` | `warm-gray-90` |
| `$button-primary-hover` | `#3c3838` | `warm-gray-80` |
| `$button-primary-active` | `#171414` | `warm-gray-100` |
| `$focus` | `#0f62fe` | `blue-60` (kept for accessibility) |

Rebuild the theme after editing the map:

```bash
npm install --prefix tools/carbon
npm run build --prefix tools/carbon
```

Spacing follows an 8px base with 12/16/20/24/32px gaps. Cards use 14–22px radii and light warm shadows. Typography is IBM Plex Sans, vendored locally.

## Layout

- **Desktop:** fixed 274px sidebar; sticky topbar; content max-width 1540px; dashboard with a main column and 330px right rail.
- **Tablet:** sidebars and rails stack; club grids move to two columns.
- **Mobile:** off-canvas sidebar drawer; fixed bottom navigation; single-column cards; shorter hero; modals become near-full-width.
- **Auth:** split navy-branded panel and white form panel on desktop; compact brand header and form on mobile.

## Core components

| Component | Usage |
|---|---|
| Sidebar + mobile nav | Global navigation, role-aware officer tools, notification badge |
| Topbar | Search, campus chip, notification bell, profile |
| Hero | Welcome, interests, campus stats |
| Stat cards | My Clubs, Upcoming Events, Recommendations |
| Recommendation card | Artwork, match %, tags, explanation, join state |
| Event card | Date badge, title, time/location, schedule fit, RSVP, Google Calendar, ICS |
| Club card | Artwork, category, match %, meeting schedule, membership state |
| Quick actions | Find clubs, browse events, upload flyer, settings |
| Notification panel | Bell dropdown and full notification history |
| Notification settings | SMS primary, calendar email optional, alert types |
| Toggle switch | Accessible checkbox switch for preferences |
| Officer tools | Flyer upload, create event, announcements, outbox, analytics |
| Flyer review | Confidence chips, pre-filled form, raw OCR text, source preview |
| Analytics card | Health score, member/event/RSVP metrics, insights |
| Toasts | Success, info, error feedback |
| Empty states | Contextual guidance when lists are empty |

## Accessibility

- Semantic headings and landmarks.
- Visible focus rings and keyboard-operable dialogs/menus.
- Form labels and inline errors; error text tied to fields.
- ARIA live toast region.
- Sufficient text contrast; no meaning conveyed by color alone (fit badges include icons and labels).
- `prefers-reduced-motion` disables animations.
- Responsive verification at approximately 1440, 1024, 768, and 390 px.

## HTMX interaction rules

- Preserve stable fragment IDs.
- Update only the relevant card/panel.
- Use out-of-band swaps for global counters.
- Use server-rendered state, not optimistic client state.
- Provide normal POST/redirect behavior for primary forms.
- Show validation errors inline and a toast for successful actions.

## Carbon-aligned CUNY campus picker

The topbar campus selector follows the Carbon Dropdown anatomy. It inherits the selected campus's primary color for its leading icon, selected row, and swatch, while field, layer, border, text, and focus tokens stay Carbon-aligned. Reference: [Carbon Dropdown guidelines](https://www.carbondesignsystem.com/components/dropdown/usage/).

- Visible `Campus` label on wide screens; accessible label retained on compact screens.
- 40px field and 40px menu options.
- 14px field/option text; 12px label and helper text.
- Carbon field background/hover/focus/selected tokens.
- Menu elevation `0 2px 6px 0 rgba(0,0,0,.2)`.
- Alphabetical options; selected option uses a checkmark.
- Brand-color swatch per option; BMCC, Baruch, Bronx CC, and CCNY use their published colors.
- Scrollable menu with a search/filter field for the 19 undergraduate colleges.
- "All CUNY colleges" option for cross-campus browsing.
- Short labels in the menu; full college names are available to assistive technology and tooltips.
- Desktop menu is anchored to the field; mobile menu becomes a fixed sheet.
- Keyboard support: Enter/Space/Down opens, Up/Down navigates, Home/End jumps, Enter selects, Esc closes, Tab closes.
- Focus returns to the trigger after closing.
- Native `<noscript>` select fallback.

The rest of the application keeps the warm neutral surface palette and layers the selected campus's brand colors over it. Selecting a different college reloads the page and swaps the `data-campus` theme; "All CUNY" and unlisted colleges return to the warm neutral fallback.



## Locally vendored Carbon components

CUNY ClubHub uses official Carbon Web Components where they improve behavior and accessibility without replacing the Flask/Jinja architecture.

- Built from `@carbon/web-components` 2.69.0 and `@carbon/styles` 1.121.0.
- Assets live in `app/static/vendor/carbon/`.
- IBM Plex Sans is vendored locally.
- Carbon theme tokens are emitted from the warm neutral map in `tools/carbon/theme.scss`, which drives both Carbon components and the app-level palette.
- Active adoption: Carbon skip-to-content and Carbon buttons on authentication, preferences, notification settings, club forms, and modal publishing actions.
- Vendored for subsequent page migrations: search, toggle, tag, notification, and modal component modules.
- The Carbon MCP server is configured in `opencode.json` and requires a one-time IBMid sign-in; builds and tests do not depend on it.

See `tools/carbon/README.md` for the asset build workflow.
