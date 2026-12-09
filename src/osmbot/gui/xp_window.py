"""Ver → Experiência (owner, 2026-12-09): the manager's XP, all of it. Reads only ``logs/*/xp`` (the matches,
``game/xplog.read_lines``) and ``logs/*/xp/epocas.json`` (the seasons, ``game/xplog.read_seasons``); never talks to
the game. The sums are ``osmbot.analysis.xp`` (pure, tested).

Four tabs: the rating in time (a line through the matches logged, with the levels as dashed lines; crosshair and
value on hover), every match, how much each result is worth, and
every season."""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QHBoxLayout, QTabWidget, QToolTip, QVBoxLayout, QWidget

from osmbot.analysis import xp as study
from osmbot.gui import window as w
from osmbot.gui.data_window import STYLE, TABLE_STYLE, label
from osmbot.gui.view import GREEN, GREY, RED
from osmbot.i18n import tr

GRID = "rgba(139, 140, 248, 40)"


class RatingChart(QWidget):
    """The account's rating in time: one 2 px line, the levels' starts as dashed lines named on the right, dates
    under it; the mouse shows a crosshair and the point's date, rating and change."""
    LEFT, RIGHT, TOP, BOTTOM = 76, 76, 22, 34

    def __init__(self):
        super().__init__()
        self.setMouseTracking(True)
        self.setMinimumHeight(320)
        self.points: list[tuple[float, int]] = []
        self.tiers: list[dict] = []
        self.hover: int | None = None
        self.daily = False  # dates as day/month (matches) or month/year (seasons)

    def set_points(self, points: list[tuple[float, int]], tiers: list[dict], daily: bool) -> None:
        self.points, self.tiers, self.daily, self.hover = points, tiers or [], daily, None
        self.update()

    def _area(self) -> QRectF:
        return QRectF(self.LEFT, self.TOP, self.width() - self.LEFT - self.RIGHT, self.height() - self.TOP - self.BOTTOM)

    def _ranges(self) -> tuple[float, float, float, float]:
        times = [t for t, _ in self.points]
        values = [v for _, v in self.points]
        low, high = min(values), max(values)
        pad = max((high - low) * 0.08, 500)
        return min(times), max(times) if max(times) > min(times) else min(times) + 1, low - pad, high + pad

    def _xy(self, t: float, v: int) -> QPointF:
        area = self._area()
        t0, t1, v0, v1 = self._ranges()
        return QPointF(area.left() + (t - t0) / (t1 - t0) * area.width(), area.bottom() - (v - v0) / (v1 - v0) * area.height())

    def paintEvent(self, _event) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setFont(QFont(w.FONT, 8))
        painter.setPen(QPen(QColor(139, 140, 248, 55), 1))  # a card under it, as Ver → Dados (the stadium shows through)
        painter.setBrush(QColor(16, 20, 54, 232))
        painter.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 12, 12)
        area = self._area()
        if len(self.points) < 2:
            painter.setPen(QColor(w.MUTED))
            painter.drawText(area, Qt.AlignCenter, tr("Ainda há poucos pontos para um gráfico"))
            painter.end()
            return
        t0, t1, v0, v1 = self._ranges()
        # recessive grid: 4 values on the left
        for i in range(5):
            v = v0 + (v1 - v0) * i / 4
            y = self._xy(t0, v).y()
            painter.setPen(QPen(QColor(GRID), 1))
            painter.drawLine(QPointF(area.left(), y), QPointF(area.right(), y))
            painter.setPen(QColor(w.MUTED))
            painter.drawText(QRectF(0, y - 8, self.LEFT - 10, 16), Qt.AlignRight | Qt.AlignVCenter, study.n(round(v)))
        # the levels: where each one starts, if inside the chart
        named = None  # the last level named: a level too close to it is drawn but not named
        for row in sorted(self.tiers, key=lambda r: r.get("startRange", 0), reverse=True):
            start = row.get("startRange", 0)
            if v0 < start < v1:
                y = self._xy(t0, start).y()
                painter.setPen(QPen(QColor(w.ACCENT_LIGHT), 1, Qt.DashLine))
                painter.drawLine(QPointF(area.left(), y), QPointF(area.right(), y))
                if named is not None and y - named < 14:
                    continue
                named = y
                painter.setPen(QColor(w.ACCENT_LIGHT))
                painter.drawText(QRectF(area.right() + 8, y - 8, self.RIGHT - 8, 16), Qt.AlignLeft | Qt.AlignVCenter,
                                 tr(f"Nível {row.get('level')}"))
        # dates: 5 under the chart
        painter.setPen(QColor(w.MUTED))
        for i in range(5):
            t = t0 + (t1 - t0) * i / 4
            x = self._xy(t, v0).x()
            text = f"{datetime.fromtimestamp(t):%d/%m}" if self.daily else f"{datetime.fromtimestamp(t):%m/%Y}"
            painter.drawText(QRectF(x - 40, area.bottom() + 6, 80, 16), Qt.AlignHCenter | Qt.AlignTop, text)
        # the line
        path = QPainterPath(self._xy(*self.points[0]))
        for t, v in self.points[1:]:
            path.lineTo(self._xy(t, v))
        painter.setPen(QPen(QColor(w.ACCENT), 2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        painter.setBrush(Qt.NoBrush)
        painter.drawPath(path)
        # the crosshair
        if self.hover is not None:
            point = self._xy(*self.points[self.hover])
            painter.setPen(QPen(QColor(w.MUTED), 1, Qt.DotLine))
            painter.drawLine(QPointF(point.x(), area.top()), QPointF(point.x(), area.bottom()))
            painter.setPen(QPen(QColor(w.BACKGROUND), 2))
            painter.setBrush(QColor(w.ACCENT))
            painter.drawEllipse(point, 5, 5)
        painter.end()

    def mouseMoveEvent(self, event) -> None:
        if len(self.points) < 2:
            return
        x = event.position().x()
        nearest = min(range(len(self.points)), key=lambda i: abs(self._xy(*self.points[i]).x() - x))
        if nearest != self.hover:
            self.hover = nearest
            self.update()
            t, v = self.points[nearest]
            before = self.points[nearest - 1][1] if nearest else None
            when = f"{datetime.fromtimestamp(t):%d/%m/%Y %H:%M}" if self.daily else f"{datetime.fromtimestamp(t):%d/%m/%Y}"
            text = f"{when}\n{study.n(v)}" + (f"  ({study.signed(v - before)})" if before is not None else "")
            QToolTip.showText(event.globalPosition().toPoint(), text, self)

    def leaveEvent(self, _event) -> None:
        self.hover = None
        QToolTip.hideText()
        self.update()


class XpWindow(QWidget):
    """Ver → Experiência: the level on top, then the four tabs."""

    def __init__(self, xp: dict | None, parent: QWidget | None = None):
        super().__init__(parent, Qt.Window)
        from osmbot.game import xplog

        self.setWindowTitle(tr("OSMbot — Experiência"))
        self.setStyleSheet(STYLE)
        self.resize(1100, 680)
        self.lines = xplog.read_lines()
        self.seasons = xplog.read_seasons()
        self.tiers = (xp or {}).get("tiers") or []
        self.running = (xp or {}).get("running")
        rating = self.rating = (xp or {}).get("rating")
        if rating is None and self.lines:
            rating = self.lines[-1].get("rating")

        back = w.Backdrop()
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(back)
        whole = QVBoxLayout(back)
        whole.setContentsMargins(16, 14, 16, 14)
        whole.setSpacing(10)

        head = QHBoxLayout()
        level = study.tier(rating, self.tiers)
        if level:
            head.addWidget(w.icon(w.tier_file(level["level"]), 40), 0, Qt.AlignVCenter)
        head.addWidget(label(self.headline(rating, level), 12, True), 1)
        whole.addLayout(head)

        tabs = QTabWidget()
        tabs.addTab(self.chart_tab(), tr("Gráfico"))
        tabs.addTab(self.matches_tab(), tr("Jogos"))
        tabs.addTab(self.averages_tab(), tr("Médias"))
        tabs.addTab(self.seasons_tab(), tr("Épocas"))
        whole.addWidget(tabs, 1)

    def headline(self, rating: int | None, level: dict | None) -> str:
        if rating is None:
            return tr("Ainda não li a experiência da conta")
        text = f"{tr('Nível')} {level['level']} · {study.n(rating)}" if level else study.n(rating)
        if level and not level["top"]:
            text += " · " + tr(f"faltam {study.n(level['left'])} para o nível {level['level'] + 1}")
        return text + " · " + tr(f"{len(self.lines)} jogos registados")

    # ---- tabs ----------------------------------------------------------------------------------------------
    def chart_tab(self) -> QWidget:
        page = QWidget()
        column = QVBoxLayout(page)
        column.setContentsMargins(0, 8, 0, 0)
        self.chart = RatingChart()
        column.addWidget(self.chart, 1)
        self.chart.set_points(study.points(self.lines), self.tiers, daily=True)
        return page

    def matches_tab(self) -> QWidget:
        rows = study.table_rows(self.lines)
        table = w.make_table(["Data", "Clube", "Comp.", "Jorn.", "Adversário", "Golos", "R", "Adversário era", "±", "Total", "Bónus"],
                             [118, 150, 50, 46, 160, 50, 28, 120, 60, 76, 260])
        table.setStyleSheet(TABLE_STYLE)
        table.setRowCount(len(rows))
        colours = {"V": GREEN, "E": GREY, "D": RED}
        for i, r in enumerate(rows):
            value = r["variacao"]
            cells = (r["data"], r["clube"], r["comp"], str(r["jornada"] or ""), r["adversario"], r["golos"], r["resultado"],
                     r["rival"], study.signed(value), study.n(r["total"]), r["bonus"])
            for c, text in enumerate(cells):
                colour = (colours.get(r["resultado"]) if c == 6 else
                          (GREEN if (value or 0) > 0 else RED if (value or 0) < 0 else GREY) if c == 8 else None)
                w.set_cell(table, i, c, text, colour)
        return self._page(table, "" if rows else "Ainda não há jogos registados (logs/<PC>/xp/)")

    def averages_tab(self) -> QWidget:
        rows = study.averages(self.lines)
        table = w.make_table(["Resultado", "Contra", "Média", "Mínimo", "Máximo", "Jogos"], [110, 90, 90, 90, 90, 70])
        table.setStyleSheet(TABLE_STYLE)
        table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            for c, text in enumerate((r["resultado"], r["rival"], study.signed(r["media"]), study.signed(r["min"]),
                                      study.signed(r["max"]), str(r["jogos"]))):
                w.set_cell(table, i, c, text, (GREEN if r["positivo"] else RED) if c == 2 else None)
        note = ("Quanto vale cada jogo (os bónus da jornada, sem os de fim de época), por resultado e adversário. "
                "Nos Jogos e no hover os de fim de época contam.")
        return self._page(table, note)

    def seasons_tab(self) -> QWidget:
        rows = study.season_rows(self.seasons, self.lines, self.rating, self.running)
        table = w.make_table(["Fim", "Clube", "Liga", "Posição", "Objetivo", "Taça", "Pontos", "Total", "Conta no fim"],
                             [90, 170, 250, 70, 70, 150, 80, 90, 100])
        table.setStyleSheet(TABLE_STYLE)
        table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            for c, text in enumerate((r["data"], r["clube"], r["liga"], f"{r['posicao']}.º" if r["posicao"] else "",
                                      f"{r['objetivo']}.º" if r["objetivo"] else "", r["taca"], study.signed(r["pontos"]),
                                      study.n(r["total"]) if r["total"] is not None else "",
                                      study.n(r["conta"]) if r["conta"] is not None else "")):
                colour = None
                if r["extra"]:
                    colour = (GREEN if (r["pontos"] or 0) > 0 else RED) if c == 6 else GREY if c < 6 else None
                elif c == 3:
                    colour = GREEN if r["cumpriu"] else RED
                elif c == 5 and r["taca_ganha"]:
                    colour = GREEN
                elif c == 6:
                    colour = GREEN if (r["pontos"] or 0) > 0 else RED if (r["pontos"] or 0) < 0 else GREY
                w.set_cell(table, i, c, text, colour)
        note = ("Pontos = o que a época deu ao todo, já com as derrotas descontadas e o bónus de fim de época (Armário de troféus). "
                "Total = a conta depois dela; fecha com a experiência de hoje somando as ligas a decorrer e o que se perdeu fora do "
                "histórico. Conta no fim = o valor lido nesse dia (só desde 17/10/2026)."
                if rows else "As épocas aparecem depois da próxima jornada com o bot a trabalhar (logs/<PC>/xp/epocas.json).")
        return self._page(table, note)

    @staticmethod
    def _page(table, note: str) -> QWidget:
        page = QWidget()
        column = QVBoxLayout(page)
        column.setContentsMargins(0, 8, 0, 0)
        if note:
            column.addWidget(label(tr(note), 9, colour=w.MUTED))
        column.addWidget(table, 1)
        return page
