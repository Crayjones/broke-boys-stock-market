"""Shared IBM i (5250) style building blocks.

IBMScreen      - header, body, message line, ===> command line, function keys,
                 plus a 5250-style free cursor: click or arrow anywhere, but you
                 can only type in input fields ("Cursor in protected area").
WorkWithScreen - "Work with ..." subfile with a real Opt input field on every row
EntryScreen    - "Type choices, press Enter." data entry form
"""

from datetime import datetime
from typing import Callable, Dict, Iterable, List, NamedTuple, Optional, Tuple

from textual import events
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical
from textual.screen import Screen
from rich.style import Style
from rich.text import Text
from textual.widgets import Input, Label, Static

from frontend.queries import format_table, leader

SYSTEM_NAME = "BROKEBOYS"
PROTECTED = "Cursor in protected area of display."
AT_MAIN_MENU = "Already at the main menu. Type 90 or SIGNOFF to exit."
ARROWS = {"up": (0, -1), "down": (0, 1), "left": (-1, 0), "right": (1, 0)}


class IBMHeader(Horizontal):
    def __init__(self, screen_id: str, title: str):
        super().__init__(id="header")
        self.screen_id = screen_id
        self.title = title

    def compose(self) -> ComposeResult:
        yield Static(self.screen_id, classes="hl")
        yield Static(self.title, classes="htitle")
        yield Static("", classes="hr", id="clock")

    def on_mount(self) -> None:
        self.tick()
        self.set_interval(1, self.tick)

    def tick(self) -> None:
        now = datetime.now().strftime("%m/%d/%y  %H:%M:%S")
        self.query_one("#clock", Static).update("{}\n{}".format(SYSTEM_NAME, now))


class FieldInput(Input):
    """An input-capable field, underlined across its full width like a 5250 field."""

    UNDERLINE = Style(underline=True)
    ALLOW_SELECT = False  # no mouse/double-click text highlighting

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("compact", True)
        kwargs.setdefault("select_on_focus", False)  # entering a field doesn't highlight it
        super().__init__(*args, **kwargs)
        self.cursor_blink = False
        self.focus_column = 0  # where the cursor lands when the field gains focus

    def on_focus(self) -> None:
        self.move_to(self.focus_column)
        self.focus_column = 0

    def last_column(self) -> int:
        """The rightmost position the cursor may sit on in this field."""
        last = max(0, self.content_region.width - 1)
        if self.max_length:
            last = min(last, self.max_length - 1)
        return last

    def move_to(self, column: int) -> None:
        """Put the cursor at any column of the field, even past the text.

        Like a 5250 field, the empty part is still typeable: the gap up to the
        cursor is filled with blanks (values are stripped when read).
        """
        column = max(0, min(column, self.last_column()))
        if column > len(self.value):
            self.value = self.value.ljust(column)
        self.cursor_position = column

    def on_click(self, event) -> None:
        offset = event.get_content_offset(self)
        if offset is not None:
            self.move_to(offset.x + self.scroll_offset.x)

    def action_cursor_right(self, select: bool = False) -> None:
        if not select and len(self.value) <= self.cursor_position < self.last_column():
            self.move_to(self.cursor_position + 1)
        else:
            super().action_cursor_right(select)

    def insert_text_at_cursor(self, text: str) -> None:
        # 5250 typing overwrites the character under the cursor.
        start = self.cursor_position
        if start < len(self.value):
            self.replace(text, start, min(start + len(text), len(self.value)))
        else:
            super().insert_text_at_cursor(text)

    def render_line(self, y):
        return super().render_line(y).apply_style(self.UNDERLINE)


class Body(Vertical):
    """The screen's working area; tells its screen when its size changes."""

    def on_resize(self) -> None:
        self.screen.body_resized()


class FreeCursor(Static):
    """The block cursor shown when the cursor sits outside any input field."""


