"""Theme tokens, application palettes, and the Qt stylesheet.

vColor supports a real light theme, a real dark theme, and a System mode that
follows the operating system. Every color used by the application lives here so
custom-painted widgets can be re-themed at runtime.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from .color_utils import (
    ColorError,
    DEFAULT_ACCENT,
    normalize_hex,
    readable_text_color,
)

THEME_MODES = ("system", "light", "dark")
THEME_LABELS = {"system": "System", "light": "Light", "dark": "Dark"}
DEFAULT_THEME_MODE = "system"


@dataclass(frozen=True, slots=True)
class Theme:
    name: str
    is_dark: bool
    app_bg: str
    sidebar_bg: str
    surface: str
    surface_hover: str
    surface_active: str
    surface_input: str
    card_bg: str
    card_border: str
    card_row_hover: str
    popup_bg: str
    dialog_bg: str
    border: str
    border_strong: str
    divider: str
    text: str
    text_soft: str
    text_muted: str
    text_dim: str
    control_bg: str
    control_hover: str
    control_pressed: str
    control_disabled: str
    sidebar_item_hover: str
    sidebar_item_selected: str
    sidebar_item_pressed: str
    scroll_handle: str
    scroll_handle_hover: str
    switch_off: str
    switch_off_hover: str
    switch_knob: str
    icon_hover_bg: str
    swatch_border: str
    preview_border: str
    toast_bg: str
    toast_border: str
    toast_action: str
    toast_action_hover_bg: str
    toast_action_hover_text: str
    banner_bg: str
    banner_border: str
    banner_text: str
    tooltip_bg: str
    tooltip_border: str
    tooltip_text: str
    menu_bg: str
    menu_border: str
    menu_separator: str
    keycap_bg: str
    keycap_border: str
    capture_bg: str
    capture_border: str
    danger: str
    danger_bg: str
    danger_bg_hover: str
    danger_bg_pressed: str
    success: str
    warning: str


DARK = Theme(
    name="dark",
    is_dark=True,
    app_bg="#202020",
    sidebar_bg="#2B2B2B",
    surface="#353535",
    surface_hover="#3C3C3C",
    surface_active="#414141",
    surface_input="#2E2E2E",
    card_bg="#303030",
    card_border="#393939",
    card_row_hover="#383838",
    popup_bg="#2D2D2D",
    dialog_bg="#252525",
    border="#3E3E3E",
    border_strong="#4A4A4A",
    divider="#3C3C3C",
    text="#F3F3F3",
    text_soft="#D7D7D7",
    text_muted="#A6A6A6",
    text_dim="#7C7C7C",
    control_bg="#1AFFFFFF",
    control_hover="#26FFFFFF",
    control_pressed="#4DFFFFFF",
    control_disabled="#0DFFFFFF",
    sidebar_item_hover="#0FFFFFFF",
    sidebar_item_selected="#1AFFFFFF",
    sidebar_item_pressed="#24FFFFFF",
    scroll_handle="#4A4A4A",
    scroll_handle_hover="#5A5A5A",
    switch_off="#21FFFFFF",
    switch_off_hover="#30FFFFFF",
    switch_knob="#FFFFFF",
    icon_hover_bg="#14FFFFFF",
    swatch_border="#26FFFFFF",
    preview_border="#26FFFFFF",
    toast_bg="#3A3A3A",
    toast_border="#4A4A4A",
    toast_action="#8AB4FF",
    toast_action_hover_bg="#293B82F6",
    toast_action_hover_text="#B4D0FF",
    banner_bg="#26364B",
    banner_border="#37506E",
    banner_text="#D7E5F8",
    tooltip_bg="#111111",
    tooltip_border="#3A3A3A",
    tooltip_text="#F0F0F0",
    menu_bg="#2C2C2C",
    menu_border="#444444",
    menu_separator="#414141",
    keycap_bg="#3A3A3A",
    keycap_border="#4A4A4A",
    capture_bg="#2C2C2C",
    capture_border="#3E3E3E",
    danger="#FF7B84",
    danger_bg="#26FF7B84",
    danger_bg_hover="#33FF7B84",
    danger_bg_pressed="#59FF7B84",
    success="#3DD68C",
    warning="#F5A524",
)

LIGHT = Theme(
    name="light",
    is_dark=False,
    app_bg="#F5F5F7",
    sidebar_bg="#ECECF0",
    surface="#FFFFFF",
    surface_hover="#F4F4F7",
    surface_active="#E8E8ED",
    surface_input="#FFFFFF",
    card_bg="#FFFFFF",
    card_border="#E3E3E8",
    card_row_hover="#F2F2F5",
    popup_bg="#FFFFFF",
    dialog_bg="#F7F7F9",
    border="#E2E2E7",
    border_strong="#C9C9CF",
    divider="#ECECF0",
    text="#1D1D1F",
    text_soft="#3A3A3C",
    text_muted="#6E6E73",
    text_dim="#8E8E93",
    control_bg="#0F000000",
    control_hover="#17000000",
    control_pressed="#24000000",
    control_disabled="#08000000",
    sidebar_item_hover="#0A000000",
    sidebar_item_selected="#12000000",
    sidebar_item_pressed="#1C000000",
    scroll_handle="#C7C7CC",
    scroll_handle_hover="#AEAEB2",
    switch_off="#29000000",
    switch_off_hover="#3B000000",
    switch_knob="#FFFFFF",
    icon_hover_bg="#0F000000",
    swatch_border="#2E000000",
    preview_border="#24000000",
    toast_bg="#FFFFFF",
    toast_border="#E2E2E7",
    toast_action="#0A66D6",
    toast_action_hover_bg="#1A0A66D6",
    toast_action_hover_text="#084FA6",
    banner_bg="#EAF2FE",
    banner_border="#C7DCFB",
    banner_text="#1B4275",
    tooltip_bg="#1D1D1F",
    tooltip_border="#3A3A3C",
    tooltip_text="#F5F5F7",
    menu_bg="#FFFFFF",
    menu_border="#D6D6DB",
    menu_separator="#EAEAEE",
    keycap_bg="#FFFFFF",
    keycap_border="#D2D2D7",
    capture_bg="#F0F0F3",
    capture_border="#DCDCE1",
    danger="#C4001D",
    danger_bg="#14C4001D",
    danger_bg_hover="#1FC4001D",
    danger_bg_pressed="#33C4001D",
    success="#0F7B3E",
    warning="#9A5B00",
)

THEMES = {"dark": DARK, "light": LIGHT}

# Runtime token globals. Custom-painted widgets read these at paint time so a
# theme switch only requires repainting the widget tree.
APP_BG = DARK.app_bg
SIDEBAR_BG = DARK.sidebar_bg
SURFACE = DARK.surface
SURFACE_HOVER = DARK.surface_hover
SURFACE_ACTIVE = DARK.surface_active
SURFACE_INPUT = DARK.surface_input
CARD_BG = DARK.card_bg
CARD_BORDER = DARK.card_border
CARD_ROW_HOVER = DARK.card_row_hover
POPUP_BG = DARK.popup_bg
DIALOG_BG = DARK.dialog_bg
BORDER = DARK.border
BORDER_STRONG = DARK.border_strong
DIVIDER = DARK.divider
TEXT = DARK.text
TEXT_SOFT = DARK.text_soft
TEXT_MUTED = DARK.text_muted
TEXT_DIM = DARK.text_dim
CONTROL_BG = DARK.control_bg
CONTROL_HOVER = DARK.control_hover
CONTROL_PRESSED = DARK.control_pressed
CONTROL_DISABLED = DARK.control_disabled
SIDEBAR_ITEM_HOVER = DARK.sidebar_item_hover
SIDEBAR_ITEM_SELECTED = DARK.sidebar_item_selected
SIDEBAR_ITEM_PRESSED = DARK.sidebar_item_pressed
SCROLL_HANDLE = DARK.scroll_handle
SCROLL_HANDLE_HOVER = DARK.scroll_handle_hover
SWITCH_OFF = DARK.switch_off
SWITCH_OFF_HOVER = DARK.switch_off_hover
SWITCH_KNOB = DARK.switch_knob
ICON_HOVER_BG = DARK.icon_hover_bg
SWATCH_BORDER = DARK.swatch_border
PREVIEW_BORDER = DARK.preview_border
TOAST_BG = DARK.toast_bg
TOAST_BORDER = DARK.toast_border
TOAST_ACTION = DARK.toast_action
TOAST_ACTION_HOVER_BG = DARK.toast_action_hover_bg
TOAST_ACTION_HOVER_TEXT = DARK.toast_action_hover_text
BANNER_BG = DARK.banner_bg
BANNER_BORDER = DARK.banner_border
BANNER_TEXT = DARK.banner_text
TOOLTIP_BG = DARK.tooltip_bg
TOOLTIP_BORDER = DARK.tooltip_border
TOOLTIP_TEXT = DARK.tooltip_text
MENU_BG = DARK.menu_bg
MENU_BORDER = DARK.menu_border
MENU_SEPARATOR = DARK.menu_separator
KEYCAP_BG = DARK.keycap_bg
KEYCAP_BORDER = DARK.keycap_border
CAPTURE_BG = DARK.capture_bg
CAPTURE_BORDER = DARK.capture_border
DANGER = DARK.danger
DANGER_BG = DARK.danger_bg
DANGER_BG_HOVER = DARK.danger_bg_hover
DANGER_BG_PRESSED = DARK.danger_bg_pressed
SUCCESS = DARK.success
WARNING = DARK.warning

ACCENT = DEFAULT_ACCENT
ACCENT_HOVER = DEFAULT_ACCENT
ACCENT_PRESSED = DEFAULT_ACCENT
ACCENT_TEXT = "#FFFFFF"
LINK = DEFAULT_ACCENT

_TOKENS: Theme = DARK
_REQUESTED_MODE = DEFAULT_THEME_MODE
_RESOLVED_MODE = "dark"
_WATCHED_APP = None

_TOKEN_NAMES = frozenset(
    name
    for name in asdict(DARK)
    if name not in {"name", "is_dark"}
)


def _shade(value: str, factor: float) -> str:
    """Lighten a hex color when ``factor`` is positive, darken it otherwise."""
    value = normalize_hex(value)
    channels = [int(value[index : index + 2], 16) for index in (1, 3, 5)]
    if factor >= 0:
        channels = [round(channel + (255 - channel) * factor) for channel in channels]
    else:
        channels = [round(channel * (1.0 + factor)) for channel in channels]
    return "#" + "".join(f"{max(0, min(255, channel)):02x}" for channel in channels)


def _install_tokens(tokens: Theme) -> None:
    global _TOKENS
    _TOKENS = tokens
    for name, value in asdict(tokens).items():
        if name in {"name", "is_dark"}:
            continue
        globals()[name.upper()] = value


def normalize_mode(mode: str | None) -> str:
    """Return a valid requested theme mode."""
    value = (mode or "").strip().lower()
    return value if value in THEME_MODES else DEFAULT_THEME_MODE


def is_dark() -> bool:
    return _TOKENS.is_dark


def current_mode() -> str:
    """The resolved mode ("light" or "dark")."""
    return _RESOLVED_MODE


def requested_mode() -> str:
    return _REQUESTED_MODE


def system_mode() -> str:
    """Resolve the operating system color scheme, falling back to the palette."""
    try:
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QGuiApplication, QPalette
    except ImportError:  # pragma: no cover - Qt is a hard dependency
        return "dark"

    hints = QGuiApplication.styleHints()
    scheme = hints.colorScheme()
    if scheme == Qt.ColorScheme.Light:
        return "light"
    if scheme == Qt.ColorScheme.Dark:
        return "dark"
    palette = QGuiApplication.palette()
    window = palette.color(QPalette.ColorRole.Window)
    return "dark" if window.lightness() < 128 else "light"


def resolve_mode(mode: str | None) -> str:
    mode = normalize_mode(mode)
    if mode == "system":
        return system_mode()
    return mode


def token(name: str) -> str:
    """Look up a current token value by its lowercase field name."""
    if name in _TOKEN_NAMES:
        return globals()[name.upper()]
    derived = {
        "accent": ACCENT,
        "accent_hover": ACCENT_HOVER,
        "accent_pressed": ACCENT_PRESSED,
        "accent_text": ACCENT_TEXT,
        "link": LINK,
    }
    return derived.get(name, name)


def resolve_color(value):
    """Resolve a token name, hex string, or QColor into a QColor."""
    from PySide6.QtGui import QColor

    if isinstance(value, QColor):
        return value
    if isinstance(value, str):
        return QColor(token(value))
    return QColor(value)


def _apply_accent(value: str | None) -> str:
    global ACCENT, ACCENT_HOVER, ACCENT_PRESSED, ACCENT_TEXT, LINK
    if value is None:
        value = DEFAULT_ACCENT
    try:
        ACCENT = normalize_hex(value)
    except (ColorError, AttributeError, TypeError):
        ACCENT = DEFAULT_ACCENT

    if _TOKENS.is_dark:
        ACCENT_HOVER = _shade(ACCENT, 0.12)
        ACCENT_PRESSED = _shade(ACCENT, -0.15)
        LINK = _shade(ACCENT, 0.28)
    else:
        ACCENT_HOVER = _shade(ACCENT, -0.08)
        ACCENT_PRESSED = _shade(ACCENT, -0.18)
        LINK = _shade(ACCENT, -0.20)
    # Prefer white labels on saturated accents (the familiar Apple/GNOME look),
    # but fall back to near-black for light accents such as yellow.
    from .color_utils import contrast_ratio

    ACCENT_TEXT = (
        "#FFFFFF"
        if contrast_ratio("#ffffff", ACCENT) >= 3.0
        else readable_text_color(ACCENT)
    )
    return ACCENT


def set_accent(value: str) -> str:
    """Set the runtime accent color and derive its hover/pressed variants."""
    return _apply_accent(value)


def set_mode(mode: str) -> str:
    """Install tokens and accent styling for a mode without touching an app."""
    global _REQUESTED_MODE, _RESOLVED_MODE
    _REQUESTED_MODE = normalize_mode(mode)
    _RESOLVED_MODE = resolve_mode(_REQUESTED_MODE)
    _install_tokens(THEMES[_RESOLVED_MODE])
    _apply_accent(ACCENT)
    return _RESOLVED_MODE


def build_palette():
    """Build the Qt palette for the current theme."""
    from PySide6.QtGui import QColor, QPalette

    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(APP_BG))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(TEXT))
    palette.setColor(QPalette.ColorRole.Base, QColor(SURFACE_INPUT))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(SURFACE))
    palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(TOOLTIP_BG))
    palette.setColor(QPalette.ColorRole.ToolTipText, QColor(TOOLTIP_TEXT))
    palette.setColor(QPalette.ColorRole.Text, QColor(TEXT))
    palette.setColor(QPalette.ColorRole.PlaceholderText, QColor(TEXT_DIM))
    palette.setColor(QPalette.ColorRole.Button, QColor(SURFACE))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(TEXT))
    palette.setColor(QPalette.ColorRole.BrightText, QColor(ACCENT_TEXT))
    palette.setColor(QPalette.ColorRole.Link, QColor(LINK))
    palette.setColor(QPalette.ColorRole.LinkVisited, QColor(ACCENT_PRESSED))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(ACCENT))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(ACCENT_TEXT))
    palette.setColor(QPalette.ColorRole.Light, QColor(CARD_BG))
    palette.setColor(QPalette.ColorRole.Midlight, QColor(CARD_BORDER))
    palette.setColor(QPalette.ColorRole.Mid, QColor(BORDER))
    palette.setColor(QPalette.ColorRole.Dark, QColor(BORDER_STRONG))
    palette.setColor(QPalette.ColorRole.Shadow, QColor("#000000"))
    palette.setColor(QPalette.ColorGroup.Disabled, QPalette.ColorRole.Text, QColor(TEXT_DIM))
    palette.setColor(
        QPalette.ColorGroup.Disabled,
        QPalette.ColorRole.ButtonText,
        QColor(TEXT_DIM),
    )
    palette.setColor(
        QPalette.ColorGroup.Disabled,
        QPalette.ColorRole.WindowText,
        QColor(TEXT_DIM),
    )
    return palette


def _refresh_widgets(app) -> None:
    for widget in app.allWidgets():
        try:
            refresh = getattr(widget, "refresh_theme", None)
            if callable(refresh):
                refresh()
            widget.update()
        except RuntimeError:
            # The widget was deleted while we were iterating.
            continue


def apply(app=None, mode: str | None = None, accent: str | None = None) -> str:
    """Apply a theme mode and accent to the running application."""
    global _REQUESTED_MODE, _RESOLVED_MODE, _WATCHED_APP
    if mode is not None:
        _REQUESTED_MODE = normalize_mode(mode)
    _RESOLVED_MODE = resolve_mode(_REQUESTED_MODE)
    _install_tokens(THEMES[_RESOLVED_MODE])
    _apply_accent(accent if accent is not None else ACCENT)

    if app is None:
        from PySide6.QtWidgets import QApplication

        app = QApplication.instance()
    if app is None:
        return _RESOLVED_MODE

    _WATCHED_APP = app
    app.setPalette(build_palette())
    app.setStyleSheet(build_stylesheet(app.font().family()))
    _refresh_widgets(app)
    return _RESOLVED_MODE


def apply_accent(app, value: str) -> str:
    """Apply an accent color without changing the current theme mode."""
    accent = _apply_accent(value)
    app.setPalette(build_palette())
    app.setStyleSheet(build_stylesheet(app.font().family()))
    _refresh_widgets(app)
    return accent


def watch_system(app=None) -> None:
    """Re-apply the theme when the OS switches color scheme in System mode."""
    global _WATCHED_APP
    if app is None:
        from PySide6.QtWidgets import QApplication

        app = QApplication.instance()
    if app is None:
        return
    _WATCHED_APP = app
    hints = app.styleHints()
    if not hasattr(hints, "colorSchemeChanged"):
        return
    try:
        hints.colorSchemeChanged.disconnect(_on_color_scheme_changed)
    except (RuntimeError, TypeError):
        pass
    hints.colorSchemeChanged.connect(_on_color_scheme_changed)


def _on_color_scheme_changed(_scheme) -> None:
    if _REQUESTED_MODE != "system" or _WATCHED_APP is None:
        return
    apply(_WATCHED_APP)


def build_stylesheet(font_family: str = "Inter Variable") -> str:
    return f"""
    * {{
        font-family: "{font_family}";
        color: {TEXT};
    }}

    QMainWindow, QWidget#Root, QWidget#MainContent {{
        background: {APP_BG};
    }}

    QWidget#Sidebar {{
        background: {SIDEBAR_BG};
    }}

    QLabel {{
        background: transparent;
    }}

    QLabel#SidebarTitle {{
        font-size: 24px;
        font-weight: 600;
        color: {TEXT};
    }}

    QLabel#PageTitle {{
        font-size: 16px;
        font-weight: 700;
        color: {TEXT};
    }}

    QPushButton {{
        background-color: {CONTROL_BG};
        border: 1px solid transparent;
        border-radius: 9px;
        color: {TEXT};
        font-size: 15px;
        font-weight: 700;
        min-height: 34px;
        padding: 0 17px;
    }}
    QPushButton:hover {{
        background-color: {CONTROL_HOVER};
    }}
    QPushButton:pressed {{
        background-color: {CONTROL_PRESSED};
    }}
    QPushButton:disabled {{
        background-color: {CONTROL_DISABLED};
        color: {TEXT_DIM};
    }}

    QPushButton#CreateProjectButton {{
        background-color: {CONTROL_BG};
        border: 1px solid transparent;
        border-radius: 17px;
        color: {TEXT};
        font-size: 15px;
        font-weight: 700;
        min-height: 34px;
        padding: 0 24px;
        text-align: center;
    }}
    QPushButton#CreateProjectButton:hover {{
        background-color: {CONTROL_HOVER};
    }}
    QPushButton#CreateProjectButton:pressed {{
        background-color: {CONTROL_PRESSED};
    }}

    QPushButton#PillButton {{
        background-color: {ACCENT};
        border: 1px solid transparent;
        border-radius: 22px;
        color: {ACCENT_TEXT};
        font-size: 15px;
        font-weight: 700;
        min-height: 44px;
        padding: 0 32px;
    }}
    QPushButton#PillButton:hover {{
        background-color: {ACCENT_HOVER};
    }}
    QPushButton#PillButton:pressed {{
        background-color: {ACCENT_PRESSED};
    }}

    QComboBox#FormatSelect {{
        background-color: {CONTROL_BG};
        border: 1px solid transparent;
        border-radius: 9px;
        color: {TEXT};
        font-size: 15px;
        min-height: 34px;
        padding-left: 12px;
        padding-right: 36px;
    }}
    QComboBox#FormatSelect:hover {{
        background-color: {CONTROL_HOVER};
        border-color: {ACCENT};
    }}
    QComboBox#FormatSelect:focus {{
        border-color: {ACCENT};
    }}
    QComboBox#FormatSelect:disabled {{
        color: {TEXT_DIM};
        background-color: {CONTROL_DISABLED};
    }}
    QComboBox#FormatSelect::drop-down {{
        border: none;
        width: 34px;
    }}
    QComboBox#FormatSelect::down-arrow {{
        image: none;
        width: 0;
        height: 0;
    }}
    QComboBox QAbstractItemView {{
        background: {POPUP_BG};
        border: 1px solid {BORDER_STRONG};
        border-radius: 10px;
        color: {TEXT};
        outline: 0;
        padding: 0;
        selection-background-color: transparent;
        selection-color: {TEXT};
    }}
    QComboBox QAbstractItemView::item {{
        border: none;
        min-height: 34px;
        padding-left: 12px;
        padding-right: 12px;
    }}

    QFrame#ColorListCard {{
        background: {CARD_BG};
        border: 1px solid {CARD_BORDER};
        border-radius: 12px;
    }}
    QFrame#ColorRow {{
        background: transparent;
        border: none;
    }}
    QFrame#ColorRow:hover {{
        background: {CARD_ROW_HOVER};
    }}
    QFrame#ColorRow[first="true"] {{
        border-top-left-radius: 11px;
        border-top-right-radius: 11px;
    }}
    QFrame#ColorRow[last="true"] {{
        border-bottom-left-radius: 11px;
        border-bottom-right-radius: 11px;
    }}
    QFrame#ColorListDivider {{
        background: {DIVIDER};
        border: none;
        margin-left: 16px;
        margin-right: 16px;
    }}
    QFrame#ColorRowActionSeparator {{
        background: {BORDER_STRONG};
        border: none;
        border-radius: 1px;
    }}

    QLabel#ColorName {{
        color: {TEXT};
        font-size: 14px;
        font-weight: 500;
    }}
    QLabel#ColorValue {{
        color: {TEXT_MUTED};
        font-size: 12px;
    }}
    QLabel#SidebarEmpty {{
        color: {TEXT_DIM};
        font-size: 13px;
        padding: 16px;
    }}

    QLabel#ProjectName {{
        background: transparent;
        color: {TEXT_SOFT};
        font-size: 16px;
        font-weight: 400;
    }}
    QFrame#ProjectItem[selected="true"] QLabel#ProjectName {{
        color: {TEXT};
        font-weight: 500;
    }}
    QFrame#ProjectItem {{
        background: transparent;
        border-radius: 10px;
    }}
    QFrame#ProjectItem:hover {{
        background: {SIDEBAR_ITEM_HOVER};
    }}
    QFrame#ProjectItem[selected="true"] {{
        background: {SIDEBAR_ITEM_SELECTED};
    }}
    QLabel#ProjectCount {{
        color: {TEXT_DIM};
        font-size: 12px;
    }}

    QScrollArea, QScrollArea > QWidget > QWidget {{
        background: transparent;
        border: none;
    }}
    QScrollBar:vertical {{
        background: transparent;
        width: 10px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background: {SCROLL_HANDLE};
        border-radius: 5px;
        min-height: 30px;
    }}
    QScrollBar::handle:vertical:hover {{
        background: {SCROLL_HANDLE_HOVER};
    }}
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical,
    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
        background: transparent;
        border: none;
        height: 0;
    }}
    QScrollBar:horizontal {{
        height: 0;
        width: 0;
    }}

    QLabel#EmptyTitle {{
        color: {TEXT};
        font-size: 20px;
        font-weight: 600;
    }}
    QLabel#EmptyBody {{
        color: {TEXT_MUTED};
        font-size: 15px;
    }}

    QDialog {{
        background: {DIALOG_BG};
    }}
    QLabel#DialogTitle {{
        color: {TEXT};
        font-size: 23px;
        font-weight: 600;
    }}
    QLabel#DialogBody {{
        color: {TEXT_MUTED};
        font-size: 14px;
    }}
    QLabel#FieldLabel {{
        color: {TEXT_SOFT};
        font-size: 13px;
        font-weight: 500;
    }}
    QLabel#ErrorLabel {{
        color: {DANGER};
        font-size: 13px;
    }}
    QLabel#HintLabel {{
        color: {TEXT_DIM};
        font-size: 12px;
    }}
    QLabel#ConversionKey {{
        font-size: 13px;
        color: {TEXT_MUTED};
    }}
    QLabel#ConversionValue {{
        font-size: 13px;
        color: {TEXT_SOFT};
    }}
    QLabel#ContrastLabel {{
        font-size: 12px;
        color: {TEXT_SOFT};
    }}
    QLabel#ToastLabel {{
        font-size: 14px;
        color: {TEXT};
    }}

    QListWidget#ExportProjectList {{
        background: {CARD_BG};
        border: 1px solid {CARD_BORDER};
        border-radius: 12px;
        outline: 0;
        padding: 6px;
    }}
    QListWidget#ExportProjectList::item {{
        border-radius: 8px;
        color: {TEXT};
        min-height: 38px;
        padding-left: 8px;
        padding-right: 10px;
    }}
    QListWidget#ExportProjectList::item:hover {{
        background: {CARD_ROW_HOVER};
    }}
    QListWidget#ExportProjectList::item:selected {{
        background: {SURFACE_ACTIVE};
        color: {TEXT};
    }}
    QListWidget#ExportProjectList::item:disabled {{
        color: {TEXT_DIM};
    }}

    QLineEdit {{
        background-color: {CONTROL_BG};
        border: 1px solid transparent;
        border-radius: 9px;
        color: {TEXT};
        font-size: 15px;
        min-height: 34px;
        padding: 0 10px;
        selection-background-color: {ACCENT};
        selection-color: {ACCENT_TEXT};
    }}
    QLineEdit:focus {{
        border-color: {ACCENT};
    }}
    QLineEdit[error="true"] {{
        border-color: {DANGER};
    }}

    QPushButton#PrimaryButton {{
        background-color: {ACCENT};
        border: 1px solid transparent;
        border-radius: 17px;
        color: {ACCENT_TEXT};
        font-size: 14px;
        font-weight: 600;
        min-height: 34px;
        padding: 0 18px;
    }}
    QPushButton#PrimaryButton:hover {{
        background-color: {ACCENT_HOVER};
    }}
    QPushButton#PrimaryButton:pressed {{
        background-color: {ACCENT_PRESSED};
    }}
    QPushButton#PrimaryButton:disabled {{
        background-color: {CONTROL_BG};
        color: {TEXT_DIM};
    }}
    QPushButton#SecondaryButton {{
        background-color: {CONTROL_BG};
        border: 1px solid transparent;
        border-radius: 17px;
        color: {TEXT};
        font-size: 14px;
        font-weight: 600;
        min-height: 34px;
        padding: 0 18px;
    }}
    QPushButton#SecondaryButton:hover {{
        background-color: {CONTROL_HOVER};
    }}
    QPushButton#SecondaryButton:pressed {{
        background-color: {CONTROL_PRESSED};
    }}
    QPushButton#DangerButton {{
        background-color: {DANGER_BG};
        border: 1px solid transparent;
        border-radius: 17px;
        color: {DANGER};
        font-size: 14px;
        font-weight: 600;
        min-height: 34px;
        padding: 0 18px;
    }}
    QPushButton#DangerButton:hover {{
        background-color: {DANGER_BG_HOVER};
    }}
    QPushButton#DangerButton:pressed {{
        background-color: {DANGER_BG_PRESSED};
    }}

    QFrame#DialogCard {{
        background: {CARD_BG};
        border: 1px solid {CARD_BORDER};
        border-radius: 14px;
    }}
    QFrame#PreviewCard {{
        background: {POPUP_BG};
        border: 1px solid {CARD_BORDER};
        border-radius: 14px;
    }}
    QFrame#Divider {{
        background: {BORDER};
        max-height: 1px;
        border: none;
    }}
    QFrame#ContrastPill {{
        background: {POPUP_BG};
        border: 1px solid {CARD_BORDER};
        border-radius: 10px;
    }}
    QFrame#Toast {{
        background: {TOAST_BG};
        border: 1px solid {TOAST_BORDER};
        border-radius: 12px;
    }}
    QPushButton#ToastAction {{
        background: transparent;
        border: none;
        border-radius: 6px;
        color: {TOAST_ACTION};
        font-size: 13px;
        font-weight: 600;
        min-height: 30px;
        padding: 0 10px;
    }}
    QPushButton#ToastAction:hover {{
        background: {TOAST_ACTION_HOVER_BG};
        color: {TOAST_ACTION_HOVER_TEXT};
    }}

    QFrame#UpdateBanner {{
        background: {BANNER_BG};
        border: 1px solid {BANNER_BORDER};
        border-radius: 12px;
    }}
    QLabel#UpdateBannerLabel {{
        color: {BANNER_TEXT};
        font-size: 13px;
        font-weight: 500;
    }}
    QPushButton#UpdateBannerAction {{
        background-color: {ACCENT};
        border: 1px solid transparent;
        border-radius: 8px;
        color: {ACCENT_TEXT};
        font-size: 13px;
        font-weight: 700;
        min-height: 28px;
        max-height: 28px;
        padding: 0 14px;
    }}
    QPushButton#UpdateBannerAction:hover {{
        background-color: {ACCENT_HOVER};
    }}
    QPushButton#UpdateBannerAction:pressed {{
        background-color: {ACCENT_PRESSED};
    }}

    QWidget#SettingsPage, QWidget#SettingsContent,
    QWidget#ShortcutsPage, QWidget#ShortcutsContent {{
        background: {APP_BG};
    }}
    QWidget#SettingsHeader {{
        background: {APP_BG};
        border: none;
    }}
    QLabel#SettingsHeaderTitle {{
        color: {TEXT};
        font-size: 16px;
        font-weight: 700;
    }}
    QLabel#SettingsGroupTitle {{
        color: {TEXT};
        font-size: 15px;
        font-weight: 700;
        padding-left: 4px;
    }}
    QFrame#SettingsGroupCard {{
        background: {CARD_BG};
        border: 1px solid {CARD_BORDER};
        border-radius: 12px;
    }}
    QWidget#SettingsRow {{
        background: transparent;
    }}
    QLabel#SettingsRowTitle {{
        color: {TEXT};
        font-size: 14px;
        font-weight: 500;
    }}
    QLabel#SettingsRowSubtitle {{
        color: {TEXT_MUTED};
        font-size: 12px;
    }}
    QLabel#SettingsValue {{
        color: {TEXT_MUTED};
        font-size: 13px;
    }}
    QFrame#SettingsDivider {{
        background: {DIVIDER};
        border: none;
        margin-left: 16px;
        margin-right: 16px;
    }}

    QLabel#ShortcutsHint {{
        color: {TEXT_MUTED};
        font-size: 13px;
    }}
    QLabel#Keycap {{
        background: {KEYCAP_BG};
        border: 1px solid {KEYCAP_BORDER};
        border-radius: 5px;
        color: {TEXT};
        font-size: 12px;
        font-weight: 600;
        padding: 2px 7px;
    }}
    QLabel#KeycapLarge {{
        background: {KEYCAP_BG};
        border: 1px solid {KEYCAP_BORDER};
        border-radius: 7px;
        color: {TEXT};
        font-size: 14px;
        font-weight: 600;
        padding: 4px 10px;
    }}
    QLabel#KeycapPlus {{
        color: {TEXT_DIM};
        font-size: 12px;
        font-weight: 500;
    }}
    QLabel#ShortcutPlaceholder {{
        color: {TEXT_DIM};
        font-size: 13px;
    }}
    QLabel#ShortcutPlaceholderLarge {{
        color: {TEXT_DIM};
        font-size: 15px;
    }}
    QFrame#ShortcutCapture {{
        background: {CAPTURE_BG};
        border: 1px solid {CAPTURE_BORDER};
        border-radius: 12px;
    }}
    QPushButton#LinkButton {{
        background: transparent;
        border: none;
        border-radius: 8px;
        color: {LINK};
        font-size: 13px;
        font-weight: 600;
        min-height: 30px;
        padding: 0 10px;
    }}
    QPushButton#LinkButton:hover {{
        background: {ICON_HOVER_BG};
    }}
    QPushButton#LinkButton:pressed {{
        background: {CONTROL_PRESSED};
    }}

    QMenu {{
        background: {MENU_BG};
        border: 1px solid {MENU_BORDER};
        border-radius: 8px;
        padding: 6px;
    }}
    QMenu::item {{
        border-radius: 6px;
        color: {TEXT};
        min-width: 180px;
        padding: 8px 24px 8px 12px;
    }}
    QMenu::item:selected {{
        background: {ACCENT};
        color: {ACCENT_TEXT};
    }}
    QMenu::separator {{
        background: {MENU_SEPARATOR};
        height: 1px;
        margin: 5px 8px;
    }}

    QToolTip {{
        background: {TOOLTIP_BG};
        border: 1px solid {TOOLTIP_BORDER};
        border-radius: 5px;
        color: {TOOLTIP_TEXT};
        padding: 5px 8px;
        font-size: 12px;
    }}

    QMessageBox {{
        background: {DIALOG_BG};
    }}
    QMessageBox QLabel {{
        color: {TEXT};
        font-size: 14px;
    }}
    """


# Initialise the module in the historical dark theme.
_install_tokens(DARK)
_apply_accent(DEFAULT_ACCENT)
