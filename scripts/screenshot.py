"""Render the README screenshot from the current UI.

Run from the repository root:

    uv run python scripts/screenshot.py               # docs/screenshot.png (dark)
    uv run python scripts/screenshot.py --theme light # docs/screenshot-light.png

The script uses Qt's offscreen platform, so it works without opening a window.
Regenerate the screenshots whenever the interface changes.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtGui import QFont, QFontDatabase  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

from vcolor import __version__, theme  # noqa: E402
from vcolor.color_utils import DEFAULT_ACCENT  # noqa: E402
from vcolor.main_window import MainWindow  # noqa: E402
from vcolor.models import AppData, ColorEntry, PaletteStore, Project  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
WIDTH = 1920
HEIGHT = 1080

COLORS = [
    ("Background", "#0b0d12"),
    ("Surface", "#151a23"),
    ("Foreground", "#e6edf7"),
    ("Muted", "#8b98ab"),
    ("Accent", DEFAULT_ACCENT),
    ("Success", "#3dd68c"),
    ("Warning", "#f5a524"),
    ("Danger", "#ff7b84"),
]


def build_data(mode: str) -> AppData:
    website = Project(
        name="Website",
        colors=[ColorEntry(name=name, hex=hex_value) for name, hex_value in COLORS],
        favorite=True,
    )
    mobile = Project(
        name="Mobile app",
        colors=[ColorEntry(name=name, hex=hex_value) for name, hex_value in COLORS[:4]],
    )
    brand = Project(
        name="Brand system",
        colors=[ColorEntry(name="Accent", hex=DEFAULT_ACCENT)],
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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Render a vColor screenshot.")
    parser.add_argument(
        "--theme",
        choices=("light", "dark"),
        default="dark",
        help="Theme to render (default: dark).",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output PNG path (default: docs/screenshot.png or screenshot-light.png).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    import tempfile

    args = build_parser().parse_args(argv)
    output = args.output or (
        ROOT / "docs" / f"screenshot{'-light' if args.theme == 'light' else ''}.png"
    )

    app = QApplication([])
    app.setStyle("Fusion")
    load_font(app)
    theme.apply(app, args.theme)

    with tempfile.TemporaryDirectory() as directory:
        store = PaletteStore(Path(directory) / "palettes.json")
        window = MainWindow(store, __version__)
        window._loaded = True
        window.set_data(build_data(args.theme))
        window.resize(WIDTH, HEIGHT)
        window.show()
        app.processEvents()

    if not window.grab().save(str(output)):
        raise SystemExit(f"Could not write {output}")
    window.close()
    print(f"Wrote {output.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