class IBMScreen(Screen):
    """Base for every screen. Subclasses override compose_body() and hooks."""

    SCREEN_ID = "BBSM00"
    SCREEN_TITLE = ""
    FKEYS = "F3=Main menu   F5=Refresh   F12=Cancel"
    COMMAND_PROMPT = ""
    FULL_SCREEN = False  # True: fill the terminal instead of the fixed 24x80 / 27x132 display

    BINDINGS = [
        Binding("f3", "main_menu", "Main menu", show=False, priority=True),
        Binding("f5", "refresh_screen", "Refresh", show=False, priority=True),
        Binding("f6", "create", "Create", show=False, priority=True),
        Binding("f12,escape", "cancel", "Cancel", show=False, priority=True),
    ]

    def __init__(self):
        super().__init__()
        self.free_pos: Optional[Tuple[int, int]] = None
        self.display_size: Optional[Tuple[int, int]] = None

    @property
    def broker(self):
        return self.app.broker

    # --- layout ---------------------------------------------------------
    def compose(self) -> ComposeResult:
        # Everything lives in a fixed rows x columns "display", like a 5250 session.
        with Vertical(id="display"):
            yield IBMHeader(self.SCREEN_ID, self.SCREEN_TITLE)
            with Body(id="body"):
                yield from self.compose_body()
            if self.COMMAND_PROMPT:
                yield Static(self.COMMAND_PROMPT, classes="prompt")
            with Horizontal(id="cmdline"):
                yield Label("===>")
                yield FieldInput(id="command")
            yield Static(self.FKEYS, id="fkeys")
            yield Static("", id="message")
        yield FreeCursor(" ", id="freecursor")

    def compose_body(self) -> ComposeResult:
        yield from ()

    def on_mount(self) -> None:
        self.apply_display()
        self.refresh_data()
        self.set_initial_focus()

    def on_screen_resume(self) -> None:
        # Coming back from a child screen: data (or display size) may have changed.
        if self.is_mounted:
            self.apply_display()
            self.refresh_data()

    # --- terminal sizing and column layout -------------------------------
    @property
    def wide(self) -> bool:
        return self.app.wide

    def apply_display(self) -> None:
        target = tuple(self.app.size) if self.FULL_SCREEN else self.app.display_size
        if self.display_size != target:
            first = self.display_size is None
            self.display_size = columns, rows = target
            display = self.query_one("#display")
            display.styles.width = columns
            display.styles.height = rows
            self.hide_free_cursor()
            if not first:
                self.display_changed()
        self.check_terminal_size()

    def display_changed(self) -> None:
        """The display size switched; subclasses re-layout here."""

    def body_resized(self) -> None:
        """The body area got a new size (after layout); subclasses refit here."""

    def check_terminal_size(self) -> None:
        if self.FULL_SCREEN:
            return
        columns, rows = self.app.display_size
        width, height = self.app.size
        if width < columns or height < rows:
            self.error("Terminal is {}x{} but this display is {}x{}. Enlarge the window.".format(
                width, height, columns, rows))

    def on_resize(self) -> None:
        if self.FULL_SCREEN and self.is_mounted:
            self.apply_display()
        else:
            self.check_terminal_size()

    def set_initial_focus(self) -> None:
        self.query_one("#command", Input).focus()

    # --- hooks for subclasses -------------------------------------------
    def refresh_data(self) -> None:
        """Reload everything shown from the backend."""

    def handle_input(self, text: str) -> bool:
        """Screen-specific command line input (e.g. menu numbers). True if handled."""
        return False

    def enter_pressed(self) -> None:
        """Enter with an empty command line: process the screen's fields."""

    # --- messages and commands ------------------------------------------
    def message(self, text: str, error: bool = False) -> None:
        msg = self.query_one("#message", Static)
        msg.update(text)
        msg.set_class(error, "error")

    def error(self, text: str) -> None:
        self.message(text, error=True)

    def run_command(self, text: str) -> None:
        """Run a CL-style command (WRKCLI, DSPPF PFL(P001) ...) from this screen."""
        problem = self.app.command_processor.execute(text, origin=self)
        if problem:
            self.error(problem)

    def submit_screen(self) -> None:
        """Enter, wherever the cursor is: like 5250, the whole screen is sent."""
        self.message("")
        command = self.query_one("#command", Input)
        text = command.value.strip()
        if text:
            command.value = ""
            if not self.handle_input(text):
                self.run_command(text)
        else:
            self.enter_pressed()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        event.stop()
        self.submit_screen()

    # --- 5250 cursor --------------------------------------------------------
    def place_cursor(self, x: int, y: int) -> None:
        """Put the cursor at a screen cell: into a field if there is one, else protected."""
        area = self.query_one("#display").region
        x = area.x + (x - area.x) % area.width
        y = area.y + (y - area.y) % area.height
        try:
            widget, _ = self.get_widget_at(x, y)
        except Exception:
            widget = None
        if isinstance(widget, Input) and not widget.disabled:
            column = max(0, x - widget.content_region.x + widget.scroll_offset.x)
            if isinstance(widget, FieldInput):
                widget.focus_column = column
                widget.focus()
                widget.move_to(column)
            else:
                widget.focus()
                widget.cursor_position = min(column, len(widget.value))
            return
        self.set_focus(None)
        self.show_free_cursor(x, y)

    def show_free_cursor(self, x: int, y: int) -> None:
        cursor = self.query_one(FreeCursor)
        char = " "
        try:
            # Read the character underneath so the block cursor shows it reversed.
            if self.free_pos != (x, y):
                strip = self._compositor.render_strips()[y]
                char = strip.crop(x, x + 1).text or " "
            else:
                char = str(cursor.render()) or " "
        except Exception:
            pass
        cursor.update(char)
        cursor.styles.offset = (x, y)
        cursor.display = True
        self.free_pos = (x, y)

    def hide_free_cursor(self) -> None:
        self.free_pos = None
        self.query_one(FreeCursor).display = False

    def cursor_cell(self) -> Optional[Tuple[int, int]]:
        """Where the cursor is on screen, whether in a field or not."""
        if self.free_pos:
            return self.free_pos
        focused = self.focused
        if isinstance(focused, Input):
            region = focused.content_region
            return (region.x + focused.cursor_position - focused.scroll_offset.x, region.y)
        return None

    def on_descendant_focus(self, event: events.DescendantFocus) -> None:
        if self.free_pos:
            self.hide_free_cursor()

    def on_click(self, event: events.Click) -> None:
        try:
            widget, _ = self.get_widget_at(event.screen_x, event.screen_y)
        except Exception:
            widget = None
        inside = self.query_one("#display").region.contains(event.screen_x, event.screen_y)
        if inside and not isinstance(widget, Input):  # inputs place their own cursor
            self.place_cursor(event.screen_x, event.screen_y)

    def on_key(self, event: events.Key) -> None:
        cell = self.cursor_cell()
        if cell is None:
            return
        if event.key in ARROWS and (self.free_pos or event.key in ("up", "down")):
            # Inputs handle left/right themselves; up/down and the free cursor roam the screen.
            event.stop()
            dx, dy = ARROWS[event.key]
            self.place_cursor(cell[0] + dx, cell[1] + dy)
        elif self.free_pos and event.key == "enter":
            event.stop()
            self.submit_screen()
        elif self.free_pos and (event.is_printable or event.key in ("backspace", "delete")):
            event.stop()
            self.error(PROTECTED)

    # --- function keys ----------------------------------------------------
    def action_refresh_screen(self) -> None:
        self.refresh_data()
        self.message("Screen refreshed.")

    def action_create(self) -> None:
        self.error("F6 is not available on this screen.")

    def action_main_menu(self) -> None:
        """F3: back to the main menu from anywhere (it never closes the app)."""
        if len(self.app.screen_stack) > 2:
            self.app.go_main()
        else:
            self.message(AT_MAIN_MENU)

    def action_cancel(self) -> None:
        if len(self.app.screen_stack) > 2:
            self.app.pop_screen()
        else:
            self.message(AT_MAIN_MENU)


