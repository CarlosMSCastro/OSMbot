"""The OSMbot window (D-024): a Windows program around the same bot loop as the console.

It opens small, on the start screen (Abrir · Login · Sair). "Abrir" shows a loading sign, runs ``run_active`` in a
background thread that sends the board here, and grows to the full board once the game has been read. Iniciar,
Parar and Login are in the menu "Bot" and in the tray icon; the warnings and errors in Ver → Avisos e erros.
Ver → Dados opens the study of the logged matches (``gui/data_window.py``; reads ``logs/`` only).
The window also reads the board itself (GETs only) every 3 min and on Ver → Atualizar, bot busy or not (D-027).
While the bot works, closing the window (X) only hides it; the tray icon (the logo with a green dot when working,
grey when stopped) opens it again or quits. No Windows notifications (owner, 2026-10-08).
"""
from __future__ import annotations

import ctypes
import os
import re
import subprocess
import sys
import threading
import time
import traceback
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QEvent, QLockFile, QObject, QPoint, QPointF, QRectF, QSize, Qt, QTimer, Signal
from PySide6.QtGui import (QAction, QColor, QCursor, QFont, QFontDatabase, QFontMetrics, QIcon, QImage, QImageReader, QPainter, QPainterPath, QPalette, QPen,
                           QPixmap, QRegion)
from PySide6.QtWidgets import (QAbstractItemView, QApplication, QCheckBox, QDialog, QFrame, QGraphicsColorizeEffect, QGridLayout, QGroupBox, QHBoxLayout, QLabel,
                               QMainWindow, QMenu, QMessageBox, QProxyStyle, QPushButton, QScrollArea, QSizePolicy, QStackedWidget, QStyle,
                               QSystemTrayIcon, QTableWidget, QTableWidgetItem, QToolTip, QVBoxLayout, QWidget)

from osmbot import __version__
from osmbot.i18n import LANGUAGES, get_pref, language, load_language, set_language, set_pref, tr
from osmbot.gui.view import BLUE, GREEN, GREY, ORANGE, RED, YELLOW, board_view, mission_ready, newest, pitch_spots

COLOURS = {GREEN: "#5cd17a", BLUE: "#7cc4ff", YELLOW: "#f5c542", GREY: "#8f95b8", RED: "#ff6b6b", ORANGE: "#ff9f43",
           None: "#eef0ff"}
BACKGROUND, CARD, LINE = "#0b0f2a", "rgba(16, 20, 50, 232)", "#2d3366"  # night-stadium blues (D-030)
TEXT, MUTED, ACCENT, ACCENT_LIGHT, RING_TRACK = "#eef0ff", "#8f95b8", "#8b8cf8", "#b9baff", "#2a2f5a"
STILL_ARC = "#4a5080"  # a stadium part standing still
BACKGROUND_FILE = Path(__file__).resolve().parent / "assets" / "fundo.jpg"  # the board's background picture (D-030)
FONT_FILE = Path(__file__).resolve().parent / "assets" / "Sora.ttf"  # the window's typeface (owner, 2026-10-10; OFL)
FONT = "Segoe UI"  # until Sora is loaded (load_font)
ASSETS = Path(__file__).resolve().parent / "assets"
COIN_FILE, FUNDS_FILE = ASSETS / "bosscoin.png", ASSETS / "clubfunds.png"  # the game's icons (owner accepted, 2026-10-10)
PICTURES = {"training": ASSETS / "training.png", "doctor": ASSETS / "doctor.png", "lawyer": ASSETS / "lawyer.png",
            "coins": COIN_FILE, "funds": FUNDS_FILE, "missions": ASSETS / "missions.png", "stadium": ASSETS / "stadium.png",
            "timer": ASSETS / "timer.png", "ball": ASSETS / "ball.png", "inventory": ASSETS / "inventory.png",
            "universal": ASSETS / "universal.png", "camp": ASSETS / "camp.png", "secret": ASSETS / "secret.png",
            "calendar": ASSETS / "calendar.png"}  # waiting, and a club's match (owner, 2026-10-10;
# drawn from img/*.svg at 128 px: the portable build leaves Qt's svg support out)
_pictures: dict[tuple[str, bool, int], QPixmap] = {}


