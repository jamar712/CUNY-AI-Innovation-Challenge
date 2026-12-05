# Carbon Design System Integration

## Overview

This project integrates IBM Carbon Design System v11 into a Flask/Jinja application. Carbon Web Components and theme tokens are vendored locally under `app/static/vendor/carbon/`; no React build step is required. The markup and CSS snippets below are component references, not a separate application stack.

---

## CDN Setup

Add to your base Thymeleaf layout (`src/main/resources/templates/layout.html`):

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>CUNY AI Club Hub</title>

  <!-- IBM Plex Sans font -->
  <link rel="stylesheet"
    href="https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&display=swap" />

  <!-- Carbon Design System v11 styles (g10 light theme) -->
  <link rel="stylesheet"
    href="https://unpkg.com/@carbon/styles@1/css/styles.css" />

  <link rel="stylesheet" th:href="@{/css/app.css}" />
</head>
<body class="cds--g10">
  <!-- Carbon Header -->
  <header class="cds--header" role="banner">
    <a class="cds--header__name" href="/">
      <span class="cds--header__name--prefix">CUNY</span>&nbsp;AI Hub
    </a>
    <nav class="cds--header__nav" aria-label="Main navigation">
      <ul class="cds--header__menu-bar">
        <li><a class="cds--header__menu-item" href="/clubs">Clubs</a></li>
        <li><a class="cds--header__menu-item" href="/events">Events</a></li>
        <li><a class="cds--header__menu-item" href="/dashboard">Dashboard</a></li>
      </ul>
    </nav>
  </header>

  <!-- Main content -->
  <main class="cds--content" th:replace="~{::main-content}"></main>

  <!-- Carbon Icons SVG sprite -->
  <script src="https://unpkg.com/@carbon/icons/es/index.js"></script>
</body>
</html>
```

---

## Grid Layout

Carbon uses a **16-column** responsive grid:

```html
<div class="cds--grid">
  <div class="cds--row">
    <div class="cds--col-lg-4 cds--col-md-4 cds--col-sm-4">
      <!-- Club Card -->
    </div>
  </div>
</div>
```

---

## Component Patterns

### Club Card (Carbon Tile)

```html
<div class="cds--tile cds--tile--clickable">
  <span class="cds--tag cds--tag--blue">Technology</span>
  <h3 class="cds--productive-heading-02">Coding Club</h3>
  <p class="cds--body-long-01">Weekly meetups for CUNY coders.</p>
  <button class="cds--btn cds--btn--primary cds--btn--sm">Join</button>
</div>
```

---

### Search Bar

```html
<div class="cds--search cds--search--lg" role="search">
  <label class="cds--label" for="club-search">Search clubs</label>
  <input class="cds--search-input" type="search" id="club-search"
    placeholder="Search by name or category" />
  <button class="cds--search-close" type="button" aria-label="Clear search"></button>
</div>
```

---

### Inline Notification (AI result)

```html
<div class="cds--inline-notification cds--inline-notification--success"
     role="alert" aria-live="polite">
  <div class="cds--inline-notification__details">
    <p class="cds--inline-notification__title">Extraction complete</p>
    <p class="cds--inline-notification__subtitle">Event details have been filled in automatically.</p>
  </div>
</div>
```

---

### InlineLoading (AI processing)

```html
<div class="cds--inline-loading" aria-live="polite">
  <div class="cds--loading cds--loading--small" role="progressbar">
    <svg class="cds--loading__svg" viewBox="0 0 100 100">
      <title>Loading</title>
      <circle class="cds--loading__background" cx="50%" cy="50%" r="44" />
      <circle class="cds--loading__stroke" cx="50%" cy="50%" r="44" />
    </svg>
  </div>
  <p class="cds--inline-loading__text">Analyzing flyer...</p>
</div>
```

---

### Modal (Confirm RSVP)

```html
<div class="cds--modal is-visible" role="dialog" aria-modal="true"
     aria-labelledby="modal-heading">
  <div class="cds--modal-container">
    <div class="cds--modal-header">
      <p class="cds--modal-header__heading" id="modal-heading">Confirm RSVP</p>
      <button class="cds--modal-close" type="button" aria-label="Close modal"></button>
    </div>
    <div class="cds--modal-content">
      <p>Are you sure you want to RSVP to <strong>Tech Talk 2026</strong>?</p>
    </div>
    <div class="cds--modal-footer">
      <button class="cds--btn cds--btn--secondary" type="button">Cancel</button>
      <button class="cds--btn cds--btn--primary" type="submit">Confirm</button>
    </div>
  </div>
</div>
```

---

## Theme Overrides (`tools/carbon/theme.scss`)

CUNY ClubHub overrides Carbon's default cool gray / IBM blue theme with a warm neutral map. The compiled tokens are written to `app/static/vendor/carbon/theme.css` and consumed by both Carbon components and the app-level palette in `app/static/css/styles.css`.

On top of that base, the selected campus injects `--accent-*`, sidebar, hero, and Carbon `--cds-button-*` tokens onto `<body>` from `app/campus_themes.py`. BMCC, Baruch, Bronx CC, and CCNY use their published identity colors. Carbon surfaces, borders, text, and focus stay on the warm neutral map; campus colors drive navigation, heroes, primary actions, and highlights.

```scss
@use '@carbon/styles/scss/colors' as colors;
@use '@carbon/styles/scss/theme' with (
  $theme: (
    background: #faf9f8,                       // custom warm white
    layer-01: colors.$warm-gray-10,            // #f7f3f2
    layer-02: colors.$white,                   // #ffffff
    border-subtle-01: colors.$warm-gray-20,    // #e5e0df
    text-primary: colors.$warm-gray-100,       // #171414
    text-secondary: colors.$warm-gray-70,      // #565151
    button-primary: colors.$warm-gray-90,      // #272525
    button-primary-hover: colors.$warm-gray-80,// #3c3838
    focus: colors.$blue-60                     // #0f62fe
  )
);

:root {
  @include theme.theme();
}
```

Keep `$focus` on blue-60: blue is intentionally retained for focus so keyboard focus stays visible against every campus palette. Rebuild with:

```bash
npm install --prefix tools/carbon
npm run build --prefix tools/carbon
```

---

## Accessibility Notes

- Carbon components ship with correct ARIA roles and keyboard navigation
- Always include `aria-label` on icon-only buttons
- Use `aria-live="polite"` on AI result containers for screen reader announcements
- Run [IBM Equal Access Checker](https://www.ibm.com/able/toolkit/tools/) before demo
