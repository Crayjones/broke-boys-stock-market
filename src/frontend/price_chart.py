"""Read-only price line chart for the green screen.

A thin braille line over a green area that fades toward the baseline, a subtle
grid, a dashed previous-close line, prices down the right-hand side and session
labels underneath. It plots exactly the values it is given: no smoothing and no
extra points, so what you see is the backend's data.
"""

from math import ceil, floor, log10
from typing import Dict, List, Optional, Sequence, Tuple

from rich.segment import Segment
from rich.style import Style
from textual.strip import Strip
from textual.widget import Widget

LINE = "#4ce64c"
DOWN = "#ff5f5f"  # same red the stock list uses for a loss
BACKGROUND = "#000000"
GRID = "#16241a"
GRID_ON_FILL = "#24432a"
AXIS = "#3a5a3f"
REFERENCE = "#8c8c8c"
LABEL = "#c8c8c8"
MUTED = "#7a7a7a"
FILL_TOP = (22, 80, 30)  # fill colour just under the highest prices
FILL_BOTTOM = (2, 10, 4)  # ...fading to almost black at the baseline

# Braille cells are 2 dots wide and 4 dots tall; these are the bit for each dot.
BRAILLE_BITS = {(0, 0): 0x01, (0, 1): 0x02, (0, 2): 0x04, (1, 0): 0x08,
                (1, 1): 0x10, (1, 2): 0x20, (0, 3): 0x40, (1, 3): 0x80}


def price_ticks(low: float, high: float, count: int) -> List[float]:
    """Round-number price levels between low and high (about `count` of them)."""
    raw_step = (high - low) / max(1, count)
    magnitude = 10 ** floor(log10(raw_step))
    step = next(m * magnitude for m in (1, 2, 2.5, 5, 10) if m * magnitude >= raw_step)
    first = ceil(low / step) * step
    ticks = []
    value = first
    while value <= high + step * 1e-9:
        ticks.append(round(value, 10))
        value += step
    return ticks


def _rgb(color: str) -> Tuple[int, int, int]:
    return int(color[1:3], 16), int(color[3:5], 16), int(color[5:7], 16)


def _blend(top: Tuple[int, int, int], bottom: Tuple[int, int, int], t: float) -> str:
    return "#{:02x}{:02x}{:02x}".format(*(round(a + (b - a) * t) for a, b in zip(top, bottom)))