def picture(name: str, grey: bool = False, alpha: int = 40, keep: float = 0.0) -> QPixmap:
    """A picture for the inside of a ring (empty if the file is missing); ``grey``: washed out, for "nobody"
    (``alpha``: how much of it still shows, in %; ``keep``: how much of its colour stays, 0 = black and white)."""
    if (name, grey, alpha, keep) not in _pictures:
        image = QImage(str(PICTURES[name])).convertToFormat(QImage.Format_ARGB32)
        if grey and not image.isNull():
            for y in range(image.height()):
                for x in range(image.width()):
                    c = image.pixelColor(x, y)
                    level = c.red() * 0.3 + c.green() * 0.59 + c.blue() * 0.11
                    r, g, b = (int(level + (part - level) * keep) for part in (c.red(), c.green(), c.blue()))
                    image.setPixelColor(x, y, QColor(r, g, b, c.alpha() * alpha // 100))
        _pictures[name, grey, alpha, keep] = QPixmap.fromImage(image)
    return _pictures[name, grey, alpha, keep]


CARE_KEEP, CARE_ALPHA = 0.35, 55  # the doctor and the lawyer with nobody: near black and white, not quite (owner, 2026-10-15)


def blend(colour: str | None, alpha: float, under: str = "#1a2052") -> str:
    """``colour`` at ``alpha`` over the hover's background, as one plain colour (Qt's rich text has no transparency)."""
    c, base = QColor(colour or ACCENT), QColor(under)
    return QColor(*(int(b + (a - b) * alpha) for a, b in ((c.red(), base.red()), (c.green(), base.green()),
                                                         (c.blue(), base.blue())))).name()
LOGOS = Path.home() / ".osmbot" / "logos"
FLAGS = Path.home() / ".osmbot" / "bandeiras"  # the leagues' country flags, from the game's own server (2026-11-29)
_flag_tries: set[str] = set()
TRAY_DOT = {True: "#9be22d", False: "#9a9a9a"}  # lime with a white ring: readable on the green logo at 16 px
ROW_HEIGHT, HEADER_HEIGHT = 22, 24
STYLE = (
    "QGroupBox { font-weight: bold; border: 1px solid #3a3a3a; border-radius: 3px; margin-top: 8px; padding-top: 6px; }"
    "QGroupBox::title { subcontrol-origin: margin; left: 8px; padding: 0 4px; }"
    "QGroupBox QLabel, QGroupBox QTableWidget { font-weight: normal; }"
    "QHeaderView::section { background: #262626; color: #a0a0a0; border: none; border-bottom: 1px solid #3a3a3a; padding: 3px 6px; }"
    "QTableWidget { border: 1px solid #333333; }"
    f"QFrame#card {{ background: {CARD}; border: 1px solid rgba(139, 140, 248, 45); border-radius: 14px; }}"
    "QFrame#coins { border: 1px solid rgba(245, 197, 66, 70); border-radius: 14px; background: qlineargradient("
    "x1:0, y1:0, x2:1, y2:1, stop:0 rgba(16, 20, 50, 238), stop:1 rgba(90, 70, 20, 218)); }"
    "QFrame#coins QLabel { background: transparent; }"
    "QFrame#card QLabel { background: transparent; }"
    f"QScrollArea, QScrollArea > QWidget > QWidget {{ background: {BACKGROUND}; }}"
    f"QScrollBar:vertical {{ background: {BACKGROUND}; width: 10px; }}"
    f"QScrollBar::handle:vertical {{ background: {LINE}; border-radius: 4px; min-height: 30px; }}"
    "QScrollBar::add-line, QScrollBar::sub-line { height: 0; }"
    f"QToolTip {{ background: #1a2052; color: {TEXT}; border: 1px solid rgba(139, 140, 248, 150); border-radius: 10px;"
    " padding: 8px 12px; font-size: 10pt; }"
)


class QuickTips(QProxyStyle):
    """Hover messages show almost at once (owner, 2026-10-10); they take the window's colours from ``STYLE``."""

    def styleHint(self, hint, option=None, widget=None, data=None):
        if hint == QStyle.SH_ToolTip_WakeUpDelay:
            return 60
        if hint == QStyle.SH_ToolTip_FallAsleepDelay:
            return 0
        return super().styleHint(hint, option, widget, data)


def soft(colour: str, share: float = 0.5) -> str:
    """The club's colour faded towards grey: half for timers still running (owner, 2026-10-10), ``FULL`` for a full
    ring (a training ready, a care ring ready, a stadium part at the top; owner, 2026-10-15)."""
    c, grey = QColor(colour), QColor(MUTED)
    return QColor(*(int(g + (a - g) * share) for a, g in ((c.red(), grey.red()), (c.green(), grey.green()),
                                                         (c.blue(), grey.blue())))).name()


FULL = 0.7  # a full ring: the club's colour a little stronger than a running timer (0.5)


def logo_path() -> Path:
    """The logo: next to OSMbot.exe in the portable/installed bot, in Contents/Resources in the Mac app, in
    tools/assets when run from the repo."""
    for here in (Path(sys.executable).parent / "osmbot.ico", Path(sys.executable).parent.parent / "Resources" / "osmbot.ico"):
        if here.exists():
            return here
    return Path(__file__).resolve().parents[3] / "tools" / "assets" / "osmbot.ico"


def load_font() -> None:
    """Sora for the whole window, shipped with the bot; Segoe UI stays if the file cannot be loaded."""
    global FONT
    families = QFontDatabase.applicationFontFamilies(QFontDatabase.addApplicationFont(str(FONT_FILE)))
    if families:
        FONT = families[0]


def dark_palette() -> QPalette:
    palette = QPalette()
    for role, colour in ((QPalette.Window, BACKGROUND), (QPalette.WindowText, "#dcdcdc"), (QPalette.Base, "#191919"),
                         (QPalette.AlternateBase, "#1e1e1e"), (QPalette.Text, "#dcdcdc"), (QPalette.Button, "#2b2b2b"),
                         (QPalette.ButtonText, "#dcdcdc"), (QPalette.Highlight, "#2f5f8f"), (QPalette.HighlightedText, "#ffffff"),
                         (QPalette.ToolTipBase, "#2b2b2b"), (QPalette.ToolTipText, "#dcdcdc"), (QPalette.Mid, "#3a3a3a"),
                         (QPalette.Dark, "#151515"), (QPalette.Light, "#3c3c3c"), (QPalette.PlaceholderText, "#8c8c8c")):
        palette.setColor(role, QColor(colour))
    for role in (QPalette.ButtonText, QPalette.WindowText, QPalette.Text):
        palette.setColor(QPalette.Disabled, role, QColor("#666666"))
    return palette


def dark_title_bar(widget: QWidget) -> None:
    """Dark title bar on Windows 10/11 (DWM attribute 20; 19 on older Windows 10)."""
    if sys.platform != "win32":
        return
    try:
        value = ctypes.c_int(1)
        for attribute in (20, 19):
            ctypes.windll.dwmapi.DwmSetWindowAttribute(int(widget.winId()), attribute, ctypes.byref(value), ctypes.sizeof(value))
    except Exception:
        pass


def hide_own_console() -> None:
    """OSMbot.exe is a console program: hide its black window when it was opened by a double click (the console is
    ours alone), never when it was started from a terminal the owner is using."""
    if sys.platform != "win32":
        return
    try:
        kernel = ctypes.windll.kernel32
        console = kernel.GetConsoleWindow()
        processes = (ctypes.c_uint32 * 4)()
        if console and kernel.GetConsoleProcessList(processes, 4) <= 1:
            ctypes.windll.user32.ShowWindow(console, 0)
    except Exception:
        pass


def show_folder(folder: Path) -> None:
    """Open the folder in the Explorer (Windows) or the Finder (Mac)."""
    if sys.platform == "win32":
        os.startfile(folder)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", str(folder)])


def tray_icon(logo: QIcon, working: bool) -> QIcon:
    """The logo with a dot in the corner: green while the bot works, grey while it is stopped."""
    icon = QIcon()
    for size in (16, 20, 24, 32, 48, 64):
        pixmap = QPixmap(size, size)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.drawPixmap(0, 0, logo.pixmap(size, size))
        dot = size * 0.5
        painter.setPen(QPen(QColor("#ffffff"), max(1.0, size / 14)))
        painter.setBrush(QColor(TRAY_DOT[working]))
        painter.drawEllipse(QRectF(size - dot - 0.5, size - dot - 0.5, dot, dot))
        painter.end()
        icon.addPixmap(pixmap)
    return icon


def coloured(text: str, colour: str | None = None, bold: bool = False) -> QLabel:
    label = QLabel(tr(text))
    paint(label, colour, bold)
    return label


def paint(label: QLabel, colour: str | None, bold: bool = False) -> None:
    label.setStyleSheet(f"color:{COLOURS.get(colour, COLOURS[None])};" + ("font-weight:bold;" if bold else ""))


class Bar(QWidget):
    """A thin bar in three colours: green = time gone by, blue = the part a video skipped, grey = still to go."""

    def __init__(self, width: int | None = None):
        super().__init__()
        self.done, self.skipped = 0.0, 0.0
        self.setFixedHeight(10)
        self.hide()  # until there is something to show
        if width:
            self.setFixedWidth(width)

    def sizeHint(self) -> QSize:
        return QSize(120, 10)

    def set(self, done: float | None, skipped: float = 0.0) -> None:
        self.setVisible(done is not None)
        self.done, self.skipped = done or 0.0, min(skipped, done or 0.0)
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        box = QRectF(self.rect()).adjusted(0, 0, -1, -1)
        painter.fillRect(box, QColor("#2e2e2e"))
        green = box.width() * (self.done - self.skipped)
        painter.fillRect(QRectF(box.x(), box.y(), green, box.height()), QColor(COLOURS[GREEN]))
        painter.fillRect(QRectF(box.x() + green, box.y(), box.width() * self.skipped, box.height()), QColor(COLOURS[BLUE]))
        painter.setPen(QColor("#444444"))
        painter.drawRect(box)


def make_table(headers: list[str], widths: list[int]) -> QTableWidget:
    table = QTableWidget(0, len(headers))
    table.setHorizontalHeaderLabels([tr(h) for h in headers])
    table.verticalHeader().hide()
    table.verticalHeader().setDefaultSectionSize(ROW_HEIGHT)
    table.horizontalHeader().setFixedHeight(HEADER_HEIGHT)
    table.horizontalHeader().setHighlightSections(False)
    table.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    table.horizontalHeader().setStretchLastSection(True)
    table.setAlternatingRowColors(True)
    table.setShowGrid(False)
    table.setFocusPolicy(Qt.NoFocus)
    table.setEditTriggers(QAbstractItemView.NoEditTriggers)
    table.setSelectionMode(QAbstractItemView.NoSelection)
    for column, width in enumerate(widths):
        table.setColumnWidth(column, width)
    return table


def set_cell(table: QTableWidget, row: int, column: int, text: str, colour: str | None = None) -> None:
    item = table.item(row, column)
    if item is None:
        item = QTableWidgetItem()
        table.setItem(row, column, item)
    item.setText(tr(text))
    item.setForeground(QColor(COLOURS.get(colour, COLOURS[None])))


def rich(pieces: list[tuple[str, str | None]]) -> str:
    """Coloured pieces of text as one label's HTML."""
    from html import escape

    return "".join(f"<span style='color:{COLOURS.get(colour, COLOURS[None])}'>{escape(tr(text))}</span>" for text, colour in pieces)


def text_label(size: int = 9, bold: bool = False, colour: str | None = None) -> QLabel:
    label = QLabel()
    label.setTextFormat(Qt.RichText)
    font = QFont(FONT, size)
    font.setBold(bold)
    label.setFont(font)
    paint(label, colour, bold)
    return label


def fit(label: QLabel, width: int, size: float = 8, smallest: float = 6.5) -> None:
    """The label's font at ``size``, smaller until its text fits ``width`` (a label in a fixed column is cut, not
    wrapped: owner, 2026-10-15, "Treinador universa")."""
    font = label.font()
    font.setPointSizeF(size)
    while font.pointSizeF() > smallest and QFontMetrics(font).horizontalAdvance(label.text()) > width:
        font.setPointSizeF(font.pointSizeF() - 0.5)
    label.setFont(font)


def logo_colour(image: QImage) -> str:
    """The logo's main colour (card, match stripe, timeline dot): the most common strong colour inside the shield,
    ignoring transparent, white, black and grey pixels. Only the middle is read: every OSM logo has the same gold
    frame, which would otherwise win."""
    from collections import Counter

    counts: Counter = Counter()
    width, height = image.width(), image.height()
    for y in range(int(height * 0.25), int(height * 0.8), 2):
        for x in range(int(width * 0.25), int(width * 0.75), 2):
            c = image.pixelColor(x, y)
            if c.alpha() < 200 or c.saturation() < 70 or c.value() < 50:
                continue
            counts[(c.hue() // 15, c.saturation() // 64, c.value() // 64)] += 1
    if not counts:
        return COLOURS[GREY]
    (hue, sat, val), _ = counts.most_common(1)[0]
    return QColor.fromHsv(hue * 15 + 7, min(255, sat * 64 + 32), min(255, val * 64 + 32)).name()


def fetch_flag(code: str) -> Path | None:
    """A country's flag (SVG) from the game's server, kept in ~/.osmbot/bandeiras (fetched once per country)."""
    import urllib.request

    from osmbot.countries import FLAG_URL

    target = FLAGS / f"{code}.svg"
    if target.exists():
        return target
    try:
        FLAGS.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(FLAG_URL.format(code=code), headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(request, timeout=20) as response:
            data = response.read()
        if b"<svg" not in data[:2000]:
            return None
        target.write_bytes(data)
        return target
    except Exception:
        return None


def fetch_logo(key: str, url: str) -> Path | None:
    """The club's logo from the game's image server, kept in ~/.osmbot/logos (fetched once per club)."""
    import urllib.request

    target = LOGOS / f"{key}.png"
    if target.exists():
        return target
    try:
        LOGOS.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=20) as response:
            target.write_bytes(response.read())
        return target
    except Exception:
        return None


_reach: dict[int, float] = {}


def reach(pixmap: QPixmap) -> float:
    """How far the drawn (not transparent) part of a picture goes from its centre, as a share of half its diagonal:
    a picture is scaled by this to sit inside a ring, not over it (the training cone's wide base, owner 2026-10-10)."""
    key = pixmap.cacheKey()
    if key not in _reach:
        image = pixmap.toImage()
        w, h = image.width(), image.height()
        far = max(((x - w / 2) ** 2 + (y - h / 2) ** 2 for y in range(0, h, 2) for x in range(0, w, 2)
                   if image.pixelColor(x, y).alpha() > 40), default=0.0) ** 0.5
        _reach[key] = far / max(1.0, ((w / 2) ** 2 + (h / 2) ** 2) ** 0.5) or 1.0
    return _reach[key]


class Ring(QWidget):
    """A ring (D-030). Trainings: the arc is the time gone by (the part a video skipped in light blue), the time left
    in the middle, full and green when ready. ``show_ring`` paints any other ring: the arc's share, its colour and the
    text colour (the stadium parts standing still and the doctor/lawyer with nobody are dimmed). ``outer`` leaves
    room round the ring for ``ticks`` = (done, of), drawn on hover as a wider ring cut in that many dashes (the
    stadium's cycles of the level, owner 2026-10-28)."""

    def __init__(self, size: int = 78, width: int = 6, font: int = 11, outer: int = 0):
        super().__init__()
        self.setFixedSize(size + 2 * outer, size + 2 * outer)
        self.pen, self.font_size, self.outer = width, font, outer
        self.ticks: tuple[int, int] | None = None
        self.text, self.colour, self.done, self.skipped = "", None, 0.0, 0.0
        self.arc, self.text_colour, self.emoji = ACCENT, TEXT, False
        self.hover: tuple[str, str] | None = None  # (text, colour) in the middle while the mouse is over the ring
        self.hovered = False
        self.picture: QPixmap | None = None  # drawn inside the ring instead of the text (owner, 2026-10-10)

    def set(self, text: str, colour: str | None, done: float, skipped: float = 0.0, timer: str = ACCENT,
            full: str = COLOURS[GREEN]) -> None:
        """A training: full in the club's ``full`` colour when ready, else the club's timer colour (light blue for
        the skipped part)."""
        ready = colour == GREEN
        self.show_ring(text, 1.0 if ready else done, full if ready else timer, full if ready else TEXT,
                       0.0 if ready else skipped)
        self.colour = colour

    def enterEvent(self, _event) -> None:
        self.hovered = True
        self.update()

    def leaveEvent(self, _event) -> None:
        self.hovered = False
        self.update()

    def show_ring(self, text: str, done: float, arc: str, text_colour: str, skipped: float = 0.0, emoji: bool = False) -> None:
        self.text, self.done, self.arc, self.text_colour, self.emoji = text, done, arc, text_colour, emoji
        self.skipped = min(skipped, done)
        self.update()

    def _ticks(self, painter: QPainter, box: QRectF) -> None:
        """The cycles of the level as dashes round the ring, from the top, clockwise: the done ones light, the one
        being built in the ring's colour, the ones still to do as the track."""
        done, count = self.ticks
        width = max(2, self.pen - 2)
        spread = self.outer - 1 + self.pen / 2 - width / 2
        around = box.adjusted(-spread, -spread, spread, spread)
        step = 360 / count
        gap = min(10.0, step * 0.3) if count > 1 else 0.0
        for index in range(count):
            colour = ACCENT_LIGHT if index < done else self.arc if index == done and self.done < 1 and self.arc != STILL_ARC else RING_TRACK
            painter.setPen(QPen(QColor(colour), width, Qt.SolidLine, Qt.FlatCap))
            painter.drawArc(around, int((90 - index * step - gap / 2) * 16), -int((step - gap) * 16))

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        margin = self.pen / 2 + 2 + self.outer
        box = QRectF(self.rect()).adjusted(margin, margin, -margin, -margin)
        painter.setPen(QPen(QColor(RING_TRACK), self.pen))
        painter.drawEllipse(box)
        own = self.done - self.skipped
        start = 90 * 16  # from the top, clockwise
        if self.hovered and self.ticks:
            self._ticks(painter, box)
        if own > 0:
            painter.setPen(QPen(QColor(self.arc), self.pen, Qt.SolidLine, Qt.RoundCap))
            painter.drawArc(box, start, -int(own * 360 * 16))
        if self.skipped:
            painter.setPen(QPen(QColor(COLOURS[BLUE]), self.pen, Qt.SolidLine, Qt.RoundCap))
            painter.drawArc(box, start - int(own * 360 * 16), -int(self.skipped * 360 * 16))
        hovering = self.hovered and self.hover
        inside = box.adjusted(self.pen / 2 + 3, self.pen / 2 + 3, -self.pen / 2 - 3, -self.pen / 2 - 3)
        if self.picture is not None and not self.picture.isNull() and not hovering:  # on hover: only the time
            pic = self.picture.size()  # its drawn part fits the circle inside the ring, so it never covers the arc
            fit = inside.width() / (reach(self.picture) * (pic.width() ** 2 + pic.height() ** 2) ** 0.5)
            scaled = self.picture.scaled(int(pic.width() * fit), int(pic.height() * fit), Qt.KeepAspectRatio,
                                         Qt.SmoothTransformation)
            path = QPainterPath()
            path.addEllipse(inside)
            painter.setClipPath(path)
            painter.drawPixmap(int(inside.center().x() - scaled.width() / 2), int(inside.center().y() - scaled.height() / 2), scaled)
            return
        text, colour = self.hover if hovering else (self.text, self.text_colour)
        painter.setPen(QColor(colour))
        painter.setFont(QFont("Segoe UI Emoji", self.font_size + 7) if self.emoji else QFont(FONT, self.font_size, QFont.Bold))
        painter.drawText(self.rect(), Qt.AlignCenter, text)


class RingCell(QWidget):
    """A ring with a few lines under it (name, detail...)."""

    def __init__(self, size: int, width: int, font: int, lines: int = 2, cell_width: int = 0, outer: int = 0):
        super().__init__()
        if cell_width:
            self.setFixedWidth(cell_width)
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(1)
        self.ring = Ring(size, width, font, outer)
        column.addWidget(self.ring, 0, Qt.AlignHCenter)
        self.lines = [text_label(10 if index == 0 else 8) for index in range(lines)]
        for label in self.lines:
            label.setAlignment(Qt.AlignHCenter)
            column.addWidget(label, 0, Qt.AlignHCenter)

    def say(self, *texts: tuple[str, str]) -> None:
        """(text, css colour) for each line."""
        for label, (text, colour) in zip(self.lines, texts):
            label.setText(tr(text))
            label.setStyleSheet(f"color:{colour};")
            label.setVisible(bool(text))


class Mark(QWidget):
    """The red cross of an injury or the red card of a suspension, by the player's name (owner, 2026-10-10)."""

    def __init__(self, kind: str):
        super().__init__()
        self.kind = kind
        self.setFixedSize(11, 13)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        self.draw(painter, self.kind)

    @staticmethod
    def draw(painter: QPainter, kind: str) -> None:
        """The mark in an 11 x 13 box at the painter's origin."""
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor("#ff4d4d" if kind == "cross" else "#e8262b"))
        if kind == "cross":
            painter.drawRect(QRectF(3.5, 1.5, 4, 10))
            painter.drawRect(QRectF(0.5, 4.5, 10, 4))
        else:
            painter.drawRoundedRect(QRectF(1.5, 0.5, 8, 12), 1.5, 1.5)


class CareCell(QWidget):
    """The doctor or the lawyer (owner, 2026-10-10): the picture in the ring (washed out with nobody); under it the
    player with the cross / the red card and the games out; the time left in the middle on hover; what it is in a
    hover message."""

    def __init__(self, kind: str, width: int):
        super().__init__()
        self.kind = kind
        self.setFixedWidth(width)
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(3)
        self.ring = Ring()
        column.addWidget(self.ring, 0, Qt.AlignHCenter)
        self.title = text_label(8, colour=GREY)  # the universal trainer: what it is, in grey, over the name (owner, 2026-10-15)
        self.title.setAlignment(Qt.AlignHCenter)
        self.title.setText(tr("Treinador universal"))
        self.title.setVisible(kind == "universal")
        column.addWidget(self.title, 0, Qt.AlignHCenter)
        row = QHBoxLayout()
        row.setSpacing(4)
        self.name = text_label(9)
        self.mark = Mark("cross" if kind == "doctor" else "card")
        self.mark.setVisible(kind != "universal")
        self.games = text_label(9, True)
        row.addStretch(1)
        for widget in (self.name, self.mark, self.games):
            row.addWidget(widget, 0, Qt.AlignVCenter)
        row.addStretch(1)
        self.under = QWidget()
        self.under.setLayout(row)
        row.setContentsMargins(0, 0, 0, 0)
        column.addWidget(self.under)

    def show_care(self, ring: dict, timer: str, full: str = COLOURS[GREEN]) -> None:
        state = ring["state"]
        nobody = state in ("none", "blocked")  # "not available": washed out (owner, 2026-10-10)
        arc = {"working": timer, "ready": full, "waiting": COLOURS[YELLOW]}.get(state, RING_TRACK)
        share = {"working": ring["done"], "ready": 1.0, "waiting": 1.0}.get(state, 0.0)
        self.ring.show_ring("", share, arc, TEXT)
        self.ring.picture = picture(self.kind, grey=nobody, alpha=CARE_ALPHA, keep=CARE_KEEP)
        self.ring.hover = None if state == "none" else (tr(ring["centre"]), arc if state != "blocked" else MUTED)
        self.under.setVisible(state != "none")
        if self.kind == "universal":  # only while it is active (owner, 2026-10-12)
            self.setVisible(state != "none")
            self.title.setText(tr("Treinador universal"))
            fit(self.title, self.width() - 4)
        self.name.setText(escape_text(ring["name"]))
        self.games.setText(str(ring.get("games") or ""))
        self.games.setVisible(bool(ring.get("games")))  # an empty one still took room and pushed the name off centre
        self.games.setStyleSheet(f"color:{TEXT};")
        lines = [tr(ring["label"])] + ([] if state == "none" else [ring["name"], tr(ring["sub"])])
        self.setToolTip(tip_text("\n".join(lines + ([f"{tr('acaba em')} {ring['centre']}"] if state == "working" else []))))


class StepIcon(QWidget):
    """The mark of a pre-match step, all the same size (owner, 2026-10-10): done (green with a tick), waiting for
    the analyst (blue with a clock), to collect (yellow with "!"), still open (grey ring), not allowed (grey with a dash)."""

    COLOURS = {"done": GREEN, "waiting": BLUE, "collect": YELLOW, "open": GREY, "progress": YELLOW, "blocked": GREY}

    def __init__(self, kind: str = "open"):
        super().__init__()
        self.kind = kind
        self.setFixedSize(16, 16)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        colour = QColor(COLOURS[self.COLOURS[self.kind]])
        box = QRectF(1, 1, 14, 14)
        if self.kind in ("open", "progress"):  # a ring: still to do (grey) or under way (yellow)
            painter.setPen(QPen(colour, 1.6))
            painter.drawEllipse(box)
            return
        painter.setPen(Qt.NoPen)
        painter.setBrush(colour)
        painter.drawEllipse(box)
        mark = QColor("#0b0f2a")
        painter.setPen(QPen(mark, 1.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        if self.kind == "done":
            painter.drawPolyline([QPointF(4.6, 8.2), QPointF(7.0, 10.6), QPointF(11.4, 5.6)])
        elif self.kind == "waiting":
            painter.drawLine(QPointF(8, 8), QPointF(8, 4.6))
            painter.drawLine(QPointF(8, 8), QPointF(10.6, 9.4))
        elif self.kind == "blocked":
            painter.drawLine(QPointF(4.8, 8), QPointF(11.2, 8))
        else:
            painter.drawLine(QPointF(8, 4.2), QPointF(8, 8.8))
            painter.drawPoint(QPointF(8, 11.4))


class StepList(QWidget):
    """Steps as rows (pre-match) or side by side (the daily rewards): one ``StepIcon`` and the text each."""

    def __init__(self, vertical: bool, size: int, spacing: int):
        super().__init__()
        self.layout_ = QVBoxLayout(self) if vertical else QHBoxLayout(self)
        self.layout_.setContentsMargins(0, 0, 0, 0)
        self.layout_.setSpacing(spacing)
        self.size = size
        self.rows: list[tuple[QWidget, StepIcon, QLabel]] = []
        self.none = text_label(size, colour=GREY)
        self.none.setText("—")
        self.layout_.addWidget(self.none)
        if not vertical:
            self.layout_.addStretch(1)

    def show_steps(self, steps: list[tuple]) -> None:
        """(kind, text already translated, colour) per step, and optionally its hover text (lines)."""
        while len(self.rows) < len(steps):
            row = QWidget()
            line = QHBoxLayout(row)
            line.setContentsMargins(0, 0, 0, 0)
            line.setSpacing(8)
            mark, text = StepIcon(), text_label(self.size)
            line.addWidget(mark, 0, Qt.AlignVCenter)
            line.addWidget(text, 1, Qt.AlignVCenter)
            self.layout_.insertWidget(len(self.rows) + 1, row)
            self.rows.append((row, mark, text))
        self.none.setVisible(not steps)
        for index, (row, mark, text) in enumerate(self.rows):
            row.setVisible(index < len(steps))
            if index < len(steps):
                kind, words, colour = steps[index][:3]
                mark.kind = kind
                mark.update()
                text.setText(rich([(words, colour)]))
                title = steps[index][4] if len(steps[index]) > 4 else None
                tip = steps[index][3] if len(steps[index]) > 3 else None
                row.setToolTip(tip if isinstance(tip, str) else tip_html(tip, title) if tip else "")  # str: already a hover


class BoostIcon(QWidget):
    """The game's icon of the secret training or the training camp, a little bigger than a step's mark: in colour with
    a green ring when marked for the next match, grey otherwise (owner, 2026-10-14)."""

    def __init__(self):
        super().__init__()
        self.name, self.on = "camp", False
        self.setFixedSize(20, 20)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setRenderHint(QPainter.SmoothPixmapTransform)
        pic = picture(self.name, grey=not self.on, alpha=75)
        if not pic.isNull():
            room = 13 if self.on else 17  # inside the ring when there is one
            size = pic.size().scaled(room, room, Qt.KeepAspectRatio)
            painter.drawPixmap(QRectF((20 - size.width()) / 2, (20 - size.height()) / 2, size.width(), size.height()),
                               pic, QRectF(pic.rect()))
        if self.on:
            painter.setPen(QPen(QColor(COLOURS[GREEN]), 1.6))
            painter.setBrush(Qt.NoBrush)
            painter.drawEllipse(QRectF(1, 1, 18, 18))


class BoostList(QWidget):
    """The secret training and the training camp under the pre-match steps: the game's icon and the name, green when
    marked, grey when not (the reason on hover)."""

    def __init__(self, size: int, spacing: int):
        super().__init__()
        self.layout_ = QVBoxLayout(self)
        self.layout_.setContentsMargins(0, 0, 0, 0)
        self.layout_.setSpacing(spacing - 4)  # the rows are 4 px taller than a step's (the 20 px icon)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Maximum)
        self.size = size
        self.rows: list[tuple[QWidget, BoostIcon, QLabel]] = []

    def show_boosts(self, boosts: list[dict]) -> None:
        while len(self.rows) < len(boosts):
            row = QWidget()
            line = QHBoxLayout(row)
            line.setContentsMargins(0, 0, 0, 0)
            line.setSpacing(4)  # the 20 px icon is 4 px wider than a step's mark: the text lines up with theirs
            row.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
            mark, text = BoostIcon(), text_label(self.size)
            line.addWidget(mark, 0, Qt.AlignVCenter)
            line.addWidget(text, 1, Qt.AlignVCenter)
            self.layout_.addWidget(row)
            self.rows.append((row, mark, text))
        self.setVisible(bool(boosts))
        for index, (row, mark, text) in enumerate(self.rows):
            row.setVisible(index < len(boosts))
            if index < len(boosts):
                boost = boosts[index]
                mark.name, mark.on = boost["icon"], boost["on"]
                mark.update()
                text.setText(rich([(boost["name"], GREEN if boost["on"] else GREY)]))
                row.setToolTip(tip_text(tr(boost["tip"])))  # the name is already beside the icon (owner, 2026-10-15)


class LampDot(QWidget):
    """The lamp of "Estágio + secreto a 10 min" (D-103): a green light when lit, a grey ring when not."""

    def __init__(self):
        super().__init__()
        self.on = False
        self.setFixedSize(20, 20)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        colour = QColor(COLOURS[GREEN] if self.on else COLOURS[GREY])
        painter.setPen(QPen(colour, 1.6))
        painter.setBrush(colour if self.on else Qt.NoBrush)
        painter.drawEllipse(QRectF(5, 5, 10, 10))


class LampRow(QWidget):
    """Under the secret training and the camp: the owner lights it, match by match, after seeing the price; the bot
    then books both 10 min before the match (D-103). A click calls ``clicked``."""

    def __init__(self, size: int):
        super().__init__()
        line = QHBoxLayout(self)
        line.setContentsMargins(0, 0, 0, 0)
        line.setSpacing(4)
        self.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Fixed)
        self.mark, self.text = LampDot(), text_label(size)
        line.addWidget(self.mark, 0, Qt.AlignVCenter)
        line.addWidget(self.text, 1, Qt.AlignVCenter)
        self.late: dict | None = None
        self.override: bool | None = None  # what the owner just chose, until a reading of the game agrees
        self.clicked = None

    def show_late(self, late: dict | None) -> None:
        self.late = late
        self.setVisible(bool(late))
        if not late:
            self.override = None
            return
        on, tip = late["on"], late["tip"]
        if self.override is not None:
            if self.override == on:
                self.override = None
            else:
                on = self.override
                tip = ("Ligado: o bot marca o treino secreto e o estágio 10 min antes do jogo.\nClica para desligar."
                       if on else "Desligado.")
        self.mark.on = on
        self.mark.update()
        self.text.setText(rich([(late["name"], GREEN if on else GREY)]))
        self.setToolTip(tip_text("\n".join(tr(line) for line in tip.split("\n"))))
        self.setCursor(Qt.PointingHandCursor if late.get("can") else Qt.ArrowCursor)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton and self.late and self.late.get("can") and self.clicked:
            self.clicked()
        super().mousePressEvent(event)


_tip_icons: dict[str, str] = {}


def tip_icon(name: str) -> str:
    """A file the hover texts can show (Qt's rich text takes pictures by path): the window's own pictures, and the
    step marks drawn once into the temp folder."""
    if name in PICTURES:
        return PICTURES[name].as_posix()
    if name not in _tip_icons:
        import tempfile

        folder = Path(tempfile.gettempdir()) / "osmbot-icons"
        folder.mkdir(exist_ok=True)
        mark = StepIcon(name)
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.scale(2, 2)
        mark.render(painter, QPoint(0, 0), QRegion(), QWidget.RenderFlag.DrawChildren)  # no background: white corners (2026-10-16)
        painter.end()
        pixmap.save(str(folder / f"{name}.png"))
        _tip_icons[name] = (folder / f"{name}.png").as_posix()
    return _tip_icons[name]


TIP_TITLE = f"<div style='font-weight:600; color:{TEXT}; padding-bottom:4px; border-bottom:1px solid rgba(139, 140, 248, 90);" \
            " margin-bottom:5px'>{}</div>"


def tip_text(text: str) -> str:
    """A hover's text in the window's look (owner, 2026-10-13: "mais bonitos e modernos"): the first line as a title
    with a thin line under it, the rest a little softer; a blank line keeps a gap. One line stays as it is."""
    from html import escape

    lines = (text or "").split("\n")
    if len(lines) < 2:
        return escape(text or "")
    body = "<br>".join(f"<span style='color:#c9ccef'>{escape(line)}</span>" if line else "" for line in lines[1:])
    return TIP_TITLE.format(escape(lines[0])) + f"<div>{body}</div>"  # in its own block: Qt glued loose text to the title


def tip_html(rows: list[tuple[str | None, str, str | None]], title: str | None = None) -> str:
    """Hover rows (icon, text, colour) as rich text: a small picture before each text; ``title`` on top, as in
    ``tip_text``."""
    from html import escape

    if not rows:
        return ""
    lines = []
    for picture_name, text, colour in rows:
        image = f"<img src='{tip_icon(picture_name)}' width='16' height='16' style='vertical-align:middle'>&nbsp;" if picture_name else ""
        lines.append(f"<tr><td style='padding:2px 0'>{image}<span style='color:{COLOURS.get(colour, COLOURS[None])}'>{escape(text)}</span></td></tr>")
    head = TIP_TITLE.format(escape(title)) if title else ""
    return head + "<table cellspacing='0' cellpadding='0'>" + "".join(lines) + "</table>"


SWAPS = ((re.compile(r"^(.+) (\d+) no banco, (.+) (\d+) a jogar$"), ("No banco", "A jogar"), (GREEN, YELLOW)),
         (re.compile(r"^(.+) (\d+) entra antes de (.+) (\d+)$"), ("Entra primeiro", "Melhor, atrás"), (YELLOW, GREEN)))


def tip_swaps(lines: list[str], title: str | None, colour: str) -> str:
    """The bench's warnings (theory/lineup.bench_warnings) as a table, not loose sentences (owner, 2026-10-27:
    "salganhada"): per kind a muted header, then each pair as name and rating, the better one in green; any other
    line under it as text."""
    from html import escape

    line = "1px solid rgba(139, 140, 248, 90)"

    def cell(text: str, style: str, right: bool = False) -> str:
        return (f"<td align='{'right' if right else 'left'}' style='padding:2px 6px; white-space:nowrap; {style}'>"
                f"{escape(text).replace(' ', '&nbsp;')}</td>")

    body, rest = [], []
    for pattern, (left, right), (first, second) in SWAPS:
        pairs = [m for m in map(pattern.match, lines) if m]
        if not pairs:
            continue
        head = f"color:{MUTED}; font-weight:600; border-bottom:{line}" + ("; padding-top:8px" if body else "")
        body.append("<tr>" + cell(tr(left), head) + cell("", head) + cell("", head) + cell(tr(right), head) + cell("", head) + "</tr>")
        for m in pairs:
            body.append("<tr>" + cell(m[1], "color:#c9ccef") + cell(m[2], f"color:{COLOURS[first]}; font-weight:600", True)
                        + cell("›", f"color:{MUTED}") + cell(m[3], "color:#c9ccef")
                        + cell(m[4], f"color:{COLOURS[second]}; font-weight:600", True) + "</tr>")
    rest = [text for text in lines if not any(pattern.match(text) for pattern, _, _ in SWAPS)]
    extra = "".join(f"<tr><td colspan='5' style='padding:4px 6px 0 6px; color:{COLOURS[colour]}'>{escape(tr(text))}</td></tr>"
                    for text in rest)
    return (TIP_TITLE.format(escape(title)) if title else "") + f"<table cellspacing='0' cellpadding='0'>{''.join(body)}{extra}</table>"


ROLES = re.compile(r"^(Capitão|Penáltis|Livres|Cantos): (.+), pela regra (.+)$")  # theory/specialists.check


def tip_roles(lines: list[str], title: str | None, colour: str) -> str:
    """The specialists' warnings as a table, as the bench's but with no headers (owner, 2026-10-27): role, who has it
    now in yellow and who the rule wants in green; any other line under it as text."""
    from html import escape

    def cell(text: str, style: str) -> str:
        return f"<td style='padding:2px 6px; white-space:nowrap; {style}'>{escape(text).replace(' ', '&nbsp;')}</td>"

    body = []
    for m in filter(None, map(ROLES.match, lines)):
        body.append("<tr>" + cell(tr(m[1]), "color:#c9ccef") + cell(m[2], f"color:{COLOURS[YELLOW]}; font-weight:600")
                    + cell("›", f"color:{MUTED}") + cell(m[3], f"color:{COLOURS[GREEN]}; font-weight:600") + "</tr>")
    extra = "".join(f"<tr><td colspan='4' style='padding:4px 6px 0 6px; color:{COLOURS[colour]}'>{escape(tr(text))}</td></tr>"
                    for text in lines if not ROLES.match(text))
    return (TIP_TITLE.format(escape(title)) if title else "") + f"<table cellspacing='0' cellpadding='0'>{''.join(body)}{extra}</table>"


_FIELD = "(Estilo de jogo|Defesa|Médios|Avançados|Marcação|Fora de jogo|Pressão|Estilo|Temporização|Desarme)"
TACTIC_ROW = re.compile(rf"^{_FIELD}: (.+?), devia ser (.+)$")  # theory/lineup.tactic_check
TACTIC_WANT = re.compile(rf"^{_FIELD}: (.+)$")
TACTIC_OTHER = re.compile(r"^Se mudares para (.+):$")


def tip_tactic(lines: list[str], title: str | None, colour: str) -> str:
    """The "Tática" step (D-073) as a table, as the specialists': field, what is set in yellow and what the rule wants
    in green; under a muted header, what the formation the "Onze" step asks for would take; other lines as text."""
    from html import escape

    line = "1px solid rgba(139, 140, 248, 90)"

    def cell(text: str, style: str, span: int = 1) -> str:
        return (f"<td colspan='{span}' style='padding:2px 6px; white-space:nowrap; {style}'>"
                f"{escape(text).replace(' ', '&nbsp;')}</td>")

    body = []
    for text in lines:
        if m := TACTIC_ROW.match(text):
            body.append("<tr>" + cell(tr(m[1]), "color:#c9ccef") + cell(tr(m[2]), f"color:{COLOURS[YELLOW]}; font-weight:600")
                        + cell("›", f"color:{MUTED}") + cell(tr(m[3]), f"color:{COLOURS[GREEN]}; font-weight:600") + "</tr>")
        elif m := TACTIC_OTHER.match(text):
            top = "; padding-top:8px" if body else ""
            body.append("<tr>" + cell(tr(text), f"color:{MUTED}; font-weight:600; border-bottom:{line}{top}", 4) + "</tr>")
        elif m := TACTIC_WANT.match(text):
            body.append("<tr>" + cell(tr(m[1]), "color:#c9ccef") + cell(tr(m[2]), f"color:{COLOURS[GREEN]}", 3) + "</tr>")
        else:
            body.append(f"<tr><td colspan='4' style='padding:4px 6px 0 6px; color:{COLOURS[colour]}'>{escape(tr(text))}</td></tr>")
    return (TIP_TITLE.format(escape(title)) if title else "") + f"<table cellspacing='0' cellpadding='0'>{''.join(body)}</table>"


def tip_grid(grid: dict | None, colour: str | None = None) -> str:
    """A table in a hover, as the game's (owner, 2026-10-15): the column names muted over a thin line, the numbers
    right-aligned, the club's own row on a band of the club's ``colour`` (not at full strength), and a footnote under
    another line, with the step's tick or "!" when the grid has a ``mark``. Cells never break ("965,81 M" stays whole)."""
    from html import escape

    if not grid:
        return ""
    line = "1px solid rgba(139, 140, 248, 90)"
    band = blend(colour, 0.45)

    def cell(text: str, align: str, style: str, mine: bool = False) -> str:
        fill = f" bgcolor='{band}'" if mine else ""
        words = escape(tr(text)).replace(" ", "&nbsp;")
        return f"<td align='{'right' if align == 'r' else 'left'}'{fill} style='padding:3px 7px; white-space:nowrap; {style}'>{words}</td>"

    head = "".join(cell(name, align, f"color:{MUTED}; font-weight:600; border-bottom:{line}") for name, align in grid["columns"])
    body = "".join("<tr>" + "".join(cell(text, align, f"color:{TEXT}; font-weight:600" if mine else "color:#c9ccef", mine)
                                    for text, (_, align) in zip(cells, grid["columns"])) + "</tr>"
                   for cells, mine in grid["rows"])
    mark = f"<img src='{tip_icon(grid['mark'])}' width='14' height='14' style='vertical-align:middle'>&nbsp;" if grid.get("mark") else ""
    foot = (f"<tr><td colspan='{len(grid['columns'])}' style='padding:5px 7px 1px 7px; color:{MUTED}; border-top:{line}'>"
            f"{mark}{escape(tr(grid['foot']))}</td></tr>") if grid.get("foot") else ""
    return f"<table cellspacing='0' cellpadding='0'><tr>{head}</tr>{body}{foot}</table>"


def tip_pairs(tip: dict | None) -> str:
    """A hover with a title and "name · value" lines, the names muted and the values right-aligned (the opponent's
    squad, owner 2026-10-15)."""
    from html import escape

    if not tip:
        return ""
    rows = "".join(f"<tr><td style='padding:2px 14px 2px 0; color:{MUTED}'>{escape(tr(name))}</td>"
                   f"<td align='right' style='padding:2px 0; color:{TEXT}; font-weight:600; white-space:nowrap'>"
                   f"{escape(value).replace(' ', '&nbsp;')}</td></tr>" for name, value in tip["pairs"])
    return TIP_TITLE.format(escape(tip["title"])) + f"<table cellspacing='0' cellpadding='0'>{rows}</table>"


class MonthGrid(QWidget):
    """One month of the events' calendar (owner, 2026-10-12): a row per week, Monday first; an event's day is
    orange with the event's name in it (faded once gone by), today has a white edge; its effects on hover."""
    WIDTH, HEIGHT, GAP, TITLE, HEAD = 108, 70, 4, 26, 20

    def __init__(self):
        super().__init__()
        self.setMouseTracking(True)
        self.month: dict = {"title": "", "weeks": []}
        self.weekdays: list[str] = []

    def show_month(self, month: dict, weekdays: list[str]) -> None:
        self.month, self.weekdays = month, weekdays
        self.setFixedSize(7 * (self.WIDTH + self.GAP) - self.GAP,
                          self.TITLE + self.HEAD + len(month["weeks"]) * (self.HEIGHT + self.GAP) - self.GAP)
        self.update()

    def _box(self, row: int, column: int) -> QRectF:
        return QRectF(column * (self.WIDTH + self.GAP), self.TITLE + self.HEAD + row * (self.HEIGHT + self.GAP), self.WIDTH, self.HEIGHT)

    def mouseMoveEvent(self, event) -> None:
        point = event.position()
        for row, week in enumerate(self.month["weeks"]):
            for column, cell in enumerate(week):
                if cell and cell["events"] and self._box(row, column).contains(point):
                    text = "\n\n".join("\n".join([f"{e['name']} ({e['when']})", *e["effects"]]) for e in cell["events"])
                    QToolTip.showText(event.globalPosition().toPoint(), tip_text(text), self)
                    return
        QToolTip.hideText()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        title = QFont(FONT, 11)
        title.setBold(True)
        painter.setFont(title)
        painter.setPen(QColor(TEXT))
        painter.drawText(QRectF(2, 0, self.width(), self.TITLE - 6), Qt.AlignLeft | Qt.AlignVCenter, self.month["title"])
        painter.setFont(QFont(FONT, 8))
        painter.setPen(QColor(MUTED))
        for column, name in enumerate(self.weekdays):
            painter.drawText(QRectF(column * (self.WIDTH + self.GAP), self.TITLE, self.WIDTH, self.HEAD - 4), Qt.AlignCenter, name)
        orange = QColor(COLOURS[ORANGE])
        for row, week in enumerate(self.month["weeks"]):
            for column, cell in enumerate(week):
                if not cell:
                    continue
                box = self._box(row, column)
                faded = cell["past"]
                if cell["events"]:
                    fill = QColor(orange)
                    fill.setAlpha(90 if faded else 235)
                else:
                    fill = QColor(RING_TRACK)
                    fill.setAlpha(120 if faded else 255)
                painter.setPen(QPen(QColor(TEXT), 2) if cell["today"] else Qt.NoPen)
                painter.setBrush(fill)
                painter.drawRoundedRect(box.adjusted(1, 1, -1, -1), 6, 6)
                ink = QColor("#1a1206") if cell["events"] and not faded else QColor(TEXT if not faded else MUTED)
                painter.setPen(ink)
                painter.setFont(QFont(FONT, 8))
                painter.drawText(box.adjusted(7, 4, -6, -4), Qt.AlignLeft | Qt.AlignTop, str(cell["day"]))
                if cell["events"]:
                    name = QFont(FONT, 8)
                    name.setBold(True)
                    painter.setFont(name)
                    painter.drawText(box.adjusted(6, 18, -6, -3), Qt.AlignLeft | Qt.AlignTop | Qt.TextWordWrap,
                                     "\n".join(e["name"] for e in cell["events"]))


class EventPopup(QFrame):
    """What opens over the top bar's event: the month (or months) of the calendar, side by side."""

    def __init__(self):
        super().__init__(None, Qt.ToolTip | Qt.FramelessWindowHint)
        self.setObjectName("calendar")
        self.setStyleSheet("QFrame#calendar { background: #161b40; border: 1px solid rgba(139, 140, 248, 110); border-radius: 10px; }")
        self.row = QHBoxLayout(self)
        self.row.setContentsMargins(16, 12, 16, 16)
        self.row.setSpacing(24)
        self.grids: list[MonthGrid] = []

    def show_view(self, view: dict) -> None:
        while len(self.grids) < len(view["months"]):
            self.grids.append(MonthGrid())
            self.row.addWidget(self.grids[-1], 0, Qt.AlignTop)
        for index, grid in enumerate(self.grids):
            grid.setVisible(index < len(view["months"]))
            if index < len(view["months"]):
                grid.show_month(view["months"][index], view["weekdays"])
        self.adjustSize()

    def leaveEvent(self, _event) -> None:
        QTimer.singleShot(200, self.parent_label.maybe_hide)


class InventoryBadge(QWidget):
    """The top bar's inventory (owner, 2026-10-12): the game's bag icon, with a yellow dot when something expires
    within 24 h; on hover only the items that expire, with the time they have left."""

    def __init__(self):
        super().__init__()
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(5)
        self.icon = icon(PICTURES["inventory"], 28)
        row.addWidget(self.icon, 0, Qt.AlignVCenter)
        self.warn = False
        self.setVisible(False)

    def show_inventory(self, view: dict | None) -> None:
        self.setVisible(bool(view))
        if not view:
            return
        if view["warn"] != self.warn or self.icon.pixmap().isNull():
            self.warn = view["warn"]
            bag = QPixmap(str(PICTURES["inventory"])).scaled(56, 56, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            if self.warn:  # a yellow dot on the bag's corner, as the game marks news
                painter = QPainter(bag)
                painter.setRenderHint(QPainter.Antialiasing)
                painter.setPen(QPen(QColor(BACKGROUND), 3))
                painter.setBrush(QColor(COLOURS[YELLOW]))
                painter.drawEllipse(QRectF(36, 1, 18, 18))
                painter.end()
            bag.setDevicePixelRatio(2)
            self.icon.setPixmap(bag)
        self.setToolTip(tip_html(view["rows"]))


def tier_file(level: int) -> Path:
    """The game's shield of a manager's level (``babyshield_tier<n>.png`` from the site, owner 2026-12-09; D-033)."""
    return ASSETS / f"tier{level}.png"


class XpBar(QWidget):
    """A thin bar: how far the rating is through its level."""

    def __init__(self):
        super().__init__()
        self.fraction = 0.0
        self.setFixedSize(92, 6)

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(RING_TRACK))
        painter.drawRoundedRect(QRectF(0, 0, self.width(), self.height()), 3, 3)
        if self.fraction > 0:
            painter.setBrush(QColor(ACCENT))
            painter.drawRoundedRect(QRectF(0, 0, max(self.height(), self.width() * self.fraction), self.height()), 3, 3)
        painter.end()


def xp_tip(view: dict) -> str:
    """The XP's hover: the level on top, then one row per match of the last 7 days (date, club, score and rival,
    who he was, the change in colour), and the sum."""
    from html import escape

    def cell(text: str, colour: str = "#c9ccef", right: bool = False, bold: bool = False) -> str:
        return (f"<td align='{'right' if right else 'left'}' style='padding:2px 7px; white-space:nowrap; color:{colour};"
                f"{' font-weight:600;' if bold else ''}'>{escape(tr(text)).replace(' ', '&nbsp;')}</td>")

    rows = "".join("<tr>" + cell(r["when"], MUTED) + cell(r["club"]) + cell(r["match"]) + cell(r["rival"], MUTED)
                   + cell(r["value"], COLOURS[r["colour"]], True, True) + "</tr>" for r in view["rows"])
    line = "1px solid rgba(139, 140, 248, 90)"
    foot = (f"<tr><td colspan='5' style='padding:5px 7px 1px 7px; border-top:{line if rows else 'none'};"
            f" color:{COLOURS[view['foot_colour']]}; font-weight:600'>{escape(tr(view['foot']))}</td></tr>")
    return TIP_TITLE.format(escape(tr(view["title"]))) + f"<table cellspacing='0' cellpadding='0'>{rows}{foot}</table>"


class XpBadge(QWidget):
    """The top bar's XP (owner, 2026-12-09), beside the inventory: the game's shield of the level, the rating and a
    bar through the level; the last 7 days on hover; a click opens Ver → Experiência."""

    def __init__(self, on_click=None):
        super().__init__()
        self.on_click = on_click
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)
        self.shield = QLabel()
        self.shield.setFixedSize(30, 30)
        self.shield.setStyleSheet("background: transparent;")
        row.addWidget(self.shield, 0, Qt.AlignVCenter)
        column = QVBoxLayout()
        column.setContentsMargins(0, 0, 0, 0)
        column.setSpacing(3)
        self.number = text_label(9, True)
        self.bar = XpBar()
        column.addWidget(self.number)
        column.addWidget(self.bar)
        row.addLayout(column)
        self.level = None
        self.setCursor(Qt.PointingHandCursor)
        self.setVisible(False)

    def show_xp(self, view: dict | None) -> None:
        self.setVisible(bool(view))
        if not view:
            return
        if view["level"] != self.level:
            self.level = view["level"]
            shield = QPixmap(str(tier_file(self.level)))
            if not shield.isNull():
                shield = shield.scaled(60, 60, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                shield.setDevicePixelRatio(2)
            self.shield.setPixmap(shield)
        self.number.setText(view["rating"])
        self.bar.fraction = view["fraction"]
        self.bar.update()
        self.setToolTip(xp_tip(view))

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton and self.on_click:
            self.on_click()


class EventLabel(QLabel):
    """The top bar's event (owner, 2026-10-12): the one going on or the next, with its date; the calendar opens
    while the mouse is over it (and stays while the mouse is on the calendar)."""

    def __init__(self):
        super().__init__()
        self.setTextFormat(Qt.RichText)
        self.setFont(QFont(FONT, 10))
        self.setCursor(Qt.PointingHandCursor)
        self.popup = EventPopup()
        self.popup.parent_label = self
        self.view: dict | None = None
        self.setVisible(False)

    def show_calendar(self, view: dict | None) -> None:
        self.view = view
        self.setVisible(bool(view))
        if view:
            self.setText(rich(view["label"]))
            if self.popup.isVisible():
                self.popup.show_view(view)

    def enterEvent(self, _event) -> None:
        if not self.view:
            return
        self.popup.show_view(self.view)
        where = self.mapToGlobal(QPoint(0, self.height() + 6))
        screen = (self.screen() or QApplication.primaryScreen()).availableGeometry()  # the calendar is wide: keep it on screen
        where.setX(max(screen.left() + 8, min(where.x(), screen.right() - self.popup.width() - 8)))
        self.popup.move(where)
        self.popup.show()

    def leaveEvent(self, _event) -> None:
        QTimer.singleShot(200, self.maybe_hide)

    def maybe_hide(self) -> None:
        if not self.underMouse() and not self.popup.geometry().contains(QCursor.pos()):
            self.popup.hide()


_fixture_logos: dict[str, QPixmap | None] = {}  # club key -> its logo, small, for the season's calendar
_fetching: set[str] = set()


def fixture_logo(key: str | None, url: str | None, done) -> QPixmap | None:
    """A club's logo for the season's calendar, from ~/.osmbot/logos; fetched in the background the first time,
    then ``done()`` (the calendar repaints)."""
    if not key:
        return None
    if key in _fixture_logos:
        return _fixture_logos[key]
    target = LOGOS / f"{key}.png"
    if target.exists():
        _fixture_logos[key] = QPixmap(str(target)).scaled(44, 44, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        return _fixture_logos[key]
    if url and key not in _fetching:
        _fetching.add(key)

        def work() -> None:
            fetch_logo(key, url)
            _fetching.discard(key)
            done()

        threading.Thread(target=work, name="osmbot-logo", daemon=True).start()
    return None


class FixtureGrid(QWidget):
    """The club's season (owner, 2026-10-28), as the events' calendar but a box per round, no dates: on top
    "J15 · CASA" (or the cup round), the opponent's logo and name, the score once played; the cup in orange, the
    rests grey, the rounds gone by faded, the next match with a white edge."""
    WIDTH, HEIGHT, GAP, TITLE, COLUMNS, LOGO = 112, 66, 4, 26, 8, 22
    repaint_later = Signal()

    def __init__(self):
        super().__init__()
        self.view: dict = {"title": "", "cells": []}
        self.repaint_later.connect(self.update)

    def show_view(self, view: dict) -> None:
        self.view = view
        rows = -(-len(view["cells"]) // self.COLUMNS)
        self.setFixedSize(self.COLUMNS * (self.WIDTH + self.GAP) - self.GAP, self.TITLE + rows * (self.HEIGHT + self.GAP) - self.GAP)
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        title = QFont(FONT, 11)
        title.setBold(True)
        painter.setFont(title)
        painter.setPen(QColor(TEXT))
        painter.drawText(QRectF(2, 0, self.width(), self.TITLE - 6), Qt.AlignLeft | Qt.AlignVCenter, tr(self.view["title"]))
        small, bold = QFont(FONT, 8), QFont(FONT, 9)
        bold.setBold(True)
        for index, cell in enumerate(self.view["cells"]):
            row, column = divmod(index, self.COLUMNS)
            box = QRectF(column * (self.WIDTH + self.GAP), self.TITLE + row * (self.HEIGHT + self.GAP), self.WIDTH, self.HEIGHT)
            faded = cell["past"]
            fill = QColor(COLOURS[ORANGE] if cell["kind"] == "taça" else RING_TRACK)
            fill.setAlpha((70 if faded else 150) if cell["kind"] == "taça" else 60 if cell["kind"] == "folga" else 110 if faded else 255)
            painter.setPen(QPen(QColor(TEXT), 2) if cell["next"] else Qt.NoPen)
            painter.setBrush(fill)
            painter.drawRoundedRect(box.adjusted(1, 1, -1, -1), 6, 6)
            ink = QColor(MUTED if faded or cell["kind"] == "folga" else TEXT)
            painter.setFont(small)
            painter.setPen(ink)
            if cell["kind"] == "folga":
                painter.drawText(box, Qt.AlignCenter, tr(cell["top"]))
                continue
            painter.drawText(box.adjusted(7, 4, -6, -4), Qt.AlignLeft | Qt.AlignTop, tr(cell["top"]))
            logo = fixture_logo(cell["key"], cell["logo"], self.repaint_later.emit)
            line = QRectF(box.left() + 6, box.top() + 22, box.width() - 12, self.LOGO)
            if logo is not None and not logo.isNull():
                if faded:
                    painter.setOpacity(0.5)
                painter.drawPixmap(QRectF(line.left(), line.top(), self.LOGO, self.LOGO).toRect(), logo)
                painter.setOpacity(1.0)
            name_box = line.adjusted(self.LOGO + 5, 0, 0, 0)
            painter.setFont(bold)
            painter.setPen(ink)
            painter.drawText(name_box, Qt.AlignLeft | Qt.AlignVCenter,
                             painter.fontMetrics().elidedText(cell["name"], Qt.ElideRight, int(name_box.width())))
            if cell["score"]:
                painter.setPen(QColor(COLOURS[cell["colour"]]))
                painter.drawText(box.adjusted(6, 0, -7, -4), Qt.AlignRight | Qt.AlignBottom, cell["score"])


class FixturesPopup(QFrame):
    """What opens over "J15/38": the club's season (FixtureGrid)."""

    def __init__(self):
        super().__init__(None, Qt.ToolTip | Qt.FramelessWindowHint)
        self.setObjectName("calendar")
        self.setStyleSheet("QFrame#calendar { background: #161b40; border: 1px solid rgba(139, 140, 248, 110); border-radius: 10px; }")
        row = QHBoxLayout(self)
        row.setContentsMargins(16, 12, 16, 16)
        self.grid = FixtureGrid()
        row.addWidget(self.grid)

    def show_view(self, view: dict) -> None:
        self.grid.show_view(view)
        self.adjustSize()

    def leaveEvent(self, _event) -> None:
        QTimer.singleShot(200, self.parent_label.maybe_hide)


class FixturesLabel(EventLabel):
    """The season by the club's place (owner, 2026-11-02): a block per league round, green/yellow/red once played, faint
    the rest, then "J15/38"; the season opens while the mouse is over it (owner, 2026-10-28)."""

    GAP = 1
    TEXT_GAP = 8  # px between the blocks and "J15/38"

    def __init__(self):
        super().__init__()
        self.setFont(QFont(FONT, 9))
        self.setStyleSheet(f"color:{MUTED};")
        self.popup = FixturesPopup()
        self.popup.parent_label = self
        self.strip: list[dict] = []
        self.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

    def show_round(self, text: str, view: dict | None) -> None:
        self.view = view
        self.strip = (view or {}).get("strip") or []
        self.setText(tr(text) if text else "")
        self.setVisible(bool(text))
        self.update()
        if view and self.popup.isVisible():
            self.popup.show_view(view)

    def paintEvent(self, event) -> None:
        super().paintEvent(event)
        if not self.strip:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setPen(Qt.NoPen)
        room = self.width() - self.fontMetrics().horizontalAdvance(self.text()) - self.TEXT_GAP
        width = (room - self.GAP * (len(self.strip) - 1)) / len(self.strip)
        top = (self.height() - 10) / 2
        for index, block in enumerate(self.strip):
            colour = QColor(COLOURS[block["colour"]]) if block["colour"] else QColor(255, 255, 255, 120 if block["next"] else 38)
            painter.setBrush(colour)
            painter.drawRoundedRect(QRectF(index * (width + self.GAP), top, width, 10), 1, 1)


def escape_text(text: str) -> str:
    from html import escape

    return escape(text)
STADIUM_RING = {"still": (STILL_ARC, MUTED)}  # "moving": the timer colour; "top": the club's colour


def icon(path: Path, size: int) -> QLabel:
    """One of the bundled pictures at ``size`` px (an empty label if the file is missing)."""
    label = QLabel()
    label.setFixedSize(size, size)
    picture = QPixmap(str(path))
    if not picture.isNull():
        label.setPixmap(picture.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation))
    label.setStyleSheet("background: transparent;")
    return label


class SaleArrow(QWidget):
    """A small green arrow going up by the money while a sale is on the card (owner, 2026-10-10); who and how much
    on hover."""

    def __init__(self):
        super().__init__()
        self.setFixedSize(14, 22)
        self.step = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._move)

    def show_sales(self, sales: list[str]) -> None:
        self.setVisible(bool(sales))
        from html import escape

        self.setToolTip(tip_text("\n".join([tr("Vendas"), *(tr(sale) for sale in sales)])) if sales else "")
        if sales and not self.timer.isActive():
            self.timer.start(40)
        elif not sales:
            self.timer.stop()

    def _move(self) -> None:
        self.step = (self.step + 1) % 30
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        share = self.step / 30
        colour = QColor(COLOURS[GREEN])
        colour.setAlphaF(1 - share * 0.8)
        y = self.height() - 4 - share * 8
        painter.setPen(QPen(colour, 2.4, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        middle = self.width() / 2
        painter.drawLine(int(middle), int(y), int(middle), int(y - 11))
        painter.drawLine(int(middle - 5), int(y - 6), int(middle), int(y - 11))
        painter.drawLine(int(middle + 5), int(y - 6), int(middle), int(y - 11))


class Pitch(QWidget):
    """The eleven drawn on a pitch (owner, 2026-11-02: no table)."""

    WIDTH, HEIGHT, SPOT, AHEAD = 420, 470, 21, 38  # SPOT: the radius of a player's circle; AHEAD: an MCO's or MCD's step

    def __init__(self):
        super().__init__()
        self.setFixedSize(self.WIDTH, self.HEIGHT)
        self.view: dict | None = None

    def show_view(self, view: dict) -> None:
        self.view = view
        self.update()

    def _ground(self, painter: QPainter, field: QRectF) -> None:
        for index in range(8):  # the mowed stripes
            band = QRectF(field.left(), field.top() + index * field.height() / 8, field.width(), field.height() / 8)
            painter.fillRect(band, QColor(26, 92, 58) if index % 2 else QColor(30, 104, 65))
        painter.setBrush(Qt.NoBrush)
        painter.setPen(QPen(QColor(255, 255, 255, 80), 1.4))
        painter.drawRect(field)
        middle = field.center().y()
        painter.drawLine(QPointF(field.left(), middle), QPointF(field.right(), middle))
        painter.drawEllipse(field.center(), 42, 42)
        for box in (QRectF(field.center().x() - 88, field.top(), 176, 52), QRectF(field.center().x() - 88, field.bottom() - 52, 176, 52)):
            painter.drawRect(box)

    def _player(self, painter: QPainter, x: float, y: float, player: dict, room: float) -> None:
        centre = QPointF(x, y)
        painter.setPen(QPen(QColor(COLOURS.get(player["colour"], MUTED)), 2.6))
        painter.setBrush(QColor(10, 12, 32, 235))
        painter.drawEllipse(centre, self.SPOT, self.SPOT)
        font = QFont(FONT, 10)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(TEXT))
        painter.drawText(QRectF(x - self.SPOT, y - self.SPOT, 2 * self.SPOT, 2 * self.SPOT), Qt.AlignCenter, str(player["rating"]))
        font = QFont(FONT, 8)
        painter.setFont(font)
        name = painter.fontMetrics().elidedText(player["name"], Qt.ElideRight, int(room))
        below = QRectF(x - room / 2, y + self.SPOT + 2, room, 15)
        painter.setPen(QColor(0, 0, 0, 170))
        painter.drawText(below.translated(0, 1), Qt.AlignCenter, name)
        painter.setPen(QColor(TEXT))
        painter.drawText(below, Qt.AlignCenter, name)
        font.setPointSize(7)
        painter.setFont(font)
        tired = player.get("fitness") is not None
        painter.setPen(QColor(COLOURS[YELLOW]) if tired else QColor(255, 255, 255, 170))
        painter.drawText(below.translated(0, 13), Qt.AlignCenter, player["place"] + (f" · {tr('troca')}" if player.get("sub") else "")
                         + (f" · {player['fitness']}%" if tired else ""))

    def paintEvent(self, _event) -> None:
        if not self.view:
            return
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        font = QFont(FONT, 10)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(TEXT))
        painter.drawText(QRectF(0, 0, self.WIDTH, 22), Qt.AlignLeft | Qt.AlignVCenter, tr(self.view["title"]))
        field = QRectF(0.5, 28.5, self.WIDTH - 1, self.HEIGHT - 29)
        self._ground(painter, field)
        lines = self.view["lines"]
        step = (field.height() - 88) / max(len(lines) - 1, 1)
        for row, line in enumerate(lines):
            y = field.top() + 34 + row * step
            gap = field.width() / len(line)
            for across, depth, player in pitch_spots(line):
                self._player(painter, field.left() + across * field.width(), y - depth * self.AHEAD, player, min(gap - 4, 104))


class PitchPopup(QFrame):
    """What opens over the club's strength: the eleven (Pitch)."""

    def __init__(self):
        super().__init__(None, Qt.ToolTip | Qt.FramelessWindowHint)
        self.setObjectName("calendar")
        self.setStyleSheet("QFrame#calendar { background: #161b40; border: 1px solid rgba(139, 140, 248, 110); border-radius: 10px; }")
        row = QHBoxLayout(self)
        row.setContentsMargins(14, 10, 14, 14)
        self.pitch = Pitch()
        row.addWidget(self.pitch)

    def show_by(self, widget: QWidget, view: dict) -> None:
        self.pitch.show_view(view)
        self.adjustSize()
        screen = (widget.screen() or QApplication.primaryScreen()).availableGeometry()
        where = widget.mapToGlobal(QPoint(0, widget.height() + 6))
        if where.y() + self.height() > screen.bottom():
            where.setY(max(screen.top() + 8, widget.mapToGlobal(QPoint(0, 0)).y() - self.height() - 6))
        where.setX(max(screen.left() + 8, min(where.x(), screen.right() - self.width() - 8)))
        self.move(where)
        self.show()


class ValueBadge(QWidget):
    """The squad value in a circle, as in the game (owner, 2026-10-13): the short value inside a ring coloured by
    its place in the league by value; the whole value, players and average on hover."""

    def __init__(self, size: int = 40):
        super().__init__()
        self.setFixedSize(size, size)
        self.text, self.colour = "", MUTED
        self.eleven: dict | None = None
        self.popup: PitchPopup | None = None
        self.setVisible(False)

    def show_eleven(self, view: dict | None) -> None:
        self.eleven = view
        if view and self.popup and self.popup.isVisible():
            self.popup.pitch.show_view(view)

    def enterEvent(self, _event) -> None:
        if self.eleven:
            self.popup = self.popup or PitchPopup()
            self.popup.show_by(self, self.eleven)

    def leaveEvent(self, _event) -> None:
        if self.popup:
            self.popup.hide()

    def show_value(self, badge: dict | None) -> None:
        self.setVisible(bool(badge))
        if not badge:
            return
        self.text, self.colour = badge["text"], COLOURS.get(badge["colour"], MUTED)
        self.setToolTip(tip_text(tr(badge["tip"])))
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        box = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        painter.setPen(QPen(QColor(self.colour), 2.2))
        painter.setBrush(QColor(10, 12, 32, 170))
        painter.drawEllipse(box)
        font = QFont(FONT, 8 if len(self.text) <= (4 if self.width() >= 38 else 3) else 7)
        font.setBold(True)
        painter.setFont(font)
        painter.setPen(QColor(TEXT))
        painter.drawText(box, Qt.AlignCenter, self.text)


class ElidedLabel(QLabel):
    """One line that ends in "…" when it does not fit, instead of breaking."""

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setPen(self.palette().color(QPalette.WindowText))
        painter.setFont(self.font())
        painter.drawText(self.rect(), Qt.AlignLeft | Qt.AlignVCenter,
                         painter.fontMetrics().elidedText(self.text(), Qt.ElideRight, self.width()))

    def minimumSizeHint(self) -> QSize:
        return QSize(20, super().minimumSizeHint().height())


class MatchStripe(QFrame):
    """The next match (D-030): a small "CASA"/"FORA" tag in the corner, "vs Clube (8.º)" on one line and "em 3h33";
    painted in the club's colour (from its logo), the same home or away (owner, 2026-10-10); ⚠ for a direct rival."""

    def __init__(self):
        super().__init__()
        grid = QGridLayout(self)  # the tag on top; "vs Clube" and "em 3h33" on one line under it (owner, 2026-10-10)
        grid.setContentsMargins(14, 5, 14, 7)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(0)
        self.tag = text_label(7, True)
        self.warn = text_label(15, colour=YELLOW)  # a direct rival: bigger than the text (owner, 2026-10-13)
        self.warn.setText("⚠")
        self.text = ElidedLabel()
        self.text.setFont(QFont(FONT, 10))
        self.value = ValueBadge(34)  # the opponent's squad value, after its place (owner, 2026-10-13)
        self.left = text_label(10)
        line = QHBoxLayout()
        line.setSpacing(6)
        line.addWidget(self.warn, 0, Qt.AlignVCenter)
        line.addWidget(self.text, 0, Qt.AlignVCenter)
        line.addWidget(self.value, 0, Qt.AlignVCenter)  # right after the opponent's place
        line.addStretch(1)
        grid.addWidget(self.tag, 0, 0, 1, 2)
        grid.addLayout(line, 1, 0)
        grid.addWidget(self.left, 1, 1, Qt.AlignRight | Qt.AlignBottom)
        grid.setColumnStretch(0, 1)
        self.colour = ""
        self.set_colour(None)

    def set_colour(self, colour: str | None) -> None:
        """The club's colour, darkened enough for white text on top (the accent until the logo is in)."""
        c = QColor(colour or ACCENT)
        hue, sat, val, _ = c.getHsv()
        start = QColor.fromHsv(hue, sat, min(val, 150))
        name = start.name()
        if name == self.colour:
            return
        self.colour = name
        end = f"rgba({start.red()},{start.green()},{start.blue()},40)"
        self.setStyleSheet(f"MatchStripe {{ border-radius: 8px; background: qlineargradient(x1:0, y1:0, x2:1, y2:0, "
                           f"stop:0 {name}, stop:1 {end}); }} QLabel {{ background: transparent; color: #f2f2f7; }}")

    def show_match(self, match: dict | None) -> None:
        self.setVisible(bool(match))
        if not match:
            return
        self.tag.setText(tr(match["tag"]))
        self.tag.setStyleSheet("color: rgba(255,255,255,170); letter-spacing: 1px;")
        self.warn.setVisible(bool(match["danger"]))
        self.text.setText(tr(match["text"]))
        self.value.show_value(match.get("value"))
        self.value.show_eleven(match.get("eleven"))
        self.text.setToolTip(tip_pairs(match.get("tip")))
        self.left.setText(f"{tr('em')} <b style='font-size:15pt'>{match['left']}</b>" if match["left"] else "")


SALE_BLUE = "#1f6fd1"  # the game's blue for "SALE" players


def chip(text: str, background: str) -> QLabel:
    """A small rounded tag ("SALE", "reforço")."""
    label = text_label(7, True)
    label.setText(text)
    label.setStyleSheet(f"QLabel {{ background: {background}; color: #ffffff; border-radius: 3px; padding: 1px 5px; "
                        "letter-spacing: 1px; }")
    return label


class SaleStripe(QFrame):
    """The best buy (THEORY.md 7.7) as a blue stripe, as the game marks its "SALE" players (owner, 2026-10-15): the
    "SALE" tag when it has one and its marks (reforço, pechincha) on top with how many more, the player under it, then the price and
    the estimated resale profit; the 3 as a table on hover."""

    def __init__(self):
        super().__init__()
        grid = QVBoxLayout(self)
        grid.setContentsMargins(10, 6, 10, 7)
        grid.setSpacing(2)
        top = QHBoxLayout()
        top.setSpacing(4)
        self.ribbon = chip("SALE", "#3d8bff")  # only when the best one has the game's ribbon
        top.addWidget(self.ribbon)
        self.tags = [chip("", "rgba(255, 255, 255, 40)") for _ in range(2)]
        for tag in self.tags:
            top.addWidget(tag)
        top.addStretch(1)
        self.more = text_label(8)
        top.addWidget(self.more)
        grid.addLayout(top)
        self.player = ElidedLabel()
        self.player.setFont(QFont(FONT, 10, QFont.Bold))
        grid.addWidget(self.player)
        self.price = text_label(9)
        grid.addWidget(self.price)
        self.setStyleSheet(f"SaleStripe {{ border-radius: 8px; background: qlineargradient(x1:0, y1:0, x2:1, y2:0, "
                           f"stop:0 {SALE_BLUE}, stop:1 rgba(31, 111, 209, 50)); }} "
                           "QLabel { background: transparent; color: #f2f2f7; }")
        self.setVisible(False)

    def show_sale(self, sale: dict | None) -> None:
        self.setVisible(bool(sale))
        if not sale:
            return
        self.ribbon.setVisible(sale.get("sale", True))
        for tag, word in zip(self.tags, sale["tags"] + ["", ""]):
            tag.setText(tr(word))
            tag.setVisible(bool(word))
        self.more.setText(f"+{sale['more']}" if sale["more"] else "")
        self.more.setStyleSheet("color: rgba(255,255,255,170);")
        self.player.setText(tr(sale["player"]))
        profit = (f"&nbsp;&nbsp;·&nbsp;&nbsp;<span style='color:#b8f5c8'>{escape_text(tr(sale['profit']))}</span>"
                  if sale["profit"] else "")  # none with no pick by the rule (owner, 2026-12-01)
        self.price.setText(f"<b>{escape_text(tr(sale['price']))}</b>{profit}")
        self.price.setVisible(bool(sale["price"]))
        self.setToolTip(tip_grid(sale["tip"]) if sale["tip"] else "")
        self.by_pos = sale.get("by_pos") or {}
        self.setCursor(Qt.PointingHandCursor if self.by_pos else Qt.ArrowCursor)

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.LeftButton and getattr(self, "by_pos", None):
            QToolTip.hideText()
            self.popup = SaleList(self.by_pos)
            self.popup.show_at(self.mapToGlobal(QPoint(0, self.height() + 4)))
        super().mousePressEvent(event)


class SaleList(QFrame):
    """All the stripe's "SALE" on click, filtered by general position (owner, 2026-11-30): a chip per position that
    has any, the table under it; closes on a click outside, as a menu."""

    def __init__(self, by_pos: dict):
        from PySide6.QtWidgets import QButtonGroup

        super().__init__(None, Qt.Popup | Qt.FramelessWindowHint)
        self.setStyleSheet(f"SaleList {{ background:{BACKGROUND}; border:1px solid {SALE_BLUE}; border-radius:8px; }}")
        box = QVBoxLayout(self)
        box.setContentsMargins(10, 8, 10, 8)
        box.setSpacing(6)
        row = QHBoxLayout()
        row.setSpacing(6)
        group = QButtonGroup(self)
        group.setExclusive(True)
        self.table = QLabel()
        self.table.setTextFormat(Qt.RichText)
        scroll = QScrollArea()
        scroll.setWidget(self.table)
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; }")
        self.scroll = scroll
        for name, grid in by_pos.items():
            chip = QPushButton(f"{tr(name)} ({len(grid['rows'])})")
            chip.setCheckable(True)
            chip.setCursor(Qt.PointingHandCursor)
            chip.setStyleSheet(f"QPushButton {{ background:#1b1f45; border:1px solid #5a5d80; border-radius:11px; padding:3px 12px; color:{TEXT}; }}"
                               "QPushButton:hover { border-color:#8b8cf8; }"
                               f"QPushButton:checked {{ background:{SALE_BLUE}; border-color:{SALE_BLUE}; color:#ffffff; font-weight:bold; }}")
            chip.clicked.connect(lambda _=False, grid=grid: self.show_grid(grid))
            group.addButton(chip)
            row.addWidget(chip)
        row.addStretch(1)
        box.addLayout(row)
        box.addWidget(scroll)
        first = group.buttons()[0]
        first.setChecked(True)
        self.show_grid(next(iter(by_pos.values())))

    def show_grid(self, grid: dict) -> None:
        self.table.setText(tip_grid(grid))
        self.table.adjustSize()
        hint = self.table.sizeHint()
        self.scroll.setMinimumWidth(hint.width() + 20)
        self.scroll.setFixedHeight(min(hint.height() + 4, 420))
        self.adjustSize()

    def show_at(self, point: QPoint) -> None:
        screen = QApplication.screenAt(point) or QApplication.primaryScreen()
        area = screen.availableGeometry()
        x = min(point.x(), area.right() - self.width())
        y = point.y() if point.y() + self.height() <= area.bottom() else max(area.top(), point.y() - self.height() - 60)
        self.move(max(area.left(), x), y)
        self.show()


def column_title(text: str = "") -> QLabel:
    label = text_label(8, True)
    label.setStyleSheet(f"color:{MUTED}; letter-spacing:1px; font-weight:bold;")
    label.setText(tr(text))
    return label


def divider() -> QFrame:
    line = QFrame()
    line.setFixedWidth(1)
    line.setStyleSheet(f"background:{LINE};")
    return line


TRAINING_WIDTH = 104  # one column of the trainings and of the doctor/lawyer
# The Mac draws text at 72 dpi (a quarter smaller than Windows) and a 13" Mac is 1440 px wide: the club column and the
# right column are narrower there, so the board fits (owner, 2026-10-17)
MAC = sys.platform == "darwin"


TROPHIES = {key: ASSETS / f"eos_trophy_{key}.png" for key in ("league", "league_empty", "cup", "cup_empty")}
TICKET_FILE = ASSETS / "wc_ticket.png"  # the game's Winners Cup ticket (D-033, D-097)
COMPETITIONS = {"winners": (ASSETS / "winners_cup.png", "Taça dos Vencedores")}  # the emblem by the club's name


def sharp(path: Path, width: int = 0, height: int = 0) -> QPixmap:
    """A bundled picture at a size, sharp on a high-DPI screen too (empty when the file is missing)."""
    pixmap = QPixmap(str(path))
    if pixmap.isNull():
        return pixmap
    ratio = QApplication.instance().devicePixelRatio() if QApplication.instance() else 1.0
    scaled = (pixmap.scaledToWidth(round(width * ratio), Qt.SmoothTransformation) if width
              else pixmap.scaledToHeight(round(height * ratio), Qt.SmoothTransformation))
    scaled.setDevicePixelRatio(ratio)
    return scaled


class SeasonEnd(QWidget):
    """The end of the season in place of the pre-match steps (owner, 2026-11-06, D-097): the trophies (the game's
    images, empty when not won) and the Winners Cup ticket with when it expires."""

    def __init__(self, width: int):
        super().__init__()
        self.inner = width
        self.column = QVBoxLayout(self)
        self.column.setContentsMargins(0, 2, 0, 0)
        self.column.setSpacing(8)
        self.shown: dict | None = None

    def show_end(self, end: dict | None) -> None:
        """Built again only when it changes: the card is redrawn every second (the countdowns), and a block built
        again each time blinks (owner, 2026-11-06: "aparece tudo, desaparece tudo")."""
        if end == self.shown:
            return
        self.shown = end
        clear_layout(self.column)
        self.setVisible(bool(end))
        if not end:
            return
        for row in end["rows"]:
            line = QHBoxLayout()
            line.setSpacing(10)
            cup = QLabel()
            cup.setFixedWidth(30)
            cup.setAlignment(Qt.AlignCenter)
            cup.setPixmap(sharp(TROPHIES[row["icon"]], height=40))
            line.addWidget(cup)
            words = QVBoxLayout()
            words.setSpacing(0)
            title = text_label(10, True)
            title.setText(tr(row["title"]))
            words.addWidget(title)
            if row["note"]:
                note = text_label(8, colour=GREY)
                note.setText(escape_text(tr(row["note"])))
                words.addWidget(note)
            line.addLayout(words, 1)
            self.column.addLayout(line)
        ticket = end.get("ticket")
        if ticket:
            self.column.addSpacing(10)
            picture = QLabel()
            picture.setAlignment(Qt.AlignCenter)
            picture.setPixmap(sharp(TICKET_FILE, width=self.inner))
            self.column.addWidget(picture)
            for text, size, bold, colour in (("Bilhete para a", 8, False, GREY), (ticket["title"], 11, True, YELLOW),
                                             (ticket["expires"], 9, False, None), ("participar: no jogo", 8, False, GREY)):
                label = text_label(size, bold, colour)
                label.setAlignment(Qt.AlignCenter)
                label.setText(escape_text(tr(text)))
                self.column.addWidget(label)


def clear_layout(layout) -> None:
    """Empties a layout and the ones inside it, its widgets gone at once."""
    while layout.count():
        item = layout.takeAt(0)
        if item.widget():
            item.widget().setParent(None)
            item.widget().deleteLater()
        elif item.layout():
            clear_layout(item.layout())


class ClubCard(QFrame):
    """One club (D-030), three columns: the club (name, match, value, money, sponsors, stadium) · the trainings as
    rings · the pre-match checklist with the tired, injured and suspended players under it; at the end of the season
    the trophies and the Winners Cup ticket in place of the checklist (D-097)."""

    LABEL_WIDTH = 104
    FLAG = (16, 12)  # the league's country flag, before the place (owner, 2026-11-29)
    flag_ready = Signal(str)  # a flag fetched in the background: show it

    def __init__(self):
        super().__init__()
        self.setObjectName("card")
        self.country = None
        self.flag_ready.connect(lambda code: self._show_flag())
        self.colour = ""
        self.hovered = None  # the window's "read this club again" (set by the window)
        self.club_name = ""
        self.key = None  # <leagueId>_<teamId>: how the client's switches name this club (D-104)
        self.off = False  # the client turned the club off: the bot does not work on it
        self.timer = ACCENT  # running timers: the club's colour half faded once the logo is in
        self.full = COLOURS[GREEN]  # full rings: the club's colour a little stronger (owner, 2026-10-15)
        row = QHBoxLayout(self)
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(0)

        club = QVBoxLayout()
        club.setContentsMargins(18, 14, 16, 14)
        club.setSpacing(5)
        head = QHBoxLayout()
        head.setSpacing(10)
        self.logo = QLabel()
        self.logo.setFixedSize(48, 48)
        head.addWidget(self.logo)
        titles = QVBoxLayout()
        titles.setSpacing(0)
        name_row = QHBoxLayout()  # the name, and the money against the right edge with its icon (owner, 2026-10-10)
        name_row.setSpacing(6)
        self.name = ElidedLabel()
        self.name.setFont(QFont(FONT, 16, QFont.Bold))
        self.sale = SaleArrow()
        self.money = text_label(15, True)
        self.badge = ValueBadge()
        self.competition = QLabel()  # the Winners Cup's emblem, to tell that club apart (owner, 2026-11-09)
        self.competition.setFixedSize(26, 26)
        self.competition.setStyleSheet("background: transparent;")
        self.competition.hide()
        self.competition_key = None
        name_row.addWidget(self.competition, 0, Qt.AlignVCenter)
        name_row.addWidget(self.name, 1)
        name_row.addWidget(self.badge, 0, Qt.AlignVCenter)
        name_row.addWidget(self.sale, 0, Qt.AlignVCenter)
        name_row.addWidget(icon(FUNDS_FILE, 28), 0, Qt.AlignVCenter)
        name_row.addWidget(self.money, 0, Qt.AlignVCenter)
        self.header = text_label(9)
        paint(self.header, None)
        self.header.setStyleSheet(f"color:{MUTED};")
        self.round = FixturesLabel()  # "J15/38" by the place, the season on hover (owner, 2026-10-28)
        self.cup = text_label(9)
        self.cup.setStyleSheet(f"color:{MUTED};")
        titles.addLayout(name_row)
        place_row = QHBoxLayout()
        place_row.setSpacing(0)
        self.flag = QLabel()
        self.flag.setFixedSize(*self.FLAG)
        self.flag.setStyleSheet("background: transparent;")
        self.flag.hide()
        place_row.addWidget(self.flag, 0, Qt.AlignVCenter)
        place_row.addSpacing(5)
        self.flag_gap = place_row.itemAt(place_row.count() - 1)
        place_row.addWidget(self.header)
        place_row.addStretch(1)
        titles.addLayout(place_row)
        titles.addWidget(self.cup)
        titles.addSpacing(3)
        titles.addWidget(self.round)  # a line of its own: 48 blocks and the text do not fit beside the place
        head.addLayout(titles, 1)
        club.addLayout(head)
        club.addSpacing(4)
        self.match = MatchStripe()
        club.addWidget(self.match)
        club.addSpacing(4)
        self.facts = QGridLayout()
        self.facts.setHorizontalSpacing(10)
        self.facts.setVerticalSpacing(4)
        club.addLayout(self.facts)
        self.value = self._row(0, "Valor plantel")
        self.sponsors = self._row(1, "Patrocinadores")
        self.alerts = QVBoxLayout()  # a free transfer-list slot, under the sponsors (owner, 2026-10-10), then one label
        self.alerts.setSpacing(2)
        self.alerts.setContentsMargins(0, 0, 0, 0)
        self.facts.addLayout(self.alerts, 2, 0, 1, 4)
        club.addSpacing(6)
        club.addWidget(column_title("ESTÁDIO"))
        stadium = QHBoxLayout()  # three small rings: the part going up fills, the others stand still (owner, 2026-10-09)
        stadium.setSpacing(6)
        stadium.addStretch(1)
        self.stadium_cells = [RingCell(54, 5, 9, lines=1, cell_width=92, outer=7) for _ in range(3)]
        for cell in self.stadium_cells:
            stadium.addWidget(cell)
        stadium.addStretch(1)
        club.addLayout(stadium)
        club.addStretch(1)
        left = QWidget()
        left.setLayout(club)
        left.setFixedWidth(330 if MAC else 380)  # room for the squad value circle by the name (owner, 2026-10-13)
        row.addWidget(left)
        row.addWidget(divider())

        trainings = QVBoxLayout()
        trainings.setContentsMargins(16, 14, 16, 14)
        trainings.setSpacing(8)
        trainings.addWidget(column_title("TREINOS"))
        self.rings = QHBoxLayout()
        self.rings.setSpacing(10)
        self.rings.setAlignment(Qt.AlignLeft)  # in columns with the doctor and the lawyer under them
        trainings.addLayout(self.rings)
        trainings.addSpacing(10)
        care = QHBoxLayout()  # the doctor and the lawyer under the trainings, in the same columns (owner, 2026-10-10)
        care.setSpacing(10)
        self.care_cells = [CareCell(kind, TRAINING_WIDTH) for kind in ("doctor", "lawyer")]
        self.universal_cell = CareCell("universal", TRAINING_WIDTH)  # beside them, while active (owner, 2026-10-12)
        for cell in (*self.care_cells, self.universal_cell):
            care.addWidget(cell, 0, Qt.AlignTop)  # rings level, however many lines each has under it (owner, 2026-10-15)
        care.addStretch(1)
        trainings.addLayout(care)
        trainings.addStretch(1)
        self.ring_cells: list[tuple[QWidget, Ring, QLabel, QLabel]] = []
        row.addLayout(trainings, 1)
        row.addWidget(divider())

        prep = QVBoxLayout()
        prep.setContentsMargins(18, 14, 18, 14)
        prep.setSpacing(3)
        self.prep_title = column_title()
        prep.addWidget(self.prep_title)
        prep.addSpacing(4)
        self.prep = StepList(vertical=True, size=10, spacing=9)  # one row per step: icon and text (owner, 2026-10-10)
        self.prep.installEventFilter(self)  # hovered: this club read again (owner, 2026-11-09)
        prep.addWidget(self.prep)
        prep.addSpacing(7)  # a step's gap less half of the 4 px the boost rows are taller
        self.boosts = BoostList(size=10, spacing=9)  # secret training and training camp, after the steps (owner, 2026-10-14)
        prep.addWidget(self.boosts)
        self.late = LampRow(size=10)  # the camp + secret training 10 min before the match, by the owner's lamp (D-103)
        self.late.clicked = self._late_clicked
        prep.addWidget(self.late)
        self.season_end = SeasonEnd(235 - 36)  # the column's width less its margins
        self.season_end.hide()
        prep.addWidget(self.season_end)
        prep.addSpacing(8)
        self.tired = text_label(9, colour=YELLOW)
        self.tired.setWordWrap(True)
        prep.addWidget(self.tired)
        prep.addSpacing(4)
        self.sale_picks = SaleStripe()  # the "SALE" worth a look, the 3 on hover (THEORY.md 7.7)
        prep.addWidget(self.sale_picks)
        prep.addStretch(1)
        right = QWidget()
        right.setLayout(prep)
        right.setFixedWidth(235)
        row.addWidget(right)

    def _row(self, index: int, name: str) -> QLabel:
        title = text_label(9)
        title.setStyleSheet(f"color:{MUTED};")
        title.setText(tr(name))
        title.setFixedWidth(self.LABEL_WIDTH)
        value = text_label(10, True)
        value.setWordWrap(True)
        self.facts.addWidget(title, index, 0, Qt.AlignTop)
        self.facts.addWidget(value, index, 1, 1, 3)
        return value

    def show_competition(self, key: str | None) -> None:
        """The competition's emblem before the name, only when it is not a normal league (set once per change)."""
        if key == self.competition_key:
            return
        self.competition_key = key
        path, name = COMPETITIONS.get(key, (None, ""))
        picture = QPixmap(str(path)) if path else QPixmap()
        if picture.isNull():
            self.competition.hide()
            return
        self.competition.setPixmap(picture.scaled(26, 26, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.competition.setToolTip(tr(name))
        self.competition.show()

    def set_logo(self, pixmap: QPixmap | None, colour: str | None = None) -> None:
        self.match.set_colour(colour)
        self.set_colour(colour)
        if pixmap is not None and not pixmap.isNull():
            self.logo.setPixmap(pixmap.scaled(48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def set_colour(self, colour: str | None) -> None:
        """The club's colour, kept discreet (owner, 2026-10-10, option C): a thin line on top, a soft glow under it
        and the border; the plain card until the logo is in."""
        if not colour or colour == self.colour:
            return
        self.colour, self.timer, self.full = colour, soft(colour), soft(colour, FULL)
        c = QColor(colour)
        glow, border = (f"rgba({c.red()},{c.green()},{c.blue()},{alpha})" for alpha in (70, 90))
        self.setStyleSheet(f"QFrame#card {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {glow}, "
                           f"stop:0.25 {CARD}, stop:1 {CARD}); border: 1px solid {border}; "
                           f"border-top: 3px solid {colour}; border-radius: 14px; }}")

    def eventFilter(self, watched, event) -> bool:
        """The mouse onto the pre-match steps or a transfer-list line: ask for this club to be read again (the window
        keeps 10 s between two readings of a club, owner 2026-11-09)."""
        if event.type() == QEvent.Enter and self.hovered and self.club_name:
            self.hovered(self.club_name)
        return False

    def set_off(self, off: bool) -> None:
        """A club the bot does not work on (Definições → Clubes e automações): the whole card goes grey, with
        "desativado" after the name. It still reads and shows the club."""
        changed = off != self.off
        self.off = off
        if changed or (off and self.graphicsEffect() is None):
            if off:
                effect = QGraphicsColorizeEffect(self)
                effect.setColor(QColor("#9a9a9a"))
                effect.setStrength(1.0)
                self.setGraphicsEffect(effect)
            else:
                self.setGraphicsEffect(None)
        if self.club_name:
            self.name.setText(self.club_name + (f"  ·  {tr('desativado')}" if off else ""))

    def _late_clicked(self) -> None:
        """Light the lamp after the owner's yes to the price, or put it out (D-103). Only the config is written here:
        the bot does the booking, and a pass is asked for so that it knows when to wake."""
        from osmbot.game import camp
        from osmbot.game.loop import request_pass

        late = self.late.late
        key = late.get("key") or self.key
        lit = late["on"] if self.late.override is None else self.late.override
        if lit:
            answer = QMessageBox.question(self, "OSMbot", tr("Desligar o estágio + treino secreto a 10 min do jogo?"))
            if answer != QMessageBox.Yes:
                return
            camp.set_lamp(key, None)
        else:
            answer = QMessageBox.question(self, "OSMbot", tr(late["question"]))
            if answer != QMessageBox.Yes:
                return
            camp.set_lamp(key, {**late["lamp"], "aceite": time.time()})
        self.late.override = not lit
        self.late.show_late(late)
        request_pass("Estágio a 10 min " + ("desligado" if lit else "ligado"))
        if self.hovered and self.club_name:
            self.hovered(self.club_name)

    def _show_flag(self) -> None:
        """The flag of the league's country, the name on hover; fetched in the background the first time."""
        country = self.country
        target = FLAGS / f"{country['code']}.svg" if country else None
        if target is not None and not target.exists():
            code = country["code"]
            if code not in _flag_tries:  # once per run: a country the server does not have stays without a flag
                _flag_tries.add(code)
                threading.Thread(target=lambda: fetch_flag(code) and self.flag_ready.emit(code), name="osmbot-flag",
                                 daemon=True).start()
            target = None
        if target is None:
            self.flag.hide()
            self.flag_gap.changeSize(0, 0)
            return
        ratio = self.devicePixelRatioF()
        w, h = self.FLAG
        reader = QImageReader(str(target))  # the SVG drawn at the size it is shown, sharp on any screen
        reader.setScaledSize(QSize(round(w * ratio), round(h * ratio)))
        pixmap = QPixmap.fromImage(reader.read())
        pixmap.setDevicePixelRatio(ratio)
        self.flag.setPixmap(pixmap)
        self.flag.setToolTip(country["en"] if language() == "en" else country["pt"])
        self.flag_gap.changeSize(5, 0)
        self.flag.show()

    def show_club(self, club: dict) -> None:
        self.club_name = club["name"]
        self.key = club.get("key")
        self.name.setText(club["name"] + (f"  ·  {tr('desativado')}" if self.off else ""))
        self.header.setText(tr(club["header"]))
        self.country = club.get("country")
        self._show_flag()
        self.header.setToolTip(tip_grid(club.get("table_tip"), self.colour))  # as the game's table (owner, 2026-10-15)
        self.round.show_round(club.get("round") or "", club.get("fixtures"))
        self.cup.setText(tr(f"🏆 {club['cup_line']}"))
        self.match.show_match(club["match"])
        while self.alerts.count() > len(club["alerts"]):
            self.alerts.takeAt(self.alerts.count() - 1).widget().deleteLater()
        while self.alerts.count() < len(club["alerts"]):
            label = text_label(10, True, YELLOW)
            label.setWordWrap(True)
            label.installEventFilter(self)  # the free transfer-list slots: hovered, read again
            self.alerts.addWidget(label)
        for index, (line, tip) in enumerate(zip(club["alerts"], club["alerts_tips"])):
            label = self.alerts.itemAt(index).widget()
            label.setText(f"⚠ {escape_text(tr(line))}")
            label.setToolTip(tip_text(tr(tip)) if tip else "")
        squad = club["squad"]  # the place in colour, the total in white; players and average on hover
        gap = "&nbsp;&nbsp;&nbsp;" if squad["place"] else ""
        self.value.setText(rich([(squad["place"], squad["colour"])]) + gap + rich([(squad["total"], None if squad["place"] else GREY)]))
        self.value.setToolTip(tip_grid(squad["table_tip"], self.colour) if squad.get("table_tip") else tip_text(tr(squad["tip"])))
        self.money.setText(rich([(club["money"], None)]))
        self.sale.show_sales(club["sales"])
        sponsors = club["sponsors"]
        self.sponsors.setText(rich([(sponsors["text"], sponsors["colour"])]))
        self.sponsors.setToolTip(tip_text(tr(sponsors["tip"])))
        rings = club["stadium_rings"]
        for index, cell in enumerate(self.stadium_cells):
            cell.setVisible(index < len(rings))
            if index < len(rings):
                ring = rings[index]  # only the name under it; on hover the middle says MAX or the time left
                moving = ring["state"] == "moving"
                top = self.full  # a full part as every full ring (owner, 2026-10-15)
                arc, text = (self.timer, TEXT) if moving else (top, top) if ring["state"] == "top" else STADIUM_RING["still"]
                cell.ring.show_ring(ring["level"], ring["done"], arc, text)
                cell.ring.hover = ((ring["left"], TEXT) if moving else ("MAX", top) if ring["state"] == "top" else None)
                cell.ring.ticks = ring.get("cycles")  # on hover: the level's cycles round the ring (owner, 2026-10-28)
                cell.say((ring["name"], TEXT if moving else MUTED))
        for cell, ring in zip(self.care_cells, club["care"]):
            cell.show_care(ring, self.timer, self.full)
        self.universal_cell.show_care(club["universal"], self.timer, self.full)
        end = club.get("season_end")
        self.prep_title.setText(tr("FIM DE ÉPOCA") if end else tr(club["prep_title"]))
        if end:  # the steps and boosts hidden, not filled and hidden again every second (it blinked)
            self.prep.hide()
            self.boosts.hide()
            self.late.hide()
        else:
            self.prep.show()
            self._show_prep(club["prep"]["steps"])
            self.boosts.show_boosts(club["prep"].get("boosts") or [])
            self.late.show_late(club["prep"].get("late"))
        self.season_end.show_end(end)
        self._show_trainings(club["trainings"])
        self.show_competition(club.get("competition"))
        self.badge.show_value(club.get("value_badge"))
        self.badge.show_eleven(club.get("eleven"))
        self.tired.setVisible(bool(club["tired"] or club.get("morale") or club["rest"] or club.get("reminders")))
        self.tired.setText("<br>".join(escape_text(line) for line in  # rich text: a "\n" would read as a space
                                       ([tr(f"⚠ Cansados: {club['tired']}")] if club["tired"] else [])
                                       + ([tr(f"⚠ Moral baixa: {club['morale']}")] if club.get("morale") else [])
                                       + [f"⚠ {tr(line)}" for line in club["rest"] + (club.get("reminders") or [])]))
        self.tired.setToolTip(tip_text("\n\n".join(tr(part) for part in (club.get("tired_tip") or "").split("\n\n"))))
        self.sale_picks.show_sale(club.get("sale"))

    def _show_prep(self, steps: list) -> None:
        """A step out of the owner's rule says why on hover (THEORY.md section 21); a green one may carry a note (a
        choice within the rule, e.g. the 4-4-2 B for want of wingers)."""
        def tip(kind: str, why: list[str]):
            title = tr("Aceite") if kind == "done" else None  # out of the rule: no title, the yellow says it (owner, 2026-10-27)
            if any(pattern.match(line) for pattern, _, _ in SWAPS for line in why):  # the bench: a table
                return tip_swaps(why, title, GREEN if kind == "done" else YELLOW)
            if any(ROLES.match(line) for line in why):  # the specialists: a table too
                return tip_roles(why, title, GREEN if kind == "done" else YELLOW)
            if any(TACTIC_ROW.match(line) or TACTIC_OTHER.match(line) for line in why):  # the tactics (D-073)
                return tip_tactic(why, title, GREEN if kind == "done" else YELLOW)
            return [(None, tr(line), GREEN if kind == "done" else YELLOW) for line in why]

        self.prep.show_steps([(kind, tr(name) + (f" {tr(extra)}" if extra else ""), StepIcon.COLOURS[kind],
                               tip(kind, why), tr("Aceite") if kind == "done" and why else None)
                              for kind, name, extra, why in steps])

    def _show_trainings(self, rows: list) -> None:
        while len(self.ring_cells) < len(rows):
            cell = QWidget()
            cell.setFixedWidth(TRAINING_WIDTH)
            column = QVBoxLayout(cell)
            column.setContentsMargins(0, 0, 0, 0)
            column.setSpacing(2)
            ring, name, pos = Ring(), text_label(10), text_label(8)
            pos.setStyleSheet(f"color:{MUTED};")
            for widget in (ring, name, pos):
                column.addWidget(widget, 0, Qt.AlignHCenter)
            self.rings.addWidget(cell)
            self.ring_cells.append((cell, ring, name, pos))
        for index, (cell, ring, name, pos) in enumerate(self.ring_cells):
            cell.setVisible(index < len(rows))
            if index >= len(rows):
                continue
            player, position, left, colour, done, skipped = rows[index]
            ring.set(tr(left), colour, done, skipped, self.timer, self.full)  # the cone inside; the time on hover (owner, 2026-10-10)
            ring.picture = picture("training")
            ring.hover = (tr(left), self.full if colour == GREEN else TEXT)
            name.setText(player)
            pos.setText(tr(position))


class SideTab(QFrame):
    """The thin tab on the board's right edge: the mouse over it opens the right column (owner, 2026-11-02)."""

    WIDTH = 18

    def __init__(self, opened):
        super().__init__()
        self.opened = opened
        self.setObjectName("sideTab")
        self.setStyleSheet("QFrame#sideTab { background: rgba(139, 140, 248, 70); border-radius: 8px; }")
        self.setFixedWidth(self.WIDTH)
        self.setCursor(Qt.PointingHandCursor)
        column = QVBoxLayout(self)
        column.setContentsMargins(0, 0, 0, 0)
        mark = QLabel("‹")
        mark.setAlignment(Qt.AlignCenter)
        mark.setStyleSheet(f"color:{TEXT}; background: transparent; font-size: 14pt;")
        column.addWidget(mark)

    def enterEvent(self, _event) -> None:
        self.opened()


class Backdrop(QWidget):
    """The board's background (D-030): the stadium picture, filling the window, darkened so the boxes read well."""

    def __init__(self):
        super().__init__()
        self.picture = QPixmap(str(BACKGROUND_FILE)) if BACKGROUND_FILE.exists() else QPixmap()
        self.cache: QPixmap | None = None

    def resizeEvent(self, _event) -> None:
        self.cache = None

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        if self.picture.isNull():
            painter.fillRect(self.rect(), QColor(BACKGROUND))
            return
        if self.cache is None or self.cache.size() != self.size():
            scaled = self.picture.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
            x, y = (scaled.width() - self.width()) // 2, (scaled.height() - self.height()) // 2
            self.cache = scaled.copy(x, y, self.width(), self.height())
        painter.drawPixmap(0, 0, self.cache)
        painter.fillRect(self.rect(), QColor(4, 6, 22, 120))


class Timeline(QWidget):
    """The timeline (D-030): "now" in the middle; above it what comes next, the soonest right above "now";
    below it what the bot already did, newest first, fading as it goes down."""

    ROW = 46
    NOW = 44
    TIME_WIDTH = 62
    ICON = 26  # the event's picture (owner, 2026-10-10: bigger)
    LOGO = 14  # the club's logo before its name on a club's event (owner, 2026-10-10: option A)

    def __init__(self):
        super().__init__()
        self.future: list[dict] = []
        self.past: list[dict] = []
        self.now_text = ""
        self.colours: list[str] = []
        self.logos: list[QPixmap | None] = []
        self.setMinimumHeight(260)

    def set(self, timeline: dict, colours: list[str], now_text: str, logos: list[QPixmap | None] | None = None) -> None:
        self.future, self.past, self.colours, self.now_text = timeline["future"], timeline["past"], colours, now_text
        self.logos = logos or []
        self.update()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        width, centre = self.width(), self.height() / 2
        line_x = self.TIME_WIDTH + 14
        painter.setPen(QPen(QColor(LINE), 2))
        painter.drawLine(int(line_x), 0, int(line_x), self.height())
        top_of_now = centre - self.NOW / 2
        for index, event in enumerate(self.future):
            y = top_of_now - (index + 1) * self.ROW
            if y < 0:  # only whole rows
                break
            club = event.get("club")
            colour = self.colours[club] if club is not None and club < len(self.colours) else ACCENT
            logo = self.logos[club] if club is not None and club < len(self.logos) else None
            self._row(painter, y, tr(event["left"]), tr(event["title"]), tr(event["sub"]), colour, 1.0, ACCENT_LIGHT,
                      filled=False, icon=event.get("icon", ""), logo=logo)
        for index, entry in enumerate(self.past):
            y = centre + self.NOW / 2 + index * self.ROW
            if y + self.ROW > self.height():
                break
            fade = max(0.18, 1 - 0.16 * (index + 1))
            self._row(painter, y, entry["time"], tr(entry["title"]), tr(entry["sub"]), MUTED, fade, MUTED, filled=True,
                      icon=entry.get("icon", ""))
        pill = QRectF(4, top_of_now + 3, width - 8, self.NOW - 6)
        painter.setPen(Qt.NoPen)
        painter.setBrush(QColor(139, 140, 248, 60))
        painter.drawRoundedRect(pill, 10, 10)
        if self.now_text == "à espera":  # the bot waits: the timer on the line (owner, 2026-10-10)
            timer = picture("timer").scaled(self.ICON + 4, self.ICON + 4, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            painter.drawPixmap(int(line_x - timer.width() / 2), int(centre - timer.height() / 2), timer)
        else:
            painter.setBrush(QColor(ACCENT))
            painter.drawEllipse(QRectF(line_x - 7, centre - 7, 14, 14))
        painter.setPen(QColor(ACCENT_LIGHT))
        painter.setFont(QFont(FONT, 8, QFont.Bold))
        painter.drawText(QRectF(4, top_of_now, self.TIME_WIDTH, self.NOW), Qt.AlignRight | Qt.AlignVCenter, tr("AGORA"))
        painter.setPen(QColor(TEXT))
        painter.setFont(QFont(FONT, 10, QFont.Bold))
        text = painter.fontMetrics().elidedText(tr(self.now_text), Qt.ElideRight, int(width - line_x - 30))
        painter.drawText(QRectF(line_x + 18, top_of_now, width - line_x - 24, self.NOW), Qt.AlignLeft | Qt.AlignVCenter, text)

    def _row(self, painter: QPainter, y: float, when: str, title: str, sub: str, colour: str, fade: float,
             time_colour: str, filled: bool, icon: str = "", logo: QPixmap | None = None) -> None:
        def tone(name: str) -> QColor:
            c = QColor(name)
            c.setAlphaF(fade)
            return c

        line_x = self.TIME_WIDTH + 14
        text_x = line_x + 22
        room = int(self.width() - text_x - 6)
        painter.setPen(tone(time_colour))
        painter.setFont(QFont(FONT, 10, QFont.Bold))
        painter.drawText(QRectF(0, y, self.TIME_WIDTH, self.ROW * 0.55), Qt.AlignRight | Qt.AlignVCenter, when)
        middle = QPointF(line_x, y + self.ROW * 0.275)
        if icon:  # the kind of event as a picture on the line (owner, 2026-10-10)
            painter.setOpacity(fade)
            if icon in ("cross", "card"):
                painter.save()
                painter.translate(middle.x(), middle.y())
                painter.scale(1.8, 1.8)
                painter.translate(-5.5, -6.5)
                Mark.draw(painter, icon)
                painter.restore()
            else:
                picture_ = picture(icon).scaled(self.ICON, self.ICON, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                painter.drawPixmap(int(middle.x() - picture_.width() / 2), int(middle.y() - picture_.height() / 2), picture_)
            painter.setOpacity(1.0)
        else:
            painter.setPen(QPen(tone(colour), 2.5))
            painter.setBrush(tone(colour) if filled else QColor(BACKGROUND))
            painter.drawEllipse(QRectF(line_x - 5, y + self.ROW * 0.275 - 5, 10, 10))
        painter.setPen(tone(TEXT))
        painter.setFont(QFont(FONT, 10))
        painter.drawText(QRectF(text_x, y, room, self.ROW * 0.55), Qt.AlignLeft | Qt.AlignVCenter,
                         painter.fontMetrics().elidedText(title, Qt.ElideRight, room))
        if sub:
            sub_x = text_x
            if logo is not None and not logo.isNull():  # whose event: the club's logo, small, before the line
                small = logo.scaled(self.LOGO, self.LOGO, Qt.KeepAspectRatio, Qt.SmoothTransformation)
                painter.setOpacity(fade)
                painter.drawPixmap(int(sub_x), int(y + self.ROW * 0.7 - small.height() / 2), small)
                painter.setOpacity(1.0)
                sub_x += self.LOGO + 4
            painter.setPen(tone(MUTED))
            painter.setFont(QFont(FONT, 8))
            painter.drawText(QRectF(sub_x, y + self.ROW * 0.5, room - (sub_x - text_x), self.ROW * 0.4),
                             Qt.AlignLeft | Qt.AlignVCenter,
                             painter.fontMetrics().elidedText(sub, Qt.ElideRight, int(room - (sub_x - text_x))))


class Spinner(QWidget):
    """The "loading" sign: an arc that turns while the game is being read."""

    def __init__(self, size: int = 44):
        super().__init__()
        self.angle = 0
        self.setFixedSize(size, size)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._turn)

    def _turn(self) -> None:
        self.angle = (self.angle + 30) % 360
        self.update()

    def showEvent(self, _event) -> None:
        self.timer.start(80)

    def hideEvent(self, _event) -> None:
        self.timer.stop()

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        box = QRectF(self.rect()).adjusted(4, 4, -4, -4)
        painter.setPen(QPen(QColor("#333333"), 4))
        painter.drawEllipse(box)
        painter.setPen(QPen(QColor(COLOURS[GREEN]), 4, Qt.SolidLine, Qt.RoundCap))
        painter.drawArc(box, -self.angle * 16, 100 * 16)


class Bridge(QObject):
    """Carries what the background threads read to the window (Qt widgets live in the main thread only)."""

    board = Signal(object)
    finished = Signal(str)
    read = Signal(object)
    club = Signal(object)  # one club read again (its card hovered)
    login = Signal(str)
    logo = Signal(str)
    stop = Signal()  # "/parar" on Telegram (D-116): the same as Sair in the tray


class NoticesWindow(QWidget):
    """Ver → Avisos e erros: the problems and warnings of this run, in a window of their own."""

    def __init__(self, parent: QWidget):
        super().__init__(parent, Qt.Window)
        self.setWindowTitle(tr("OSMbot — Avisos e erros"))
        layout = QVBoxLayout(self)
        self.table = make_table(["Hora", "Tipo", "Mensagem"], [70, 60])
        layout.addWidget(self.table)
        self.resize(760, 320)

    def show_notices(self, notices: list, again: bool = False) -> None:
        if self.table.rowCount() == len(notices) and not again:
            return
        self.table.setRowCount(len(notices))
        for row, (when, kind, text) in enumerate(notices):
            set_cell(self.table, row, 0, when)
            set_cell(self.table, row, 1, kind, RED if kind == "Erro" else YELLOW)
            set_cell(self.table, row, 2, text)
        self.table.scrollToBottom()


READ_EVERY = 180  # s: the window reads the board on its own this often (owner, 2026-10-09)
READ_HIDDEN_EVERY = 900  # s: the same while the window is hidden or minimised (owner, 2026-10-12: fewer requests)
READ_ERROR = "Não consegui ler o jogo"


CLUB_READ_GAP = 10  # seconds between two readings of one club on its own (its card hovered)
LAUNCHER_SIZE = QSize(520, 290)
BOARD_SIZE = QSize(1400, 800)
START, LOADING, BOARD = 0, 1, 2


class TickBox(QCheckBox):
    """A switch drawn by hand: a rounded square, with a tick when it is on (grey when it cannot be changed)."""

    def __init__(self):
        super().__init__()
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(24, 24)

    def paintEvent(self, event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        on, enabled = self.isChecked(), self.isEnabled()
        fill = ("#3fa66a" if enabled else "#3b4a41") if on else ("#1b1f45" if enabled else "#232323")
        border = fill if on else ("#8b8cf8" if enabled and self.underMouse() else "#5a5d80" if enabled else "#3a3a3a")
        painter.setPen(QPen(QColor(border), 1.4))
        painter.setBrush(QColor(fill))
        painter.drawRoundedRect(QRectF(1.5, 1.5, 21, 21), 6, 6)
        if on:
            painter.setPen(QPen(QColor("#ffffff" if enabled else "#7d8a82"), 2.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            painter.drawPolyline([QPointF(6.5, 12.5), QPointF(10.5, 16.5), QPointF(17.5, 8)])


class SettingsDialog(QDialog):
    """A grid of switches, one column per club and one row per automation. The "Clube ativo" row comes first and,
    when it is off, the club's other switches go grey (everything of that club is off); their choices are kept."""

    def __init__(self, parent: QWidget, clubs: list[dict]):
        super().__init__(parent)
        from osmbot import settings

        self.settings, self.clubs, self.columns = settings, clubs, {}
        self.setWindowTitle(tr("Clubes e automações"))
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 16)
        layout.setSpacing(12)
        title = QLabel(tr("Clubes e automações"))
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)
        hint = QLabel(tr("Só muda o que o bot faz; a janela continua a mostrar todos os clubes. Aplica-se ao fechar esta janela."))
        hint.setWordWrap(True)
        hint.setStyleSheet(f"color:{MUTED};")
        layout.addWidget(hint)
        body = QWidget()  # the cards scroll when the clubs do not fit the screen
        body_layout = QVBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(12)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(body)
        layout.addWidget(scroll, 1)
        if not clubs:
            body_layout.addWidget(QLabel(tr("Ainda não li os clubes. Usa Ver → Atualizar e volta aqui.")))
        else:
            card = QFrame()
            card.setObjectName("calendar")
            card.setStyleSheet("QFrame#calendar { background: #161b40; border: 1px solid rgba(139, 140, 248, 110); border-radius: 10px; }")
            grid = QGridLayout(card)
            grid.setContentsMargins(18, 14, 18, 14)
            grid.setHorizontalSpacing(34)
            grid.setVerticalSpacing(10)
            self._build(grid)
            body_layout.addWidget(card)
        body_layout.addWidget(self._account_card())
        body_layout.addStretch(1)
        close = QPushButton(tr("Fechar"))
        close.clicked.connect(self.accept)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(close)
        layout.addLayout(row)
        body.adjustSize()
        bar = self.style().pixelMetric(QStyle.PM_ScrollBarExtent)
        width = max(body.sizeHint().width(), body.minimumSizeHint().width()) + bar + 48  # it grows to fit: never a sideways scroll
        screen = (parent.screen() if parent is not None else None) or QApplication.primaryScreen()
        room = int(screen.availableGeometry().height() * 0.88) if screen else 700
        self.setMinimumWidth(width)
        self.resize(width, min(self.sizeHint().height() + 40, room))

    def _build(self, grid: QGridLayout) -> None:
        saved = self.settings.load()
        self.heads = {}
        for column, club in enumerate(self.clubs, start=1):
            head = QWidget()
            box = QVBoxLayout(head)
            box.setContentsMargins(0, 0, 0, 0)
            box.setSpacing(4)
            pixmap, colour = self.parent()._logo(club) if hasattr(self.parent(), "_logo") and club.get("logo_key") else (None, None)
            badge = QLabel()
            badge.setAlignment(Qt.AlignCenter)
            if pixmap is not None:
                badge.setPixmap(pixmap.scaled(40, 40, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            box.addWidget(badge)
            label = QLabel()
            label.setAlignment(Qt.AlignCenter)
            box.addWidget(label)
            bar = QFrame()  # the club's colour, as on the card's stripe
            bar.setFixedHeight(3)
            bar.setStyleSheet(f"background:{colour or LINE}; border-radius: 1px;")
            box.addWidget(bar)
            grid.addWidget(head, 0, column)
            self.heads[club["key"]] = label
            self.columns[club["key"]] = []
        rows = [(None, tr("Clube ativo (o bot trabalha nele)"))] + [(k, tr(label)) for k, label in self.settings.AUTOMATIONS.items()]
        for index, (automation, label) in enumerate(rows):
            row = 1 if index == 0 else index + 2  # row 2 is the line under the club switch
            name = QLabel(label)
            name.setStyleSheet("font-weight: bold;" if automation is None else "")
            grid.addWidget(name, row, 0)
            for column, club in enumerate(self.clubs, start=1):
                key = club["key"]
                if automation == self.settings.FRIENDLIES:  # a number, not a tick (D-120)
                    box = self._friendlies_box(key, saved)
                    grid.addWidget(box, row, column, Qt.AlignCenter)
                    self.columns[key].append(box)
                    continue
                box = TickBox()
                box.setChecked(self.settings.active(saved, key) if automation is None
                               else ((saved.get(key) or {}).get("automacoes") or {}).get(automation, True) is not False)
                box.toggled.connect(lambda on, key=key, automation=automation: self._switch(key, automation, on))
                grid.addWidget(box, row, column, Qt.AlignCenter)
                if automation is not None:
                    self.columns[key].append(box)
            if automation is None:  # a line under the club switch, then the automations
                line = QFrame()
                line.setFixedHeight(1)
                line.setStyleSheet(f"background:{LINE};")
                grid.addWidget(line, row + 1, 0, 1, len(self.clubs) + 1)
        for club in self.clubs:
            self._refresh(club["key"], self.settings.active(saved, club["key"]))

    def _friendlies_box(self, key: str, saved: dict) -> QWidget:
        """How many friendlies a round in the club, 0 ("não") to 8; an event doubles them (D-120)."""
        from PySide6.QtWidgets import QSpinBox

        box = QSpinBox()
        box.setRange(0, self.settings.FRIENDLIES_MAX)
        box.setSpecialValueText(tr("não"))
        box.setAlignment(Qt.AlignCenter)
        box.setMinimumWidth(64)
        box.setToolTip(tr("Amigáveis por jornada; nos eventos de amigáveis faz o dobro"))
        box.setValue(self.settings.friendlies(saved, key))
        box.valueChanged.connect(lambda value, key=key: set_pref(
            "clubes", self.settings.with_club(self.settings.load(), key, automation=self.settings.FRIENDLIES, on=value)))
        return box

    def _account_card(self) -> QFrame:
        """What belongs to the whole account, not to a club: the videos, the rewards, the items, and the day's ceiling of boss coins."""
        from osmbot.game.wallet import spent_today

        card = QFrame()
        card.setObjectName("calendar")
        card.setStyleSheet("QFrame#calendar { background: #161b40; border: 1px solid rgba(139, 140, 248, 110); border-radius: 10px; }")
        grid = QGridLayout(card)
        grid.setContentsMargins(18, 14, 18, 14)
        grid.setHorizontalSpacing(34)
        grid.setVerticalSpacing(10)
        title = QLabel(tr("Conta (todos os clubes)"))
        title.setStyleSheet("font-weight: bold;")
        grid.addWidget(title, 0, 0, 1, 2)
        account = self.settings.load_account()
        for row, (automation, label) in enumerate(self.settings.ACCOUNT.items(), start=1):
            grid.addWidget(QLabel(tr(label)), row, 0)
            box = TickBox()
            box.setChecked(self.settings.account_allowed(account, automation))
            box.toggled.connect(lambda on, automation=automation: set_pref("conta", {**self.settings.load_account(), automation: on}))
            grid.addWidget(box, row, 1, Qt.AlignCenter)
        row = len(self.settings.ACCOUNT) + 1
        line = QFrame()
        line.setFixedHeight(1)
        line.setStyleSheet(f"background:{LINE};")
        grid.addWidget(line, row, 0, 1, 2)
        grid.addWidget(QLabel(tr("Teto de boss coins por dia")), row + 1, 0, 1, 2)
        what = QLabel(tr("Amigáveis, acabar treinos e estádio. O bot não gasta mais do que isto num dia."))
        what.setWordWrap(True)
        what.setStyleSheet(f"color:{MUTED};")
        grid.addWidget(what, row + 2, 0, 1, 2)
        grid.addLayout(self._cap_controls(account), row + 3, 0, 1, 2)
        spent = QLabel(tr("Gasto hoje por este bot:") + f" {spent_today()}")
        spent.setStyleSheet(f"color:{MUTED};")
        grid.addWidget(spent, row + 4, 0, 1, 2)
        return card

    CAP_PRESETS = (0, 50, 100, 200, 500)  # the quick choices; the slider goes in between (0 = no ceiling)
    CAP_MAX = 500

    def _cap_controls(self, account: dict) -> QVBoxLayout:
        """The ceiling as quick choices (chips) and a slider for anything in between, the two kept together."""
        from PySide6.QtWidgets import QButtonGroup, QSlider

        box = QVBoxLayout()
        box.setSpacing(10)
        chips, row = {}, QHBoxLayout()
        row.setSpacing(8)
        group = QButtonGroup(self)
        group.setExclusive(False)
        for value in self.CAP_PRESETS:
            chip = QPushButton(tr("Sem teto") if value == 0 else str(value))
            chip.setCheckable(True)
            chip.setCursor(Qt.PointingHandCursor)
            chip.setStyleSheet(f"QPushButton {{ background:#1b1f45; border:1px solid #5a5d80; border-radius:12px; padding:5px 14px; color:{TEXT}; }}"
                               "QPushButton:hover { border-color:#8b8cf8; }"
                               "QPushButton:checked { background:#3fa66a; border-color:#3fa66a; color:#ffffff; font-weight:bold; }")
            chips[value] = chip
            group.addButton(chip)
            row.addWidget(chip)
        row.addStretch(1)
        box.addLayout(row)
        slider_row = QHBoxLayout()
        slider = QSlider(Qt.Horizontal)
        slider.setRange(0, self.CAP_MAX)
        slider.setSingleStep(10)
        slider.setPageStep(50)
        slider.setCursor(Qt.PointingHandCursor)
        slider.setStyleSheet("QSlider::groove:horizontal { height:6px; border-radius:3px; background:#2a2f5a; }"
                             "QSlider::sub-page:horizontal { height:6px; border-radius:3px; background:#3fa66a; }"
                             "QSlider::handle:horizontal { width:18px; height:18px; margin:-6px 0; border-radius:9px; background:#eef0ff; }"
                             "QSlider::handle:horizontal:hover { background:#b9baff; }")
        shown = QLabel()
        shown.setMinimumWidth(74)
        shown.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        slider_row.addWidget(slider, 1)
        slider_row.addWidget(shown)
        box.addLayout(slider_row)

        def show(value: int, save: bool = True) -> None:
            slider.blockSignals(True)
            slider.setValue(value)
            slider.blockSignals(False)
            for preset, chip in chips.items():
                chip.setChecked(preset == value)
            shown.setText(tr("sem teto") if value == 0 else f"{value} {tr('por dia')}")
            if save:
                set_pref("conta", {**self.settings.load_account(), self.settings.CAP: value})

        for preset, chip in chips.items():
            chip.clicked.connect(lambda _checked=False, preset=preset: show(preset))
        slider.valueChanged.connect(lambda value: show(round(value / 10) * 10))
        show(min(self.settings.spending_cap(account) or 0, self.CAP_MAX), save=False)
        return box

    def _refresh(self, key: str, active: bool) -> None:
        for box in self.columns[key]:
            box.setEnabled(active)
        name = next((c["name"] for c in self.clubs if c["key"] == key), key)
        self.heads[key].setText(f"<b>{escape_text(name)}</b>" + ("" if active else f"<br><span style='color:{MUTED}'>{tr('desativado')}</span>"))

    def _switch(self, key: str, automation: str | None, on: bool) -> None:
        saved = self.settings.load()
        if automation is None:
            set_pref("clubes", self.settings.with_club(saved, key, active=on))
            self._refresh(key, on)
            if hasattr(self.parent(), "refresh_off"):
                self.parent().refresh_off()
        else:
            set_pref("clubes", self.settings.with_club(saved, key, automation=automation, on=on))


class MainWindow(QMainWindow):
    """One window, three faces: the start screen (Abrir · Login · Sair), "loading" while the game is read, and the
    full board (it grows to it). Abrir starts the bot (owner, 2026-10-08); Iniciar/Parar/Login live in the menu
    "Bot" and in the tray icon."""

    GAP = 14  # board: between the clubs and the right column
    SIDE = 300 if MAC else 340  # board: the right column (boss coins, timeline)
    SIDE_CHECK = 250  # ms: how often the open column looks whether the mouse left it

    def __init__(self, app: QApplication):
        super().__init__()
        from osmbot.logs import machine

        self.app = app
        self.side_pinned = bool(get_pref("side_pinned", False))  # the right column: over the clubs, on a tab, unless pinned
        self.side_timer = QTimer(self)
        self.side_timer.setInterval(self.SIDE_CHECK)
        self.side_timer.timeout.connect(self._check_side)
        self.bridge = Bridge()
        self.bridge.board.connect(self.on_board)
        self.bridge.finished.connect(self.on_finished)
        self.bridge.read.connect(self.on_read)
        self.bridge.club.connect(self.on_club)
        self.bridge.login.connect(self.on_login)
        self.bridge.logo.connect(lambda _key: self.render())
        self.logos: dict[str, tuple[QPixmap, str] | None] = {}  # club key -> (logo, stripe colour); None while fetching
        self.payload: dict = {}
        self.worker: threading.Thread | None = None
        self.busy = ""  # "login" while the login runs
        self.reading = False  # the window reads the board on its own, bot working or not (D-027)
        self.club_reads: dict[str, float] = {}  # when each club was last read on its own (its card hovered)
        self.quitting = False
        self.stopping = False
        self.started_at: float | None = None
        self.message = ""
        self.logo = QIcon(str(logo_path()))
        self.setWindowTitle(f"OSMbot {__version__} — {machine()}")
        self.setWindowIcon(self.logo)
        self.pages = QStackedWidget()
        self.pages.addWidget(self._build_start())
        self.pages.addWidget(self._build_loading())
        self.pages.addWidget(self._build_board())
        self.setCentralWidget(self.pages)
        self._build_menu()
        self._build_tray()
        self.notices_window = NoticesWindow(self)
        self.clock = QTimer(self)
        self.clock.timeout.connect(self.render)
        self.clock.start(1000)
        self.auto_read_at = 0.0
        self.reader = QTimer(self)
        self.reader.timeout.connect(self.auto_read)
        self.reader.start(READ_EVERY * 1000)
        self.bridge.stop.connect(self.quit_app)
        self._listen_to_telegram()
        self.go(START)

    # ---- the three faces ------------------------------------------------------------------------------------
    def _build_start(self) -> QWidget:
        page = QWidget()
        layout = QHBoxLayout(page)
        layout.setContentsMargins(22, 22, 22, 18)
        layout.setSpacing(22)
        logo = QLabel()
        logo.setPixmap(self.logo.pixmap(128, 128))
        logo.setAlignment(Qt.AlignTop)
        layout.addWidget(logo)
        right = QVBoxLayout()
        right.setSpacing(6)
        title = QLabel("OSMbot")
        title.setFont(QFont(FONT, 16, QFont.Bold))
        right.addWidget(title)
        right.addWidget(coloured(f"Versão {__version__}", GREY))
        text = QLabel(tr("Trabalha por ti no Online Soccer Manager: treinos, vídeos, estádio, patrocinadores, amigável e "
                         "análise antes do jogo, médico e advogado, e avisa das vagas na lista de transferências."))
        text.setWordWrap(True)
        right.addSpacing(6)
        right.addWidget(text)
        right.addSpacing(8)
        self.session_label = QLabel()
        self.session_label.setWordWrap(True)
        right.addWidget(self.session_label)
        right.addStretch()
        buttons = QHBoxLayout()
        buttons.addStretch()
        self.login_button = QPushButton(tr("Login"))
        self.quit_button = QPushButton(tr("Sair"))
        self.open_button = QPushButton(tr("Abrir"))
        self.open_button.setIcon(self.style().standardIcon(QStyle.SP_MediaPlay))
        self.open_button.setDefault(True)
        for button, slot in ((self.login_button, self.do_login), (self.quit_button, self.quit_app), (self.open_button, self.open_board)):
            button.setMinimumWidth(88)
            button.clicked.connect(slot)
            buttons.addWidget(button)
        right.addLayout(buttons)
        layout.addLayout(right, 1)
        return page

    def _build_loading(self) -> QWidget:
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.addStretch()
        self.spinner = Spinner()
        layout.addWidget(self.spinner, 0, Qt.AlignHCenter)
        layout.addSpacing(12)
        self.loading_label = coloured("A carregar o jogo…", GREY)
        self.loading_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.loading_label)
        layout.addStretch()
        return page

    def _build_board(self) -> QWidget:
        """The board (D-030): on the stadium picture, the daily rewards and the bot's state on top; the clubs on the
        left (one per row, scrolling when 3 or 4 don't fit); the boss coins and the timeline on the right."""
        page = Backdrop()
        whole = QVBoxLayout(page)  # the top bar across the whole width: the boss coins start level with the first
        whole.setContentsMargins(14, 12, 14, 14)  # club (owner, 2026-10-10)
        whole.setSpacing(12)
        outer = QHBoxLayout()
        outer.setSpacing(self.GAP)

        main = QVBoxLayout()
        main.setSpacing(12)
        top = QFrame()
        top.setObjectName("card")
        bar = QHBoxLayout(top)
        bar.setContentsMargins(18, 9, 18, 9)
        bar.setSpacing(14)
        bar.addWidget(icon(PICTURES["calendar"], 34), 0, Qt.AlignVCenter)  # instead of the "DIÁRIAS" title, no hover (owner, 2026-10-15)
        self.daily = StepList(vertical=False, size=10, spacing=18)  # the same icons as the pre-match (owner, 2026-10-10)
        self.daily.setSizePolicy(QSizePolicy.Minimum, QSizePolicy.Preferred)  # never squeezed by the event beside it
        bar.addWidget(self.daily)
        bar.addSpacing(10)
        self.event_label = EventLabel()  # after the dailies, where there is room (owner, 2026-10-12)
        bar.addWidget(self.event_label)
        bar.addStretch(1)
        self.xp = XpBadge(self.show_xp)  # the manager's level and XP, beside the inventory (owner, 2026-12-09)
        bar.addWidget(self.xp)
        bar.addSpacing(14)
        self.inventory = InventoryBadge()  # on the right, by the bot's state (owner, 2026-10-12)
        bar.addWidget(self.inventory)
        bar.addSpacing(16)
        self.state_dot = text_label(10)
        self.state_text = text_label(10)
        bar.addWidget(self.state_dot)
        bar.addWidget(self.state_text)
        whole.addWidget(top)
        whole.addLayout(outer, 1)

        inner = QWidget()
        inner.setAttribute(Qt.WA_TranslucentBackground)
        self.clubs_column = QVBoxLayout(inner)
        self.clubs_column.setContentsMargins(0, 0, 0, 0)
        self.clubs_column.setSpacing(12)  # no stretch: the cards share the spare height and end level with the timeline
        self.clubs_scroll = scroll = QScrollArea()  # 3 or 4 clubs may not fit: the clubs scroll, the rest stays
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setWidget(inner)
        scroll.setStyleSheet("QScrollArea, QScrollArea > QWidget > QWidget { background: transparent; }")
        self.panels: list[ClubCard] = []
        main.addWidget(scroll, 1)
        outer.addLayout(main, 1)

        side = QVBoxLayout()
        side.setContentsMargins(0, 0, 0, 0)  # level with the clubs and the top bar
        side.setSpacing(14)
        coins = QFrame()
        coins.setObjectName("coins")
        self.coins_frame = coins
        across = QHBoxLayout(coins)  # the numbers on the left, the boss coin big on the right (owner, 2026-10-10)
        across.setContentsMargins(20, 14, 16, 14)
        box = QVBoxLayout()
        box.setSpacing(0)
        box.addWidget(column_title("BOSS COINS"))
        line = QHBoxLayout()
        line.setSpacing(8)
        self.coins = text_label(28, True, YELLOW)
        self.coins_jump = text_label(14, True, GREEN)
        line.addWidget(self.coins)
        line.addWidget(self.coins_jump, 0, Qt.AlignVCenter)
        line.addStretch()
        box.addLayout(line)
        self.coins_since = text_label(9)
        self.coins_since.setStyleSheet(f"color:{MUTED};")
        box.addWidget(self.coins_since)
        across.addLayout(box, 1)
        across.addWidget(icon(COIN_FILE, 64), 0, Qt.AlignVCenter)
        side.addWidget(coins)
        timeline = QFrame()
        timeline.setObjectName("card")
        column = QVBoxLayout(timeline)
        column.setContentsMargins(12, 12, 12, 12)
        column.addWidget(column_title("A SEGUIR"))
        self.timeline = Timeline()
        column.addWidget(self.timeline, 1)
        side.addWidget(timeline, 1)
        right = QWidget()
        right.setAttribute(Qt.WA_TranslucentBackground)
        right.setLayout(side)
        right.setFixedWidth(self.SIDE)
        self.board_page, self.board_row, self.side_panel = page, outer, right
        self.side_tab = SideTab(self._open_side)
        outer.addWidget(self.side_tab)
        outer.addWidget(right)
        self._place_side()
        return page

    # ---- the right column (owner, 2026-11-02) --------------------------------------------------------------------
    def _place_side(self) -> None:
        """Pinned: a column beside the clubs. Not pinned: the tab, and the column opens over the clubs without moving them."""
        right = self.side_panel
        self.side_timer.stop()
        right.setAttribute(Qt.WA_TranslucentBackground, self.side_pinned)
        right.setObjectName("sidePanel")
        right.setAttribute(Qt.WA_StyledBackground, not self.side_pinned)  # solid: the clubs must not show through
        right.setStyleSheet("" if self.side_pinned else "QWidget#sidePanel { background: #0c102c; border-radius: 14px; }")
        if self.side_pinned:
            self.board_row.addWidget(right)
            right.show()
        else:
            self.board_row.removeWidget(right)
            right.setParent(self.board_page)
            right.hide()
        self.side_tab.setVisible(not self.side_pinned)

    def _open_side(self) -> None:
        if self.side_pinned:
            return
        tab = self.side_tab
        corner = tab.mapTo(self.board_page, QPoint(tab.width(), 0))
        self.side_panel.setGeometry(corner.x() - self.SIDE, corner.y(), self.SIDE, tab.height())
        self.side_panel.raise_()
        self.side_panel.show()
        self.side_timer.start()

    def _check_side(self) -> None:
        for widget in (self.side_panel, self.side_tab):
            if widget.rect().contains(widget.mapFromGlobal(QCursor.pos())):
                return
        self.side_panel.hide()
        self.side_timer.stop()

    def _allow_maximize(self) -> None:
        """Windows: a window created at a fixed size (the start screen) never gets its maximize button, and Qt does not
        give it back with the limits lifted (seen on 0.15.0; tried on the real platform, 2026-11-02): ask Windows."""
        if sys.platform != "win32":
            return
        style_index, maximize_box = -16, 0x00010000
        frame_changed = 0x0001 | 0x0002 | 0x0004 | 0x0020  # SWP_NOSIZE, NOMOVE, NOZORDER, FRAMECHANGED
        user32, window = ctypes.windll.user32, int(self.winId())
        user32.SetWindowLongW(window, style_index, user32.GetWindowLongW(window, style_index) | maximize_box)
        user32.SetWindowPos(window, 0, 0, 0, 0, 0, frame_changed)

    def pin_side(self, pinned: bool) -> None:
        """Pinning grows the window by the column's width and unpinning shrinks it back, so the clubs keep their size
        (owner, 2026-11-13); a maximized window has nowhere to grow and the cards give way, as before."""
        width = self.width()
        self.side_pinned = pinned
        set_pref("side_pinned", pinned)
        self._place_side()
        self._fit_width()
        if self.isMaximized() or self.isFullScreen():
            return
        screen = self.screen().availableGeometry()
        wanted = width + (self.SIDE - SideTab.WIDTH) * (1 if pinned else -1)
        self.resize(max(min(wanted, screen.width()), self.minimumWidth()), self.height())
        if self.frameGeometry().right() > screen.right():  # it grew past the screen's edge: move it back in
            self.move(max(screen.left(), screen.right() - self.frameGeometry().width() + 1), self.y())

    def changeEvent(self, event) -> None:
        """The window stays as it was left, maximized or not."""
        super().changeEvent(event)
        if event.type() == QEvent.WindowStateChange and self.pages.currentIndex() == BOARD and not self.isMinimized():
            set_pref("maximized", self.isMaximized())

    def _build_menu(self) -> None:
        style = self.style()
        self.menuBar().setNativeMenuBar(False)  # in the window, as on Windows, not in the Mac's bar at the top of the screen
        self.menuBar().clear()
        self.start_action = QAction(style.standardIcon(QStyle.SP_MediaPlay), tr("Iniciar"), self, triggered=self.start_bot)
        self.stop_action = QAction(style.standardIcon(QStyle.SP_MediaStop), tr("Parar"), self, triggered=self.stop_bot)
        self.login_action = QAction(tr("Login"), self, triggered=self.do_login)
        self.notices_action = QAction(tr("Avisos e erros"), self, triggered=self.show_notices)
        self.reload_action = QAction(tr("Atualizar"), self, triggered=lambda: self.read_game(fresh=True))
        self.data_action = QAction(tr("Dados"), self, triggered=self.show_data)
        self.videos_log_action = QAction(tr("Vídeos"), self, triggered=self.show_videos)
        self.logs_action = QAction(tr("Pasta dos logs"), self, triggered=self.open_logs)
        self.failures_action = QAction(tr("Capturas das falhas"), self, triggered=self.open_failures)
        self.quit_action = QAction(tr("Sair"), self, triggered=self.quit_app)
        bot = self.menuBar().addMenu(tr("Bot"))
        for action in (self.start_action, self.stop_action, self.login_action):
            bot.addAction(action)
        bot.addSeparator()
        bot.addAction(self.quit_action)
        view = self.menuBar().addMenu(tr("Ver"))
        self.xp_action = QAction(tr("Experiência (XP)"), self, triggered=self.show_xp)  # owner, 2026-12-09
        for action in (self.reload_action, self.data_action, self.videos_log_action, self.xp_action):
            view.addAction(action)
        self.videos_action = QAction(tr("Vídeos na timeline"), self, checkable=True,  # owner, 2026-11-19
                                     checked=get_pref("timeline_videos", True) is not False,
                                     triggered=lambda on: (set_pref("timeline_videos", on), self.render()))
        view.addAction(self.videos_action)
        view.addSeparator()
        for action in (self.notices_action, self.logs_action, self.failures_action):
            view.addAction(action)
        self.settings_action = QAction(tr("Clubes e automações…"), self, triggered=self.show_settings)
        self.pin_action = QAction(tr("Fixar a coluna da direita"), self, checkable=True, checked=self.side_pinned,
                                  triggered=self.pin_side)
        settings_menu = self.menuBar().addMenu(tr("Definições"))
        settings_menu.addAction(self.settings_action)
        settings_menu.addAction(QAction(tr("Telegram…"), self, triggered=self.show_telegram))
        languages =settings_menu.addMenu("Idioma / Language")  # the same in both languages, so it is always found (D-031)
        self.language_actions = {}
        for code, name in LANGUAGES.items():
            action = QAction(name, self, checkable=True, triggered=lambda _checked=False, code=code: self.choose_language(code))
            action.setChecked(code == language())
            languages.addAction(action)
            self.language_actions[code] = action
        settings_menu.addAction(self.pin_action)
        settings_menu.addSeparator()
        settings_menu.addAction(QAction(tr("Sobre o OSMbot"), self, triggered=self.about))

    def _build_tray(self) -> None:
        self.tray_icons = {working: tray_icon(self.logo, working) for working in (True, False)}
        self.tray = QSystemTrayIcon(self.tray_icons[False], self)
        self._tray_menu()
        self.tray.activated.connect(lambda reason: self.show_window() if reason in (
            QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick) else None)
        self.tray.show()

    def _tray_menu(self) -> None:
        self.tray_menu = QMenu()
        self.tray_menu.addAction(QAction(tr("Abrir"), self, triggered=self.show_window))
        self.tray_toggle = QAction(tr("Iniciar"), self, triggered=self.toggle_bot)
        self.tray_menu.addAction(self.tray_toggle)
        self.tray_menu.addSeparator()
        self.tray_menu.addAction(self.quit_action)
        self.tray.setContextMenu(self.tray_menu)

    def choose_language(self, code: str) -> None:
        """Idioma / Language: remember the choice and show the window in it at once (D-031)."""
        set_language(code)
        page = self.pages.currentIndex()
        for index in reversed(range(self.pages.count())):
            widget = self.pages.widget(index)
            self.pages.removeWidget(widget)
            widget.deleteLater()
        self.panels = []
        for build in (self._build_start, self._build_loading, self._build_board):
            self.pages.addWidget(build())
        self._build_menu()
        self._tray_menu()
        self.notices_window.setWindowTitle(tr("OSMbot — Avisos e erros"))
        self.notices_window.table.setHorizontalHeaderLabels([tr(h) for h in ("Hora", "Tipo", "Mensagem")])
        self.notices_window.show_notices(self.payload.get("notices") or [], again=True)
        self.go(page)
        self.render()

    def go(self, page: int) -> None:
        """Show one face; the window takes that face's size (small for the start screen, big for the board)."""
        self.pages.setCurrentIndex(page)
        self.menuBar().setVisible(page == BOARD)
        if page == BOARD:
            self.setMinimumSize(1180, 600)
            self.setMaximumSize(16777215, 16777215)
            if self.width() < BOARD_SIZE.width():
                centre = self.frameGeometry().center()
                screen = (self.screen() or QApplication.primaryScreen()).availableGeometry()
                title = self.frameGeometry().height() - self.height()  # never taller or wider than the screen (the Mac's)
                self.resize(min(BOARD_SIZE.width(), screen.width()), min(BOARD_SIZE.height(), screen.height() - max(title, 28)))
                frame = self.frameGeometry()
                frame.moveCenter(centre)
                frame.moveLeft(max(screen.left(), min(frame.left(), screen.right() - frame.width())))  # all of it on the screen
                frame.moveTop(max(screen.top(), min(frame.top(), screen.bottom() - frame.height())))
                self.move(frame.topLeft())
            self._allow_maximize()
            if get_pref("maximized", True):  # big by default: not full screen (owner, 2026-11-02)
                self.setWindowState(self.windowState() | Qt.WindowMaximized)
        else:
            self.setWindowState(self.windowState() & ~Qt.WindowMaximized)
            self.setFixedSize(LAUNCHER_SIZE)
        self.refresh_state()

    # ---- state ----------------------------------------------------------------------------------------------
    def running(self) -> bool:
        return self.worker is not None and self.worker.is_alive()

    def _listen_to_telegram(self) -> None:
        """``/estado`` and ``/parar <PC>`` from the owner's Telegram (D-116). Reads only; a failed look is just tried again."""
        from osmbot.notify import commands

        def stop() -> None:
            try:
                from osmbot.game.loop import _log

                _log("Telegram: /parar recebido, a fechar")
            except Exception:
                pass
            self.bridge.stop.emit()  # from this thread to the window's

        def uptime() -> float | None:
            started = self.started_at
            return time.time() - started if started and self.running() else None

        commander = commands.default(commands.pc_name(), uptime, stop)

        def work() -> None:
            while True:
                time.sleep(commands.POLL_EVERY)
                try:
                    commander.poll_once()
                except Exception:
                    pass  # no connection or a bad answer: the next look tries again

        threading.Thread(target=work, name="osmbot-telegram-commands", daemon=True).start()

    def refresh_state(self) -> None:
        from osmbot.game.browser import STATE_FILE

        working = self.running()
        idle = not working and not self.busy
        has_session = STATE_FILE.exists()
        self.start_action.setEnabled(idle and not self.quitting)
        self.stop_action.setEnabled(working and not self.quitting and not self.stopping)
        self.login_action.setEnabled(idle)
        self.reload_action.setEnabled(has_session and not self.reading and not self.busy)
        self.open_button.setEnabled(idle and has_session)
        self.login_button.setEnabled(idle)
        self.tray_toggle.setText(tr("Parar" if working else "Iniciar"))
        self.tray_toggle.setEnabled((working and not self.stopping) or (idle and has_session))
        self.tray.setIcon(self.tray_icons[working])
        if self.busy == "login":
            session, colour = "Login: entra no jogo no Firefox e FECHA essa janela.", BLUE
        elif self.message and self.pages.currentIndex() == START:
            session, colour = self.message, RED
        elif has_session:
            session, colour = "● Sessão iniciada", GREEN
        else:
            session, colour = "● Sem sessão: carrega em Login primeiro.", YELLOW
        self.session_label.setText(tr(session))
        paint(self.session_label, colour)
        if working:
            since = datetime.fromtimestamp(self.started_at).strftime("%H:%M") if self.started_at else "?"
            text = "A parar…" if self.stopping else f"A trabalhar desde {since}"
        elif self.busy or self.reading:
            text = "A ler o jogo…"
        else:
            text = "Parado"
        self.state_dot.setText("●")
        paint(self.state_dot, GREEN if working else GREY)
        if self.message and self.pages.currentIndex() == BOARD:  # a problem: said in red where the state is
            self.state_text.setText(tr(self.message))
            paint(self.state_text, RED)
        else:
            self.state_text.setText(tr(text))
            self.state_text.setStyleSheet(f"color:{MUTED};")
        self.tray.setToolTip(f"OSMbot · {tr(text)}")
        count = len(self.payload.get("notices") or [])
        self.notices_action.setText(tr(f"Avisos e erros ({count})" if count else "Avisos e erros"))

    # ---- the bot --------------------------------------------------------------------------------------------
    def open_board(self) -> None:
        """Abrir: show "loading", start the bot, and grow to the board when the game has been read."""
        if self.running() or self.busy:
            return
        self.message = ""
        self.loading_label.setText(tr("A carregar o jogo…"))
        self.go(LOADING)
        self.start_bot()

    def start_bot(self) -> None:
        if self.running() or self.busy:
            return
        from osmbot.game.loop import _log, run_active

        self.stopping = False
        self.started_at = time.time()
        self.message = ""

        def work() -> None:
            reason = ""
            try:
                run_active(False, board=self.bridge.board.emit)
            except SystemExit as stop:
                reason = stop.code if isinstance(stop.code, str) else ("Parou: ver o registo" if stop.code else "")
            except BaseException as error:  # never die silently: say it in the window and in the log
                reason = f"Parou: erro ({error})"
                where = traceback.extract_tb(error.__traceback__)[-1]
                try:
                    _log(f"{reason} em {Path(where.filename).name}:{where.lineno}")
                except Exception:
                    pass
            self.bridge.finished.emit(reason)

        self.worker = threading.Thread(target=work, name="osmbot-loop", daemon=True)
        self.worker.start()
        self.refresh_state()

    def stop_bot(self) -> None:
        if not self.running():
            return
        from osmbot.game.loop import request_stop

        request_stop()
        self.stopping = True
        self.refresh_state()

    def toggle_bot(self) -> None:
        if self.running():
            self.stop_bot()
        elif self.pages.currentIndex() == START:
            self.show_window()
            self.open_board()
        else:
            self.start_bot()

    def on_board(self, payload: dict) -> None:
        self.payload = {**payload, "snapshot": newest(payload.get("snapshot"), self.payload.get("snapshot"))}
        if payload.get("snapshot") and self.pages.currentIndex() == LOADING:
            self.go(BOARD)
        self.render()

    def on_finished(self, reason: str) -> None:
        self.stopping = False
        self.started_at = None
        self.message = reason
        self.worker = None
        if self.quitting:
            self.app.quit()
            return
        if self.pages.currentIndex() == LOADING:  # it stopped before the game could be read: back to the start
            self.go(START)
            self.show_window()
        self.refresh_state()
        self.render()

    # ---- reading the game (any time), and the login -------------------------------------------------------------
    def auto_read(self) -> None:
        """Every READ_EVERY seconds the board is read again, even while the bot is busy (a video, say);
        with the window hidden (tray) or minimised, every READ_HIDDEN_EVERY seconds."""
        if self.pages.currentIndex() != BOARD:
            return
        hidden = not self.isVisible() or self.isMinimized()
        if hidden and time.time() - self.auto_read_at < READ_HIDDEN_EVERY - 5:
            return
        self.auto_read_at = time.time()
        self.read_game()

    def read_game(self, fresh: bool = False) -> None:
        """Ver → Atualizar (and every 3 min): read the game now, GETs only, beside the bot and never waiting for it.
        ``fresh`` (the menu): forget the slow reads kept for a while (squad values, fixtures) and read them again."""
        from osmbot.game.browser import STATE_FILE

        if self.reading or self.busy or not STATE_FILE.exists():
            return
        if fresh:
            from osmbot.game.clubinfo import forget

            forget()
        self.reading = True
        self.refresh_state()

        def work() -> None:
            from osmbot.game.client import OsmClient
            from osmbot.game.dashboard import collect

            try:
                self.bridge.read.emit({"snapshot": collect(OsmClient())})
            except BaseException as error:  # where it broke, in the window and in the log, to find it next time
                where = traceback.extract_tb(error.__traceback__)[-1] if error.__traceback__ else None
                place = f" em {Path(where.filename).name}:{where.lineno}" if where else ""
                self.bridge.read.emit({"error": f"{READ_ERROR} ({error}){place}"})
                try:
                    from osmbot.game.loop import _log

                    _log(f"{READ_ERROR} ({error}){place}")
                except Exception:
                    pass

        threading.Thread(target=work, name="osmbot-read", daemon=True).start()

    def read_club(self, name: str) -> None:
        """One club read again, GETs only, when its pre-match steps or transfer-list line are hovered (owner,
        2026-11-09: "corrijo no jogo e demora muito a atualizar"): at most once every ``CLUB_READ_GAP`` seconds a club,
        never during a full reading or the login."""
        from osmbot.game.browser import STATE_FILE

        now = time.time()
        if self.reading or self.busy or not STATE_FILE.exists() or now - self.club_reads.get(name, 0) < CLUB_READ_GAP:
            return
        self.club_reads[name] = now

        def work() -> None:
            from osmbot.game.client import OsmClient
            from osmbot.game.dashboard import collect

            try:
                self.bridge.club.emit(collect(OsmClient(), only=name))
            except BaseException:
                self.bridge.club.emit({})  # the next full reading puts it right

        threading.Thread(target=work, name="osmbot-read-club", daemon=True).start()

    def on_club(self, result: dict) -> None:
        from osmbot.gui.view import merge_club

        snapshot = self.payload.get("snapshot")
        for club in result.get("clubs") or []:
            snapshot = merge_club(snapshot, club)
        if snapshot is not self.payload.get("snapshot"):
            self.payload = {**self.payload, "snapshot": snapshot}
            self.render()

    def on_read(self, result: dict) -> None:
        self.reading = False
        if "snapshot" in result:
            before = {c["name"] for c in (self.payload.get("snapshot") or {}).get("clubs") or []}
            new = [c["name"] for c in result["snapshot"].get("clubs") or [] if c["name"] not in before]
            if before and new and self.running():  # a club the bot has not handled has no timer to wake it (owner, 2026-10-19)
                from osmbot.game.loop import request_pass

                request_pass(f"Clube novo ({', '.join(new)})")
            if mission_ready(result["snapshot"]) and self.running():  # finished by hand: no timer wakes the bot for it
                from osmbot.game.loop import request_pass

                request_pass("Missão por reclamar")
            self.payload = {**self.payload, "snapshot": newest(result["snapshot"], self.payload.get("snapshot"))}
            if not self.running():
                self.payload["status"] = "PARADO"
            if self.message.startswith(READ_ERROR):
                self.message = ""
        else:
            self.message = result["error"]
        self.refresh_state()
        self.render()

    def do_login(self) -> None:
        if self.running() or self.busy:
            return
        from osmbot.game.browser import open_login_session

        self.busy = "login"
        self.message = ""
        self.refresh_state()

        def work() -> None:
            try:
                open_login_session()
                self.bridge.login.emit("")
            except BaseException as error:
                self.bridge.login.emit(f"Login: erro ({error})")

        threading.Thread(target=work, name="osmbot-login", daemon=True).start()

    def on_login(self, error: str) -> None:
        self.busy = ""
        self.message = error
        self.refresh_state()
        if not error and self.pages.currentIndex() == BOARD:
            self.read_game()

    # ---- drawing --------------------------------------------------------------------------------------------
    def render(self) -> None:
        now = time.time()
        notices = self.payload.get("notices") or []
        self.notices_window.show_notices(notices)
        self.refresh_state()
        if self.pages.currentIndex() != BOARD:
            return
        running = self.running()
        from osmbot import settings
        from osmbot.game import wallet

        view = board_view(self.payload.get("snapshot"), self.payload.get("stats") if running else None, now,
                          self.payload.get("doing") if running else None, self.payload.get("history") if running else None,
                          language(), settings.load(), settings.load_account(), get_pref("timeline_videos", True) is not False,
                          wallet.since((self.payload.get("stats") or {}).get("start")) if running else None,
                          self.xp_lines())
        if not view:
            return
        self._show_clubs(view["clubs"])
        account = view["account"]
        self.coins.setText(account["coins"])
        self.coins_jump.setText(account["jump"])
        self.coins_jump.setStyleSheet(f"color:{COLOURS[account['jump_colour']]};")  # red when the wallet went down
        self.coins_frame.setToolTip(tip_html([(icon_, tr(text), colour) for icon_, text, colour in account["jump_tip"]],
                                             tr("Desde que o bot foi ligado")) if account["jump_tip"] else "")
        self.coins_since.setText(tr(account["since"]))
        self.daily.show_steps([(kind, tr(text), colour, tip) for kind, text, colour, tip in view["daily"]])  # tip: rows
        self.event_label.show_calendar(view["event"])
        self.inventory.show_inventory(view["inventory"])
        self.xp.show_xp(view["xp"])
        if running:
            doing = view["timeline"]["now"] or "a trabalhar…"
        else:
            doing = "Parado · Bot → Iniciar para voltar a trabalhar"
        logos = [self._logo(club) for club in view["clubs"]]
        colours = [soft(colour or ACCENT) for _, colour in logos]  # timers: half faded
        self.timeline.set(view["timeline"], colours, doing, [pixmap for pixmap, _ in logos])

    def _show_clubs(self, clubs: list[dict]) -> None:
        if len(self.panels) != len(clubs):
            for panel in self.panels:
                panel.deleteLater()
            self.panels = [ClubCard() for _ in clubs]
            for index, panel in enumerate(self.panels):
                panel.hovered = self.read_club
                self.clubs_column.addWidget(panel, 1)  # one per row (D-030)
        from osmbot import settings

        switches = settings.load()
        for panel, club in zip(self.panels, clubs):
            panel.set_off(bool(club.get("key")) and not settings.active(switches, club["key"]))
            panel.set_logo(*self._logo(club))  # first: the timers take the club's colour
            panel.show_club(club)
        QTimer.singleShot(0, self._fit_width)  # once the cards are laid out

    def refresh_off(self) -> None:
        """The cards of clubs the client turned off go grey (or back), at once when a switch is clicked."""
        from osmbot import settings

        switches = settings.load()
        for panel in self.panels:
            if panel.key:
                panel.set_off(not settings.active(switches, panel.key))

    def _fit_width(self) -> None:
        """Never narrower than a card (with room for the scroll bar): the window can't be made so narrow that the
        cards' right side is cut off (owner, 2026-10-10). A window already narrower grows to it."""
        widest = max((panel.minimumSizeHint().width() for panel in self.panels), default=0)
        need = widest + self.clubs_scroll.verticalScrollBar().sizeHint().width()
        self.clubs_scroll.setMinimumWidth(need)
        margin = self.clubs_scroll.mapTo(self, QPoint(0, 0)).x()  # the same on the right of the boss coins
        side = self.SIDE if self.side_pinned else SideTab.WIDTH
        self.setMinimumWidth(margin + need + self.GAP + side + margin)

    def _logo(self, club: dict) -> tuple[QPixmap | None, str | None]:
        """The club's logo and colour (match stripe, timeline dot); fetched in the background the first time (then kept on disk)."""
        key, url = club["logo_key"], club.get("logo")
        if key in self.logos:
            return self.logos[key] or (None, None)
        self.logos[key] = None
        target = LOGOS / f"{key}.png"
        if not target.exists() and url:
            def work() -> None:
                if fetch_logo(key, url):
                    self.logos.pop(key, None)
                    self.bridge.logo.emit(key)

            threading.Thread(target=work, name="osmbot-logo", daemon=True).start()
            return None, None
        if target.exists():
            image = QImage(str(target))
            self.logos[key] = (QPixmap.fromImage(image), logo_colour(image))
            return self.logos[key]
        return None, None

    # ---- window, tray, quitting -----------------------------------------------------------------------------
    def show_data(self) -> None:
        """Ver → Dados (owner, 2026-11-06): the logged matches, read again each time the window opens."""
        from osmbot.gui.data_window import DataWindow

        old = getattr(self, "data_window", None)
        if old is not None and old.isVisible():
            old.raise_()
            old.activateWindow()
            return
        if old is not None:
            old.deleteLater()
        QApplication.setOverrideCursor(Qt.WaitCursor)
        try:
            self.data_window = DataWindow(self)
        finally:
            QApplication.restoreOverrideCursor()
        self.data_window.show()
        dark_title_bar(self.data_window)

    def xp_lines(self) -> list[dict]:
        """The XP log (``logs/*/xp``) for the top bar's hover, read again at most once a minute."""
        from osmbot.game import xplog

        at, lines = getattr(self, "_xp_lines", (0.0, []))
        if time.time() - at > 60:
            try:
                lines = xplog.read_lines()
            except Exception:
                lines = []
            self._xp_lines = (time.time(), lines)
        return lines

    def show_xp(self) -> None:
        """Ver → Experiência (owner, 2026-12-09): the whole XP history, read again each time the window opens."""
        from osmbot.gui.xp_window import XpWindow

        old = getattr(self, "xp_window", None)
        if old is not None:
            old.deleteLater()
        snapshot = self.payload.get("snapshot") or {}
        self.xp_window = XpWindow(snapshot.get("xp"), self)
        self.xp_window.show()
        dark_title_bar(self.xp_window)

    def show_videos(self) -> None:
        """Ver → Vídeos (owner, 2026-11-19): the videos tried each day, read again each time the window opens."""
        from osmbot.gui.videos_window import VideosWindow

        old = getattr(self, "videos_window", None)
        if old is not None:
            old.deleteLater()
        self.videos_window = VideosWindow(self)
        self.videos_window.show()
        dark_title_bar(self.videos_window)

    def show_notices(self) -> None:
        self.notices_window.show()
        self.notices_window.raise_()
        self.notices_window.activateWindow()
        dark_title_bar(self.notices_window)

    def show_window(self) -> None:
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, event) -> None:
        if self.quitting or not self.running():
            event.accept()  # nothing working: the X closes the program
            self.quitting = True
            self.tray.hide()
            self.app.quit()
            return
        event.ignore()  # the bot works: the X only hides the window; the tray icon brings it back
        self.hide()

    def quit_app(self) -> None:
        self.quitting = True
        if self.running():
            self.stop_bot()  # on_finished quits once the loop has stopped and written its summary
            self.refresh_state()
            self.hide()
            QTimer.singleShot(150_000, self.app.quit)  # a video in the middle can take ~90 s; never hang forever
        else:
            self.tray.hide()
            self.app.quit()

    def open_logs(self) -> None:
        from osmbot.logs import machine, repo_folder

        repo = repo_folder()
        folder = repo / "logs" / machine() if repo else Path.home() / ".osmbot"
        folder.mkdir(parents=True, exist_ok=True)
        show_folder(folder)

    def open_failures(self) -> None:
        folder = Path.home() / ".osmbot" / "failures"
        folder.mkdir(parents=True, exist_ok=True)
        show_folder(folder)

    def show_settings(self) -> None:
        """Definições → Clubes e automações (owner, 2026-11-13, D-104). Each click is kept at once in the config; the
        bot reads it at the start of its next pass, asked for as soon as the window closes when something changed (owner,
        2026-11-24: friendlies turned on waited ~40 min while the timeline already said "já")."""
        from osmbot import settings

        clubs = [{"name": c["name"], "key": c["key"], "logo": c.get("logo"), "logo_key": c.get("logo_key") or c["name"]}
                 for c in (self.payload.get("snapshot") or {}).get("clubs") or [] if c.get("key")]
        before = (settings.load(), settings.load_account())
        SettingsDialog(self, clubs).exec()
        if (settings.load(), settings.load_account()) != before:
            self.render()  # the timeline follows the switches at once
            if self.running():
                from osmbot.game.loop import request_pass

                request_pass("Definições mudadas")


    def show_telegram(self) -> None:
        """Definições → Telegram (owner, 2026-11-18, D-110): the same steps for the owner and for any user."""
        from osmbot.gui.telegram_dialog import TelegramDialog

        TelegramDialog(self).exec()

    def about(self) -> None:
        if language() == "en":
            QMessageBox.about(self, tr("Sobre o OSMbot"),
                              f"<b>OSMbot {__version__}</b><br>Works for you in Online Soccer Manager: collects and starts the "
                              "trainings, watches the videos, upgrades the stadium, signs sponsors, does the friendly and the analysis "
                              "before the match, handles the doctor and the lawyer and tells you about free transfer-list slots."
                              "<br><br>Independent project, not linked to Gamebasics.")
            return
        QMessageBox.about(self, "Sobre o OSMbot",
                          f"<b>OSMbot {__version__}</b><br>Trabalha por ti no Online Soccer Manager: recolhe e põe a treinar, "
                          "vê os vídeos, sobe o estádio, assina patrocinadores, faz o amigável e a análise antes do jogo, trata do médico "
                          "e do advogado e avisa das vagas na lista de transferências."
                          "<br><br>Projeto independente, sem ligação à Gamebasics.")


def run_gui() -> None:
    """``osmbot`` with no command (and OSMbot.exe): the window. One window per PC user at a time."""
    app = QApplication.instance() or QApplication(sys.argv[:1])
    app.setApplicationName("OSMbot")
    app.setQuitOnLastWindowClosed(False)  # the X hides the window while the bot works; the tray keeps it alive
    app.setStyle(QuickTips("Fusion"))
    app.setPalette(dark_palette())
    load_font()
    app.setFont(QFont(FONT, 9))
    app.setStyleSheet(STYLE)
    (Path.home() / ".osmbot").mkdir(parents=True, exist_ok=True)
    load_language()
    lock = QLockFile(str(Path.home() / ".osmbot" / "window.lock"))
    if not lock.tryLock(100):
        QMessageBox.information(None, "OSMbot", tr("O OSMbot já está aberto (vê o ícone junto ao relógio)."))
        return
    window = MainWindow(app)
    window.winId()
    dark_title_bar(window)
    window.show()
    hide_own_console()
    app.exec()
    lock.unlock()
