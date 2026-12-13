"""Render the theme-aware screenshot gallery used by the website.

Run from the repository root:

    uv run python scripts/gallery.py

The script uses Qt's offscreen platform. It writes light and dark captures for
the main window, settings, color editor, and shortcuts pages to
``docs/gallery/{light,dark}/``. If the sibling ``../vColor-website`` repo is
present (or ``--website-dir`` is provided), it mirrors the rendered PNGs into
``public/assets/gallery/`` automatically.
"""

from __future__ import annotations

import argparse
import os
import shutil
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QFont, QFontDatabase  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from vcolor import __version__, theme  # noqa: E402
from vcolor.color_utils import DEFAULT_ACCENT  # noqa: E402
from vcolor.dialogs import ColorDialog  # noqa: E402
from vcolor.main_window import MainWindow  # noqa: E402
from vcolor.models import AppData, ColorEntry, PaletteStore, Project  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "gallery"
DEFAULT_WEBSITE_GALLERY = ROOT.parent / "vColor-website" / "public" / "assets" / "gallery"
WIDTH = 1600
HEIGHT = 1000

COLORS = [
    ("Background", "#0B0D12"),
    ("Surface", "#151A23"),
    ("Foreground", "#E6EDF7"),
    ("Muted", "#8B98AB"),
    ("Accent", DEFAULT_ACCENT),
    ("Success", "#3DD68C"),
    ("Warning", "#F5A524"),
    ("Danger", "#FF7B84"),
]


def build_data(mode: str) -> AppData:
    website = Project(
        name="Website",
        colors=[ColorEntry(name=name, hex=hex_value) for name, hex_value in COLORS],
        favorite=True,
    )
    mobile = Project(
        name="Mobile app",
        colors=[ColorEntry(name=name, hex=hex_value) for name, hex_value in COLORS[:5]],
    )
    brand = Project(
        name="Brand system",
        colors=[
            ColorEntry(name="Primary", hex=DEFAULT_ACCENT),
            ColorEntry(name="Ink", hex="#1D1D1F"),
            ColorEntry(name="Paper", hex="#F5F5F7"),
        ],
    )
    return AppData(
        projects=[website, mobile, brand],
        active_project_id=website.id,
        use_system_accent=False,
        accent_color=DEFAULT_ACCENT,
        theme_mode=mode,
    )


def load_font(app: QApplication) -> str:
    path = ROOT / "vcolor" / "resources" / "fonts" / "InterVariable.ttf"
    family = "Inter Variable"
    if path.exists():
        font_id = QFontDatabase.addApplicationFont(str(path))
        if font_id >= 0:
            families = QFontDatabase.applicationFontFamilies(font_id)
            if families:
                family = families[0]
    font = QFont(family)
    font.setPixelSize(14)
    app.setFont(font)
    return family


def render_theme(app: QApplication, mode: str) -> None:
    theme.apply(app, mode)
    with tempfile.TemporaryDirectory() as directory:
        store = PaletteStore(Path(directory) / "palettes.json")
        window = MainWindow(store, __version__)
        window._loaded = True
        window.set_data(build_data(mode))
        window.resize(WIDTH, HEIGHT)
        window.show()
        app.processEvents()

        destination = OUTPUT / mode
        destination.mkdir(parents=True, exist_ok=True)

        window.show_projects_page()
        app.processEvents()
        window.grab().save(str(destination / "main.png"))

        window.show_settings_page()
        app.processEvents()
        window.grab().save(str(destination / "settings.png"))

        window.show_shortcuts_page()
        app.processEvents()
        window.grab().save(str(destination / "shortcuts.png"))

        window.show_projects_page()
        app.processEvents()
        dialog = ColorDialog(
            window,
            title="Edit color",
            body="Fine-tune the value, name it, and copy any format.",
            action="Save color",
            name="Ocean blue",
            hex_value="#3584E4",
        )
        dialog.adjustSize()
        dialog.show()
        dialog.color_input.deselect()
        dialog.name_input.setFocus()
        dialog.name_input.deselect()
        app.processEvents()
        dialog.grab().save(str(destination / "editor.png"))
        dialog.close()
        window.close()

    print(f"Wrote {destination.relative_to(ROOT)}")


def sync_to_website(target: Path) -> None:
    for mode in ("light", "dark"):
        src_dir = OUTPUT / mode
        dst_dir = target / mode
        dst_dir.mkdir(parents=True, exist_ok=True)
        for png in sorted(src_dir.glob("*.png")):
            shutil.copy2(png, dst_dir / png.name)
    print(f"Synced gallery to {target}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Render vColor website gallery screenshots.")
    parser.add_argument(
        "--website-dir",
        type=Path,
        help="Optional path to vColor-website/public/assets/gallery to mirror PNGs into.",
    )
    parser.add_argument(
        "--no-sync",
        action="store_true",
        help="Skip mirroring screenshots into the sibling ../vColor-website repo.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    app = QApplication([])
    app.setStyle("Fusion")
    load_font(app)
    for mode in ("light", "dark"):
        render_theme(app, mode)

    if not args.no_sync:
        target = args.website_dir or (
            DEFAULT_WEBSITE_GALLERY if DEFAULT_WEBSITE_GALLERY.parent.exists() else None
        )
        if target is not None:
            sync_to_website(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