class PriceChart(Widget, can_focus=False):
    """Line chart of a list of prices with labelled points."""

    ALLOW_SELECT = False
    DEFAULT_CSS = "PriceChart { height: 1fr; min-height: 5; background: #000000; }"

    def __init__(self, *, id: Optional[str] = None, classes: Optional[str] = None):
        super().__init__(id=id, classes=classes)
        self.prices: List[float] = []
        self.labels: List[str] = []
        self.reference: Optional[float] = None
        self.empty_message = "No price history available"
        self._lines: List[Strip] = []
        self._drawn_size = None
        self._styles: Dict[Tuple[str, str, bool], Style] = {}

    def set_data(self, prices: Sequence[float], labels: Sequence[str],
                 reference: Optional[float] = None) -> None:
        """Plot `prices` (oldest first), one label per price, optional dashed reference."""
        self.prices = [float(p) for p in prices]
        self.labels = list(labels)
        self.reference = float(reference) if reference is not None else None
        self._draw()
        self.refresh()

    def render_line(self, y: int) -> Strip:
        if self._drawn_size != self.size:  # first paint, or the widget was resized
            self._draw()
        if 0 <= y < len(self._lines):
            return self._lines[y]
        return Strip.blank(self.size.width, self._style(BACKGROUND, BACKGROUND))

    # --- drawing --------------------------------------------------------------
    def _style(self, fg: str, bg: str, bold: bool = False) -> Style:
        key = (fg, bg, bold)
        if key not in self._styles:
            self._styles[key] = Style(color=fg, bgcolor=bg, bold=bold)
        return self._styles[key]

    def _draw(self) -> None:
        self._drawn_size = self.size
        width, height = self.size
        cells = [[(" ", BACKGROUND, BACKGROUND, False)] * width for _ in range(height)]
        if width and height:
            if not self.prices:
                self._text(cells, height // 2, max(0, (width - len(self.empty_message)) // 2),
                           self.empty_message, MUTED)
            else:
                self._draw_chart(cells, width, height)
        self._lines = [self._to_strip(row) for row in cells]

    def _to_strip(self, row) -> Strip:
        segments, run, current = [], "", None
        for char, fg, bg, bold in row:
            if (fg, bg, bold) != current and run:
                segments.append(Segment(run, self._style(*current)))
                run = ""
            current = (fg, bg, bold)
            run += char
        if run:
            segments.append(Segment(run, self._style(*current)))
        return Strip(segments)

    @staticmethod
    def _text(cells, y, x, text, fg, bg=BACKGROUND, bold=False):
        for i, char in enumerate(text):
            if 0 <= y < len(cells) and 0 <= x + i < len(cells[y]):
                cells[y][x + i] = (char, fg, bg, bold)

    def _draw_chart(self, cells, width: int, height: int) -> None:
        prices, last = self.prices, self.prices[-1]
        values = prices + ([self.reference] if self.reference is not None else [])
        low, high = min(values), max(values)
        pad = max((high - low) * 0.12, abs(high) * 0.002, 0.01)
        low, high = low - pad, high + pad

        chart_h = height - 2  # axis line + labels underneath
        ticks = price_ticks(low, high, max(2, min(6, chart_h // 3)))
        tick_labels = ["{:,.2f}".format(t) for t in ticks]
        last_tag = " {:,.2f} ".format(last)
        chart_w = width - max([len(last_tag)] + [len(t) + 2 for t in tick_labels]) - 1
        if chart_w < 12 or chart_h < 3:
            self._text(cells, height // 2, 0, "Window too small for the chart", MUTED)
            return

        dots_w, dots_h = chart_w * 2, chart_h * 4

        def dot_y(price: float) -> float:
            return (high - price) / (high - low) * (dots_h - 1)

        # Points sit inside a small inset so first/last labels have room.
        inset = min(6, dots_w // 6)
        n = len(prices)
        xs = ([dots_w / 2] if n == 1 else
              [inset + i * (dots_w - 1 - 2 * inset) / (n - 1) for i in range(n)])
        ys = [dot_y(p) for p in prices]

        def curve_at(x: float) -> Optional[float]:
            """The line's dot-row at dot-column x (None outside the data)."""
            if x < xs[0] or x > xs[-1]:
                return None
            if n == 1:
                return ys[0]
            for i in range(1, n):
                if x <= xs[i]:
                    t = (x - xs[i - 1]) / (xs[i] - xs[i - 1]) if xs[i] != xs[i - 1] else 0
                    return ys[i - 1] + (ys[i] - ys[i - 1]) * t
            return ys[-1]

        # 1. The price line as braille dots, two dots thick so it reads as solid.
        dots = set()
        for i in range(1, n):
            self._line_dots(dots, xs[i - 1], ys[i - 1], xs[i], ys[i])
        if n == 1:
            dots.add((round(xs[0]), round(ys[0])))
        dots |= {(x, y + 1) for x, y in dots if y + 1 < dots_h}
        braille: Dict[Tuple[int, int], int] = {}
        line_cells = set()
        column_top: Dict[int, int] = {}  # highest line dot in each cell column
        for x, y in dots:
            cx, cy = x // 2, y // 4
            if 0 <= cx < chart_w and 0 <= cy < chart_h:
                braille[(cx, cy)] = braille.get((cx, cy), 0) | BRAILLE_BITS[(x % 2, y % 4)]
                line_cells.add((cx, cy))
                column_top[cx] = min(column_top.get(cx, dots_h), y)

        # 2. Background: faded green under the line, black above it. Cells the
        #    line runs through get a half-strength fill: fonts centre braille dots
        #    vertically, so full fill there pokes above the line and none leaves
        #    notches; half reads as a soft glow under the line.
        fill = [_blend(FILL_TOP, FILL_BOTTOM, (row / max(1, chart_h - 1)) ** 0.8)
                for row in range(chart_h)]
        glow = [_blend(FILL_TOP, FILL_BOTTOM, (row / max(1, chart_h - 1)) ** 0.8)
                for row in range(chart_h)]
        glow = [_blend(_rgb(color), _rgb(BACKGROUND), 0.55) for color in glow]
        backgrounds = [[BACKGROUND] * chart_w for _ in range(chart_h)]
        for cx in range(chart_w):
            top = column_top.get(cx)
            if top is None:
                if curve_at(cx * 2 + 1) is None:
                    continue
                top = curve_at(cx * 2 + 1)
            for cy in range(chart_h):
                if (cx, cy) in line_cells:
                    backgrounds[cy][cx] = glow[cy]
                elif cy * 4 > top:
                    backgrounds[cy][cx] = fill[cy]

        # 3. Grid: horizontal at price ticks, vertical at labelled points.
        tick_rows = {}
        for value, label in zip(ticks, tick_labels):
            row = int(dot_y(value) // 4)
            if 0 <= row < chart_h:
                tick_rows[row] = label
        label_points = self._label_points(n, chart_w)
        point_cols = {min(chart_w - 1, int(xs[i] // 2)) for i in label_points}
        reference_row = (int(dot_y(self.reference) // 4)
                         if self.reference is not None else None)
        for cy in range(chart_h):
            for cx in range(chart_w):
                bg = backgrounds[cy][cx]
                grid_fg = GRID if bg == BACKGROUND else GRID_ON_FILL
                across, down = cy in tick_rows, cx in point_cols
                char = "┼" if across and down else "─" if across else "│" if down else " "
                fg = grid_fg
                if cy == reference_row:
                    char, fg = "╌", REFERENCE
                cells[cy][cx] = (char, fg, bg, False)

        # 4. Draw the line over the grid.
        for (cx, cy), bits in braille.items():
            cells[cy][cx] = (chr(0x2800 + bits), LINE, backgrounds[cy][cx], False)

        # 5. A marker on each real data point when they are few enough to tell apart.
        if n <= chart_w // 8:
            for i in range(n):
                cx, cy = min(chart_w - 1, int(xs[i] // 2)), min(chart_h - 1, int(ys[i] // 4))
                cells[cy][cx] = ("●", LINE, backgrounds[cy][cx], i == n - 1)

        # 6. Prices on the right, with the latest price tagged in green, or in
        #    red when it is below the previous close.
        last_row = min(chart_h - 1, int(dot_y(last) // 4))
        for row, label in tick_rows.items():
            if abs(row - last_row) > 0:
                self._text(cells, row, chart_w + 2, label, LABEL, bold=True)
        tag_color = LINE
        if self.reference is not None and last < self.reference:
            tag_color = DOWN
        self._text(cells, last_row, chart_w + 1, last_tag, BACKGROUND, tag_color, bold=True)

        # 7. Axis line and point labels underneath.
        for cx in range(chart_w):
            cells[chart_h][cx] = ("┴" if cx in point_cols else "─", AXIS, BACKGROUND, False)
        taken_until = -1
        for i in label_points:
            label = self.labels[i] if i < len(self.labels) else ""
            col = int(xs[i] // 2)
            start = max(0, min(chart_w - len(label), col - len(label) // 2))
            if start <= taken_until:
                continue
            self._text(cells, chart_h + 1, start, label, LABEL)
            taken_until = start + len(label)

    def _label_points(self, n: int, chart_w: int) -> List[int]:
        """Which points get a label: all if they fit, else evenly spaced ending at the latest."""
        widest = max([len(label) for label in self.labels] + [1]) + 2
        room = max(1, chart_w // widest)
        step = max(1, ceil(n / room))
        return sorted({i for i in range(n - 1, -1, -step)})

    @staticmethod
    def _line_dots(dots, x0, y0, x1, y1) -> None:
        x0, y0, x1, y1 = round(x0), round(y0), round(x1), round(y1)
        dx, dy = abs(x1 - x0), -abs(y1 - y0)
        sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1)
        err = dx + dy
        while True:
            dots.add((x0, y0))
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy
