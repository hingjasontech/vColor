# AGENTS.md

vColor is a PySide6/Qt Widgets desktop color project manager for Linux, macOS,
and Windows. It deliberately ships **no theme catalog**. This file covers both
work on the app and generating palette files for users.

## Commands

```powershell
uv sync                    # creates .venv and installs locked deps + dev group
uv run python run.py       # run from source
uv run python -m vcolor    # equivalent entry point
```

- After changing dependencies in `pyproject.toml`, run `uv lock` and `uv sync`.
  Keep `requirements.txt` / `requirements-dev.txt` in sync for the pip fallback.
- Tests (PowerShell):
  ```powershell
  $env:QT_QPA_PLATFORM='offscreen'; uv run python scripts/run_tests.py
  ```
  On macOS/Linux: `QT_QPA_PLATFORM=offscreen uv run python scripts/run_tests.py`.
  Use `scripts/run_tests.py`, not raw `python -m unittest`: it force-exits
  before Qt's platform-plugin teardown, which can crash after a passing run.
- Single test:
  ```powershell
  $env:QT_QPA_PLATFORM='offscreen'; uv run python -m unittest tests.test_models.ModelTests.test_serialization_round_trip -v
  ```
  The suite is stdlib `unittest`, not pytest. It includes headless Qt UI tests,
  so prefer a single test or module while iterating. Ruff is configured in
  `pyproject.toml` (line length 100) but is not a project dependency; CI runs
  tests then builds, so do not invent lint/typecheck steps.
- After any UI change, regenerate the README image and website gallery:
  `uv run python scripts/screenshot.py` (writes `docs/screenshot.png` offscreen) and
  `uv run python scripts/gallery.py` (updates `docs/gallery/{light,dark}/` and mirrors
  into `../vColor-website/public/assets/gallery/` when present; CI also syncs to
  `hingjasontech/vColor-website` on pushes to `main`).
- Build and package:
  ```powershell
  uv run python scripts/build.py      # runs tests unless --skip-tests
  uv run python scripts/package.py    # release archives for this platform
  ```
  PyInstaller cannot cross-compile; build each platform on its target OS.
  See `docs/DEVELOPMENT.md` for installers, CI, and release details.
- Do not push, tag, or publish releases unless the user asks.

## Architecture

- Entry point is `vcolor/app.py:main`; `run.py` adds a local `.deps` fallback,
  and `python -m vcolor` calls the same `main`. `app.py` sets Fusion style, the
  dark palette, bundled Inter font, then constructs `MainWindow` and loads data
  on the first event-loop tick (`MainWindow.bootstrap`).
- `vcolor/models.py` holds `AppData`, `Project`, `ColorEntry`, and
  `PaletteStore`. The store writes `palettes.json` atomically and moves corrupt
  files aside. Never hand-edit the application data directory.
- `vcolor/main_window.py` owns the window, project list/rendering, autosave,
  shortcuts, drag-and-drop, import/export, and update banner. Persistence is
  gated by `MainWindow._loaded`; UI tests set it before calling `set_data`.
- Palette import flow: `import_project_files` -> `project_files.read_project_file`
  (2 MB cap) -> `palette_formats.import_palette`; each file becomes a project
  named from its file stem. Imports append and select the last new project;
  duplicate names become `Name (2)`, `Name (3)`, etc. Invalid files are skipped
  with a toast. Undo removes the imported projects.
- `vcolor/palette_formats.py` detects, parses, and writes all supported palette
  formats. `vcolor/project_files.py` handles file-name project naming and
  duplicate-name resolution. Batch export lives in
  `palette_formats.export_projects`: one palette file per project in a chosen
  folder, with existing names numbered instead of overwritten.
- UI is custom-painted Qt widgets (`widgets.py`, `dialogs.py`,
  `settings_page.py`, `shortcuts_page.py`) with runtime tokens and accent colors
  in `theme.py`; `system_accent.py` detects the OS accent.
- The version is duplicated. A release bump must update `vcolor/__init__.py`,
  `pyproject.toml`, `uv.lock` (run `uv lock`), and the macOS
  `CFBundleShortVersionString` / `CFBundleVersion` values in
  `packaging/vcolor.spec`. CI reads `__init__.py` and runs `uv sync --locked`.
  The release workflow runs on `v*` tags and on `main` pushes touching
  `__init__.py` or `pyproject.toml`.

## Palette files

A vColor project is a name plus a list of colors. The project name always comes
from the palette file's stem, so files stay interchangeable with GIMP,
Inkscape, Adobe apps, and codebases. Users import files explicitly with
**Import projects** in the sidebar, by dragging them onto the window, or with a
project's **Import colors into project** action. The app does not watch folders.
Every valid file becomes a new project; existing projects are never overwritten.
Invalid files are rejected with a notification.

Write the file somewhere the user can reach (the workspace, downloads, or a path
they choose). Never write into the vColor application data directory, and never
create `AGENTS.md`, schema files, or inbox folders there.

Supported formats for both import and export:

- CSS and SCSS variables
- JSON
- CSV and plain text hex lists
- XML
- SVG swatch sheets
- Adobe Swatch Exchange (`.ase`)
- Tailwind configs
- GIMP palettes (`.gpl`)

Canonical JSON export:

```json
[
  { "name": "background", "hex": "#101014" },
  { "name": "foreground", "hex": "#f2f2f7" }
]
```

- Write `colors` as an array of `{"name", "hex"}` objects. The reader also
  accepts a name-to-hex object, an array of hex strings, extended arrays with
  `hex`/`value` fields, and a `{"colors": [...]}` wrapper.
- Do not add `format`, `version`, `id`, `description`, `source`, `license`, or
  `tags` fields. vColor stores only project names, colors, and app settings.
- The old custom `vcolor.palette` JSON document is no longer supported and is
  rejected on import.
- Hex values are normalized to lowercase `#rrggbb`; invalid colors are skipped.
  A file with no valid colors is rejected.
- Name the file after the theme: `catppuccin-mocha.json` becomes **Catppuccin
  Mocha**. Real separators in the file name become spaces.
- Record the upstream `source` URL and `license` in your response or alongside
  the palette; vColor does not persist that metadata.

## Generating themes

1. **Fetch official colors** from the upstream project, repository, or docs.
   Do not invent or approximate hex values. Preserve the project's color names
   and intended order, and note the license and source URL.
2. **Write a palette file** in a supported format, using the theme name as the
   file name, and tell the user which file to import.
3. **Ask the user to import it** with **Import projects** or by dragging it onto
   the window.
4. **Verify** that the file is valid for its format and contains at least one
   `#rrggbb` color.

Theme notes:

- **Material 3** is seed-based. If the user supplies a seed color, use the
  official Material color utilities or generator to produce the tonal roles;
  otherwise use the published baseline scheme.
- **libadwaita** uses the named GNOME palette (Blue, Green, Yellow, Orange, Red,
  Purple, Brown, Light, and Dark steps).
- **Catppuccin** publishes all four flavors in its official palette repository.
- **Editor themes** such as Tokyo Night, Nord, and Dracula should come from the
  project's own color definitions, not third-party approximations.
- If the upstream source cannot be found, say which values are missing rather
  than guessing.

## Repository rules

- Do not add theme palette files to the repository unless the user explicitly
  asks. Theme palettes are user data, not source code.
- Do not hand-edit `palettes.json`; use the GUI.
- Report upstream `source` and `license` information accurately when converting
  a theme; vColor does not store that metadata.
