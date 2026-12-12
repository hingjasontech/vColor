"""vColor application entry point."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QFont, QFontDatabase, QIcon
from PySide6.QtWidgets import QApplication

from . import __version__, theme
from .main_window import MainWindow
from .models import PaletteStore, default_data_dir


def _resource_path(*parts: str) -> Path:
    return Path(__file__).resolve().parent.joinpath("resources", *parts)


def _load_font(app: QApplication) -> str:
    path = _resource_path("fonts", "InterVariable.ttf")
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
    parser = argparse.ArgumentParser(
        prog="vcolor",
        description="A fast, focused desktop color project manager.",
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        help="Override the application data directory (useful for testing).",
    )
    parser.add_argument(
        "--benchmark-startup",
        action="store_true",
        help="Print time to first event-loop tick and exit.",
    )
    parser.add_argument(
        "--no-update-check",
        action="store_true",
        help="Skip the automatic GitHub release check for this run.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"vColor {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    started = time.perf_counter()
    args = build_parser().parse_args(argv)

    QApplication.setApplicationName("vColor")
    QApplication.setApplicationDisplayName("vColor")
    QApplication.setOrganizationName("vColor")
    app = QApplication([sys.argv[0]])
    app.setStyle("Fusion")
    _load_font(app)

    data_dir = args.data_dir or default_data_dir()
    store = PaletteStore(data_dir / "palettes.json")
    data = store.load()
    # Apply the saved theme before the first paint so the window never flashes
    # the wrong color scheme.
    theme.apply(app, data.theme_mode)
    theme.watch_system(app)

    icon_path = _resource_path("icon.png")
    if icon_path.exists():
        app.setWindowIcon(QIcon(str(icon_path)))

    window = MainWindow(store, __version__, check_updates=not args.no_update_check)
    window.load_data(data)
    if icon_path.exists():
        window.setWindowIcon(QIcon(str(icon_path)))
    window.show()

    if args.benchmark_startup:
        def finish_benchmark() -> None:
            app.processEvents()
            elapsed_ms = (time.perf_counter() - started) * 1000.0
            print(f"startup_ms={elapsed_ms:.1f}")
            app.quit()

        QTimer.singleShot(60, finish_benchmark)

    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
