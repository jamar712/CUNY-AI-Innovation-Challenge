# Carbon Builder and Carbon MCP

## Installed components

- **Carbon Builder skill:** `.opencode/skills/carbon-builder/`
- **Skill version:** 1.3.1
- **MCP server:** `carbon-mcp`
- **Server URL:** `https://mcp.carbondesignsystem.com/mcp`
- **OpenCode config:** `opencode.json`

The skill is project-scoped and committed with the repository so the same Carbon guidance is available to every team member.

## Current status

Carbon MCP is enabled in `opencode.json` and authenticated in the local OpenCode environment (`opencode mcp list` reports `carbon-mcp connected`). Other checkouts still need their own IBMid sign-in (see below). The Carbon Builder skill also remains under `.opencode/skills/carbon-builder/` as a static reference.

The app itself does not depend on the MCP server or IBMid at runtime: Carbon design work uses the locally vendored assets under `app/static/vendor/carbon/`.

## Authentication

Carbon MCP requires an IBMid sign-in. The server is not required for builds or tests.

If you do not have an IBMid, create one first at:

https://www.ibm.com/account/reg/us-en/signup

Then, from the project directory:

```powershell
& "$env:LOCALAPPDATA\opencode\opencode-cli.exe" mcp auth carbon-mcp
```

Alternatively, open OpenCode and use `/mcps`, select `carbon-mcp`, and complete the browser sign-in.

OAuth credentials are stored by OpenCode outside the repository. Never commit tokens, session IDs, or `.env` credentials.

## Verify installation

```powershell
& "$env:LOCALAPPDATA\opencode\opencode-cli.exe" debug skill
& "$env:LOCALAPPDATA\opencode\opencode-cli.exe" mcp list
```

The skill can still be listed explicitly, and `mcp list` should report `carbon-mcp connected` once authentication is complete. The project does not require MCP for the vendored design work.

## Vendored Carbon assets

Build the assets locally:

```powershell
npm install --prefix tools/carbon
npm run build --prefix tools/carbon
```

Outputs:

- `app/static/vendor/carbon/carbon.js`
- `app/static/vendor/carbon/theme.css`
- `app/static/vendor/carbon/fonts.css`
- `app/static/vendor/carbon/fonts/`

The app uses the vendored assets and does not require IBMid authentication or network access to Carbon at runtime.

## Using Carbon Builder

For Carbon component, usage, or accessibility work:

1. Load the `carbon-builder` skill.
2. Use the Carbon MCP tools rather than assuming component APIs from memory.
3. Apply the resulting guidance to the existing Flask/Jinja/CSS frontend.

Available Carbon MCP tools:

- `code_search`
- `docs_search`
- `get_charts`
- `labs_search`
- `code_audit`

Carbon Builder is optimized for React and Web Components. This project remains a server-rendered Flask application; do not add a Carbon runtime dependency or convert the frontend to React solely because the skill is installed.

## Updating

Download the newest skill archive:

```text
https://raw.githubusercontent.com/carbon-design-system/carbon-mcp/main/public/skills/carbon-builder.zip
```

Replace `.opencode/skills/carbon-builder/`, then start a new OpenCode session.

The `carbon-mcp` remote URL is maintained in `opencode.json`.