class WorkWithScreen(IBMScreen):
    """A 5250 subfile: every row has its own Opt input field.

    Type an option next to one or more rows and press Enter. Options run in
    list order; when you return (F12) from one, the next one runs.
    """

    OPTIONS: Dict[str, str] = {}
    COLUMNS: List[Tuple[str, str]] = []  # (key, label)
    WIDE_COLUMNS: frozenset = frozenset()  # additional columns on a wide terminal
    MAX_ROWS = 27  # row slots: enough for the tallest display (27x132)
    EMPTY_TEXT = "(No records to display)"

    BINDINGS = [
        Binding("pagedown", "page(1)", "Page down", show=False, priority=True),
        Binding("pageup", "page(-1)", "Page up", show=False, priority=True),
    ]

    def __init__(self):
        super().__init__()
        self.rows: List[Tuple[str, tuple]] = []
        self.pending: Dict[str, str] = {}  # row key -> option typed
        self.queue: List[Tuple[str, str]] = []  # options still to run after Enter
        self.page_keys: List[str] = []
        self.page = 0
        self.page_size = 10  # refitted to the screen once laid out

    @staticmethod
    def make_row(index):
        return Horizontal(
            FieldInput(id="opt-{}".format(index), classes="opt",
                       max_length=2, restrict=r"[0-9 ]*"),
            Static("", classes="sfl-text"),
            classes="sfl-row", id="row-{}".format(index),
        )

    def compose_body(self) -> ComposeResult:
        yield from self.compose_top()
        if self.OPTIONS:
            yield Static("Type options, press Enter.", classes="instructions")
            legend = "   ".join("{}={}".format(k, v) for k, v in self.OPTIONS.items())
            yield Static("  " + legend, classes="legend")
        with Vertical(id="subfile"):
            yield Static("", id="sfl-header")
            for i in range(self.MAX_ROWS):
                yield self.make_row(i)
        yield Static("", id="more", classes="more")

    def compose_top(self) -> ComposeResult:
        """Extra widgets above the list (detail fields, filters ...)."""
        yield from ()

    def set_initial_focus(self) -> None:
        if self.OPTIONS and self.page_keys:
            self.query_one("#opt-0", Input).focus()
        else:
            super().set_initial_focus()

    # --- data -------------------------------------------------------------
    def load_rows(self) -> Iterable[Tuple[str, tuple]]:
        """Return (row key, cells) for every record. Cells exclude Opt."""
        return []

    def refresh_data(self) -> None:
        self.rows = list(self.load_rows())
        self.pending.clear()
        last_page = max(0, (len(self.rows) - 1) // self.page_size)
        self.page = min(self.page, last_page)
        self.render_page()
        self.call_after_refresh(self.fit_page)

    def refresh_with_message(self, text: str) -> None:
        """Reload the list (e.g. after a delete) and show what happened."""
        self.refresh_data()
        self.message(text)

    def display_changed(self) -> None:
        self.save_page_options()
        pending = self.pending.copy()
        self.refresh_data()
        self.pending = pending
        self.render_page()

    def body_resized(self) -> None:
        self.fit_page()

    def fit_page(self) -> None:
        """Show as many subfile rows as fit between the column headings and 'More...'."""
        if not self.is_attached or not self.query("#sfl-header"):
            return  # this screen was closed before a scheduled refit ran
        heading = self.query_one("#sfl-header").region
        if not heading.height:
            return
        body_bottom = self.query_one("#body").content_region.bottom
        rows = max(1, min(self.MAX_ROWS, body_bottom - heading.bottom - 1))
        if rows != self.page_size:
            self.save_page_options()
            first = self.page * self.page_size  # keep the top record on screen
            self.page_size = rows
            self.page = first // rows
        self.render_page()

    def table(self):
        """Lay out the visible columns, tightening the spacing if 2 blanks won't fit."""
        keep = [i for i, (key, _) in enumerate(self.COLUMNS)
                if self.wide or key not in self.WIDE_COLUMNS]
        columns = [self.COLUMNS[i] for i in keep]
        rows = [[cells[i] for i in keep] for _, cells in self.rows]
        room = self.query_one("#subfile").content_region.width - 4  # minus the Opt column
        header, lines = format_table(columns, rows)
        if room > 0 and header.cell_len > room:
            header, lines = format_table(columns, rows, gap=1, max_width=room)
        return header, lines

    def render_page(self) -> None:
        header, lines = self.table()
        self.query_one("#sfl-header", Static).update(Text("Opt ") + header)
        start = self.page * self.page_size
        self.page_keys = [key for key, _ in self.rows[start:start + self.page_size]]
        for i in range(self.MAX_ROWS):
            row = self.query_one("#row-{}".format(i))
            opt = self.query_one("#opt-{}".format(i), Input)
            if i < len(self.page_keys):
                row.display = True
                opt.disabled = not self.OPTIONS
                opt.value = self.pending.get(self.page_keys[i], "")
                row.query_one(".sfl-text", Static).update(lines[start + i])
            else:
                row.display = False
                opt.value = ""
                row.query_one(".sfl-text", Static).update("")
        more = self.query_one("#more", Static)
        if not self.rows:
            more.update(self.EMPTY_TEXT)
        elif start + self.page_size < len(self.rows):
            more.update("More...")
        else:
            more.update("Bottom")

    def save_page_options(self) -> None:
        for i, key in enumerate(self.page_keys):
            value = self.query_one("#opt-{}".format(i), Input).value.strip()
            if value:
                self.pending[key] = value
            else:
                self.pending.pop(key, None)

    def action_page(self, direction: int) -> None:
        new_page = self.page + direction
        if new_page < 0 or new_page * self.page_size >= max(1, len(self.rows)):
            self.message("Already at {} of list.".format("top" if direction < 0 else "bottom"))
            return
        self.save_page_options()
        self.page = new_page
        self.render_page()
        if self.page_keys and self.OPTIONS:
            self.query_one("#opt-0", Input).focus()

    def current_key(self) -> Optional[str]:
        """The record on the cursor's row (in its Opt field or anywhere on the line)."""
        cell = self.cursor_cell()
        if cell is None:
            return None
        for i, key in enumerate(self.page_keys):
            if self.query_one("#row-{}".format(i)).region.y == cell[1]:
                return key
        return None

    # --- options ----------------------------------------------------------
    def enter_pressed(self) -> None:
        self.save_page_options()
        if not self.pending:
            self.refresh_data()
            return
        order = [key for key, _ in self.rows]
        todo = sorted(self.pending.items(), key=lambda kv: order.index(kv[0]))
        for key, opt in todo:
            if opt not in self.OPTIONS:
                self.error("Option {} not valid on this screen.".format(opt))
                if key in self.page_keys:
                    self.query_one("#opt-{}".format(self.page_keys.index(key)), Input).focus()
                return
        self.pending.clear()
        self.render_page()
        self.queue = todo
        self.run_queue()

    def run_queue(self) -> None:
        while self.queue:
            key, opt = self.queue.pop(0)
            depth = len(self.app.screen_stack)
            self.run_option(opt, key)
            if len(self.app.screen_stack) != depth:
                return  # a screen opened; the rest run when we come back

    def on_screen_resume(self) -> None:
        super().on_screen_resume()
        if self.queue:
            self.run_queue()

    def run_option(self, option: str, key: str) -> None:
        raise NotImplementedError


class ConfirmScreen(IBMScreen):
    """IBM i style 'Confirm' display: Enter confirms, F12 returns unchanged."""

    FKEYS = "F12=Cancel"

    def __init__(self, screen_id: str, title: str, lines):
        self.SCREEN_ID = screen_id
        self.SCREEN_TITLE = title
        self.lines = lines
        super().__init__()

    def compose_body(self) -> ComposeResult:
        yield Static("Press Enter to confirm your choice. Press F12=Cancel to return "
                     "and change your choice.", classes="instructions")
        yield Static("\n".join(self.lines), classes="details")

    def enter_pressed(self) -> None:
        self.dismiss(True)


class Field(NamedTuple):
    key: str
    label: str
    value: str = ""
    hint: str = ""
    readonly: bool = False


class EntryScreen(IBMScreen):
    """Generic 'Type choices, press Enter.' form.

    ``submit`` receives {field key: value} and returns a completion message,
    or raises an exception whose text is shown on the message line.
    The screen dismisses with the completion message on success.
    """

    FKEYS = "F3=Main menu   F12=Cancel"

    def __init__(self, screen_id: str, title: str, fields: List[Field],
                 submit: Callable[[Dict[str, str]], str]):
        self.SCREEN_ID = screen_id
        self.SCREEN_TITLE = title
        self.fields = fields
        self.submit = submit
        super().__init__()

    def compose_body(self) -> ComposeResult:
        yield Static("Type choices, press Enter.", classes="instructions")
        yield Static("")
        for f in self.fields:
            with Horizontal(classes="fieldrow"):
                yield Label(leader(f.label), classes="label")
                if f.readonly:
                    yield Static(f.value, classes="value")
                else:
                    yield FieldInput(f.value, id="field-" + f.key)
                yield Static("  " + f.hint, classes="hint")

    def set_initial_focus(self) -> None:
        inputs = self.query(".fieldrow Input")
        (inputs.first() if inputs else self.query_one("#command")).focus()

    def values(self) -> Dict[str, str]:
        result = {}
        for f in self.fields:
            if f.readonly:
                result[f.key] = f.value
            else:
                result[f.key] = self.query_one("#field-" + f.key, Input).value.strip()
        return result

    def enter_pressed(self) -> None:
        try:
            done = self.submit(self.values())
        except Exception as exc:  # backend validation errors go to the message line
            self.error(str(exc))
            return
        self.dismiss(done)

    def action_refresh_screen(self) -> None:
        for f in self.fields:
            if not f.readonly:
                self.query_one("#field-" + f.key, Input).value = f.value
        self.message("Fields reset.")
