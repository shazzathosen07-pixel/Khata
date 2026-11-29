"""Khata • a personal notebook. Start with python3 main.py (Python 3.10+)."""
import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
from dataclasses import replace
from datetime import date, datetime, timedelta
from calendar import Calendar
import sys

from data import (ACCENTS, BUILTIN, EDUCATION, LABELS, LIFE, OPTIONS, PRESETS, WORK,
                  Store, search_foods)
from models import (FoodEntry, Goal, ScheduledItem, ValidationError, calorie_total,
                    check_date, energy, expense_totals, make_item, number, workout_streak)


PAPER = "#FBFAF7"
SIDE = "#F1F0EA"
CARD = "#FFFFFF"
INK = "#252A25"
MUTED = "#5D675F"
LINE = "#D9DDD5"
WASH = "#EAF0E8"
RED = "#943F37"
FACE = "TkDefaultFont"
SERIF = "Georgia"
PAGES = ("Home", "Education", "Daily Life", "Work", "Customize")
ABOUT = {"Education": "Assignments, examinations and study notes",
         "Daily Life": "Goals, expenses, workouts and meals",
         "Work": "Tasks, shifts and tutoring sessions",
         "Customize": "Your name, colours and preferences"}
# A small embedded PNG keeps the original brush lettering portable.
WORDMARK = (
    "iVBORw0KGgoAAAANSUhEUgAAASwAAABkCAMAAAAL3/3yAAADAFBMVEUiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEi"
    "JiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEi"
    "JiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEi"
    "JiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEi"
    "JiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEi"
    "JiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEi"
    "JiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEi"
    "JiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEi"
    "JiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEi"
    "JiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEi"
    "JiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiEiJiHfkX41AAABAHRSTlMAAQID"
    "BAUGBwgJCgsMDQ4PEBESExQVFhcYGRobHB0eHyAhIiMkJSYnKCkqKywtLi8wMTIzNDU2Nzg5Ojs8PT4/QEFCQ0RFRkdISUpLTE1O"
    "T1BRUlNUVVZXWFlaW1xdXl9gYWJjZGVmZ2hpamtsbW5vcHFyc3R1dnd4eXp7fH1+f4CBgoOEhYaHiImKi4yNjo+QkZKTlJWWl5iZ"
    "mpucnZ6foKGio6SlpqeoqaqrrK2ur7CxsrO0tba3uLm6u7y9vr/AwcLDxMXGx8jJysvMzc7P0NHS09TV1tfY2drb3N3e3+Dh4uPk"
    "5ebn6Onq6+zt7u/w8fLz9PX29/j5+vv8/f7/qVjM+gAAHIVJREFUeNrtXQeYFEX2f1Xds8sGwgaSBBFUkiigwIEComI+SaLg3enB"
    "eYqYA4ZD5BQVARVFQUFQMYGiqCB3KkoUMJwgWcmZZVnYXcLudHd1v39VT4fqmd7dwT/L9x3HfIKwM1Nd9asXfu/VewXAqdep13/3"
    "i56CINkXoUAjp2CoECZHrFq3V8gpNCpSPkL475F77kiDU2CVCxUBJVulKpw7Y1S1U1iV+1IAelxXjduq1ssn1z35saKqqiiU//c7"
    "VkoUOGPC01kp6VXaffRhN/V/Sa6O2Tpzsfrzb3+FnFo1L5w06Urlf8CRdXjxpUlvff1B3xapfPX02LCq+rbeV+3epNGgOfP7Z7qi"
    "SbiYKielW1RgGsZexrr76vKVJq9LKrT/Qb+i0ZBObe9asHDc1Sm+uMXU++TDS4E+rETTdF03EXcPbS6ttgKRVOGawoJzrvig6x/+"
    "PmvL0lFtPKFMa9vlkou75iQ90n+TGmbuRmaKlxFF1ObemZuU7eJ0/e+4scszK/r1H/zg0sKZf8xwqCm5fZMlBDVvRu8U8amTDK1F"
    "qJuxF9P5Orf3SyLI4yx0KG7tOnH/3UNvv/n1I7uePytmsQik7kSDGYbB8VrV+2QLFxWY4YEl4CpFnFilojVSor6Jex9aUDh24cvd"
    "x5QUbx6S6XAsBZ6PDcc0HXFmw5MLLQXekcAS2qjhNznlr5GCOh2Lp64yP1q57sFBBUUHvzrD5aMUTj9sMW+kTbVOKrQUeBM1M/Aq"
    "xYU1ylsjJSmfYHTffra18OC8d38tzt9wE6WeViu/IrO8kRalnkROkUD6djSCYJlRnJ9RNqEnhM7EUt2wCovMgm82HczbPSSi+ONl"
    "bONgWQ5cGj53EvlECh0drbECaL3DaVRZIQ59B6OMGbrO9JKDJQcLx12gqD5YpxU73tW2XEZJsxOiiMqJ2BIV7g+arNgaS/HuMiSC"
    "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"
    "TkSuQmCC"
)


def box(parent, bg=PAPER, border=False, **kw):
    return tk.Frame(parent, bg=bg, highlightthickness=int(border), highlightbackground=LINE, **kw)


def label(parent, text, size=11, *, color=INK, bold=False, serif=False, **kw):
    family = SERIF if serif else FACE
    return tk.Label(parent, text=text, bg=parent.cget("bg"), fg=color, anchor="w",
                    justify="left", font=(family, size, "bold" if bold else "normal"), **kw)


def action(parent, text, command, primary=False):
    return ttk.Button(parent, text=text, command=command,
                      style="Primary.TButton" if primary else "TButton", takefocus=True)


def divider(parent):
    box(parent, LINE, height=1).pack(fill="x", pady=10)


class ScrollArea:
    """A frame that expands to the available width and scrolls vertically."""
    def __init__(self, parent, bg=PAPER):
        self.frame = box(parent, bg)
        self.frame.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(self.frame, bg=bg, highlightthickness=0,
                                borderwidth=0, yscrollincrement=18)
        self.bar = ttk.Scrollbar(self.frame, command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.position)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.body = box(self.canvas, bg)
        self.window = self.canvas.create_window(0, 0, anchor="nw", window=self.body)
        self.body.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfigure(self.window, width=e.width))

    def position(self, low, high):
        self.bar.set(low, high)
        if float(low) <= 0 and float(high) >= 1:
            self.bar.pack_forget()
        elif not self.bar.winfo_manager():
            self.bar.pack(side="right", fill="y")


def app_scroll(event):
    widget = event.widget
    if isinstance(widget, (ttk.Treeview, tk.Listbox, tk.Text, ttk.Combobox)):
        return
    while widget is not None:
        if isinstance(widget, tk.Canvas):
            if float(widget.yview()[1]) - float(widget.yview()[0]) < 1:
                delta = getattr(event, "delta", 0)
                upwards = event.num == 4 or delta > 0
                steps = max(1, int(abs(delta) / 120)) * (1 if sys.platform == "darwin" else 3)
                widget.yview_scroll(-steps if upwards else steps, "units")
                return "break"
        widget = getattr(widget, "master", None)


def modal(parent, title, width, height):
    win = tk.Toplevel(parent, bg=PAPER)
    win.title(title + " · Khata")
    win.transient(parent)
    w = min(width, win.winfo_screenwidth() - 45)
    h = min(height, win.winfo_screenheight() - 85)
    x = max(0, min(parent.winfo_rootx() + 55, win.winfo_screenwidth() - w))
    y = max(0, min(parent.winfo_rooty() + 35, win.winfo_screenheight() - h - 50))
    win.geometry(f"{w}x{h}+{x}+{y}")
    win.minsize(min(400, w), min(350, h))
    win.bind("<Escape>", lambda e: win.destroy())
    win.grab_set()
    return win


class Khata:
    def __init__(self, root, store):
        global FACE, SERIF
        self.root, self.store = root, store
        FACE = tkfont.nametofont("TkDefaultFont").actual("family")
        families = set(tkfont.families(root))
        SERIF = next((f for f in ("Georgia", "Baskerville", "Liberation Serif", "DejaVu Serif")
                      if f in families), FACE)
        root.title("Khata · Your personal workspace")
        width, height = root.winfo_screenwidth(), root.winfo_screenheight()
        root.geometry(f"{min(1110, width-36)}x{min(770, height-90)}")
        root.minsize(min(740, width-36), min(510, height-90))
        root.configure(bg=PAPER)
        self.logo = tk.PhotoImage(master=root, data=WORDMARK)
        self.small_logo = self.logo.subsample(3)
        self.page, self.tab, self.record_filter = "Home", "Goals", "All"
        self.day = date.today().isoformat()
        self.day_entry = None
        self.tree = None
        self.nav = {}
        self.timer = None
        self.last_tick = ""
        self.active_editor = None
        self.style = ttk.Style(root)
        self.style.theme_use("clam")
        self.styles()
        self.shell()
        self.show("Home")
        for event in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            root.bind_all(event, app_scroll, add="+")
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.timer = root.after(600, self.tick)
        if store.warnings:
            root.after_idle(lambda: messagebox.showwarning("Workspace recovery",
                                  "\n\n".join(store.warnings), parent=root))

    @property
    def accent(self):
        return ACCENTS[self.store.settings["accent"]]

    def styles(self):
        s = self.style
        s.configure(".", font=(FACE, 10), foreground=INK)
        s.configure("TButton", padding=(10, 6), background=CARD, bordercolor=LINE,
                    lightcolor=CARD, darkcolor=CARD, focuscolor=MUTED)
        s.map("TButton", background=[("active", SIDE)], foreground=[("disabled", "#879086")])
        s.configure("Primary.TButton", background=self.accent, foreground="white",
                    bordercolor=self.accent, lightcolor=self.accent, darkcolor=self.accent)
        s.map("Primary.TButton", background=[("active", INK), ("pressed", INK)],
              foreground=[("active", "white"), ("!disabled", "white")])
        s.configure("TEntry", padding=6, fieldbackground=CARD, bordercolor=LINE)
        s.configure("TCombobox", padding=5, arrowsize=12, bordercolor=LINE)
        s.map("TCombobox", fieldbackground=[("readonly", CARD)], foreground=[("readonly", INK)])
        s.configure("Treeview", background=CARD, fieldbackground=CARD, rowheight=35,
                    borderwidth=0, font=(FACE, 10))
        s.configure("Treeview.Heading", background=SIDE, foreground=MUTED,
                    padding=(5, 6), font=(FACE, 9, "bold"), relief="flat")
        s.map("Treeview", background=[("selected", self.accent)], foreground=[("selected", "white")])
        s.configure("Horizontal.TProgressbar", background=self.accent, troughcolor=SIDE)

    def shell(self):
        self.side = box(self.root, SIDE, width=180)
        self.side.pack(side="left", fill="y")
        self.side.pack_propagate(False)
        brand = tk.Label(self.side, image=self.small_logo, bg=SIDE, anchor="w")
        brand.pack(fill="x", padx=22, pady=(30, 28))
        for page in PAGES:
            btn = tk.Button(self.side, text=page, anchor="w", relief="flat", bd=0, highlightthickness=0,
                            padx=16, pady=9, font=(FACE, 11), activebackground=WASH,
                            command=lambda name=page: self.show(name), cursor="hand2")
            btn.pack(fill="x", padx=10, pady=2)
            self.nav[page] = btn
        self.owner = label(self.side, "", 10, color=MUTED, wraplength=147)
        self.owner.pack(side="bottom", anchor="w", padx=21, pady=22)
        box(self.root, LINE, width=1).pack(side="left", fill="y")
        self.main = box(self.root)
        self.main.pack(side="left", fill="both", expand=True)

    def show(self, page=None, reset=True):
        page = page or self.page
        if reset and page != self.page:
            self.record_filter = "All"
        self.page = page
        for child in self.main.winfo_children():
            child.destroy()
        for name, button in self.nav.items():
            button.configure(bg=WASH if name == page else SIDE,
                             fg=self.accent if name == page else MUTED,
                             font=(FACE, 11, "bold" if name == page else "normal"))
        self.owner.configure(text=self.store.settings["name"] or "Personal workspace")
        self.tree = self.day_entry = None
        self.scroll = ScrollArea(self.main)
        self.body = box(self.scroll.body)
        self.body.pack(fill="both", expand=True, padx=26, pady=(20, 24))
        if page == "Home":
            self.home()
        else:
            label(self.body, page, 29, bold=True, serif=True).pack(anchor="w")
            label(self.body, ABOUT[page], 11, color=MUTED).pack(anchor="w", pady=(2, 15))
            if page == "Customize":
                self.customize()
            else:
                self.records()

    def home(self):
        now = datetime.now()
        header = box(self.body)
        header.pack(fill="x", pady=(0, 12))
        label(header, "Home", 12, bold=True).pack(side="left")
        label(header, now.strftime("%A, %d %B %Y"), 10, color=MUTED).pack(side="right")
        cover = box(self.body, "#E7EEE5", border=True)
        cover.pack(fill="x")
        box(cover, self.accent, width=8).pack(side="left", fill="y")
        calendar = box(cover, "#E7EEE5")
        month = now.date()
        label(calendar, month.strftime("%B %Y"), 10, bold=True, color=self.accent).grid(
            row=0, column=0, columnspan=7, sticky="w", pady=(0, 3))
        for col, letter in enumerate(("M", "T", "W", "T", "F", "S", "S")):
            label(calendar, letter, 8, color=MUTED, width=2).grid(row=1, column=col)
        for row, week in enumerate(Calendar().monthdayscalendar(month.year, month.month), 2):
            for col, day in enumerate(week):
                if day:
                    mark = label(calendar, str(day), 8, width=2)
                    if day == month.day:
                        mark.configure(bg=self.accent, fg="white")
                    mark.grid(row=row, column=col)
        def fit_calendar(event):
            if event.width >= 605 and not calendar.winfo_manager():
                calendar.pack(side="right", padx=20, pady=8)
            elif event.width < 605:
                calendar.pack_forget()
        cover.bind("<Configure>", fit_calendar)
        inside = box(cover, "#E7EEE5")
        inside.pack(side="left", padx=22, pady=(10, 15))
        tk.Label(inside, image=self.logo, bg="#E7EEE5", anchor="w").pack(anchor="w")
        label(inside, "Your life, one page at a time.", 12, serif=True).pack(anchor="w", padx=2)
        greeting = "Good morning" if now.hour < 12 else "Good afternoon" if now.hour < 18 else "Good evening"
        name = self.store.settings["name"]
        label(self.body, greeting + (f", {name}" if name else ""), 22, bold=True, serif=True,
              wraplength=480).pack(anchor="w", pady=(18, 8))
        label(self.body, "Today at a glance", 11, color=MUTED).pack(anchor="w", pady=(0, 6))
        items = self.store.items.values()
        tasks = [i for i in items if isinstance(i, ScheduledItem) and i.status != "Done"]
        stats = [(sum(i.date == now.date().isoformat() for i in tasks), "Due today"),
                 (sum(i.overdue(now) for i in tasks), "Overdue"),
                 (workout_streak(items, now.date()), "Workout streak · days")]
        grid = box(self.body)
        grid.pack(fill="x")
        for index, (value, title) in enumerate(stats):
            grid.columnconfigure(index, weight=1, uniform="stats")
            card = box(grid, CARD, border=True)
            card.grid(row=0, column=index, sticky="nsew", padx=(0 if index == 0 else 6, 0))
            label(card, str(value), 22, serif=True, color=RED if index == 1 and value else self.accent,
                  bold=True).pack(anchor="w", padx=12, pady=(7, 0))
            label(card, title, 10, color=MUTED).pack(anchor="w", padx=12, pady=(0, 10))
        label(self.body, "Your workspace", 16, bold=True, serif=True).pack(anchor="w", pady=(17, 7))
        links = box(self.body)
        links.pack(fill="x")
        for index, page in enumerate(PAGES[1:]):
            col = index % 2
            links.columnconfigure(col, weight=1, uniform="links")
            card = box(links, CARD, border=True)
            card.grid(row=index//2, column=col, sticky="nsew", padx=(0 if col == 0 else 6, 0), pady=(0, 6))
            btn = tk.Button(card, text=page + "  ›", command=lambda p=page: self.show(p),
                            bd=0, highlightthickness=0, relief="flat", bg=CARD, fg=self.accent, anchor="w",
                            font=(FACE, 11, "bold"), cursor="hand2", activebackground=WASH)
            btn.pack(fill="x", padx=8, pady=(4, 0))
            desc = label(card, ABOUT[page], 9, color=MUTED, wraplength=215, cursor="hand2")
            desc.pack(anchor="w", padx=11, pady=(0, 7))
            for widget in (card, desc):
                widget.bind("<Button-1>", lambda e, p=page: self.show(p))

    def change_tab(self, name):
        self.tab = name
        self.show(reset=False)

    def records(self):
        daily = self.page == "Daily Life"
        if daily:
            tabs = box(self.body)
            tabs.pack(anchor="w", pady=(0, 10))
            for tab in LIFE:
                action(tabs, tab, lambda t=tab: self.change_tab(t), tab == self.tab).pack(side="left", padx=(0, 4))
            kinds = (LIFE[self.tab],)
        else:
            kinds = EDUCATION if self.page == "Education" else WORK
        controls = box(self.body)
        controls.pack(fill="x", pady=(2, 8))
        if daily and self.tab in ("Expenses", "Food log"):
            self.day_entry = tk.StringVar(value=self.day)
            label(controls, "Date", 10).pack(side="left", padx=(0, 5))
            used_dates = {i.date for i in self.store.items.values() if i.kind in kinds}
            used_dates.update((self.day, date.today().isoformat()))
            field = ttk.Combobox(controls, textvariable=self.day_entry, width=12,
                                 values=sorted(used_dates, reverse=True))
            field.bind("<<ComboboxSelected>>", lambda event: self.apply_day())
            field.pack(side="left")
            field.bind("<Return>", lambda event: self.apply_day())
            action(controls, "View", self.apply_day).pack(side="left", padx=4)
            action(controls, "Today", self.today).pack(side="left")
        elif not daily:
            filt = ttk.Combobox(controls, width=15, state="readonly", values=("All",) + kinds)
            filt.set(self.record_filter if self.record_filter in kinds else "All")
            filt.pack(side="left")
            filt.bind("<<ComboboxSelected>>", lambda e: self.filter_records(filt.get()))
        elif self.tab == "Exercise":
            streak = workout_streak(self.store.items.values(), date.today())
            label(controls, f"Current streak · {streak} day{'s' if streak != 1 else ''}", 11,
                  color=self.accent, bold=True).pack(side="left")
        action(controls, "+ Add", lambda: self.add(kinds), True).pack(side="right")
        if daily and self.tab == "Food log":
            action(controls, "My foods", self.my_foods).pack(side="right", padx=5)
        if daily and self.tab in ("Expenses", "Food log"):
            self.summary_band()
        frame = box(self.body, CARD, border=True)
        frame.pack(fill="x")
        cols = ("title", "date", "details", "due") if not daily else ("title", "date", "details")
        tree = self.tree = ttk.Treeview(frame, columns=cols, show="headings", height=8, selectmode="browse")
        for key, heading, width in (("title", "Record", 165), ("date", "Date", 94),
                                    ("details", "Details", 175), ("due", "Countdown", 112)):
            if key in cols:
                tree.heading(key, text=heading, anchor="w")
                tree.column(key, width=width, minwidth=85 if key=="date" else 65, stretch=key!="date")
        bar = ttk.Scrollbar(frame, command=tree.yview)
        bar.pack(side="right", fill="y")
        tree.configure(yscrollcommand=bar.set)
        tree.pack(fill="both", expand=True)
        tree.tag_configure("overdue", foreground=RED)
        tree.tag_configure("done", foreground=MUTED)
        now = datetime.now()
        rows = [i for i in self.store.items.values() if i.kind in kinds]
        if daily and self.tab in ("Food log", "Expenses"):
            rows = [i for i in rows if i.date == self.day]
        if not daily and self.record_filter in kinds:
            rows = [i for i in rows if i.kind == self.record_filter]
        for item in sorted(rows, key=lambda i: (i.date, getattr(i, "clock", ""), i.title.casefold()), reverse=daily):
            cells = [item.title, item.date, item.summary()]
            tags = ()
            if isinstance(item, ScheduledItem):
                cells.append(item.countdown(now))
                tags = ("overdue",) if item.overdue(now) else ("done",) if item.status == "Done" else ()
            tree.insert("", "end", iid=item.id, values=cells, tags=tags)
        if not rows:
            label(self.body, "No entries for this view. Choose + Add to write the first one.",
                  10, color=MUTED, wraplength=440).pack(anchor="w", pady=(6, 0))
        bottom = box(self.body)
        bottom.pack(fill="x", pady=8)
        self.edit_btn = action(bottom, "Edit", self.edit)
        self.edit_btn.pack(side="left")
        self.del_btn = action(bottom, "Delete", self.delete)
        self.del_btn.pack(side="left", padx=5)
        self.detail = label(self.body, "", 10, color=MUTED, wraplength=490)
        self.detail.pack(anchor="w")
        self.progress = ttk.Progressbar(self.body, maximum=100, length=220)
        tree.bind("<<TreeviewSelect>>", lambda e: self.select())
        tree.bind("<Double-1>", lambda e: self.edit() if tree.identify_row(e.y) else None)
        tree.bind("<Return>", lambda e: self.edit())
        self.select()

    def apply_day(self):
        try:
            day = check_date(self.day_entry.get().strip())
        except ValidationError as exc:
            messagebox.showerror("Date", str(exc), parent=self.root)
            return
        self.day = day.isoformat()
        self.show(reset=False)

    def today(self):
        self.day = date.today().isoformat()
        self.show(reset=False)

    def summary_band(self):
        band = box(self.body, WASH)
        band.pack(fill="x", pady=(0, 8))
        items = self.store.items.values()
        if self.tab == "Food log":
            text = f"Daily intake   {calorie_total(items, self.day):,.1f} kcal"
        else:
            groups = expense_totals(items, self.day)
            lines = []
            for currency, values in sorted(groups.items()):
                lines.append(f"{currency} {sum(values.values()):,.2f}    ·    " +
                             "   /   ".join(f"{k} {v:,.2f}" for k, v in sorted(values.items())))
            text = "\n".join(lines) or f"Daily expenses   {self.store.settings['currency']} 0.00"
        label(band, text, 11, bold=True, color=self.accent, wraplength=470).pack(anchor="w", padx=12, pady=8)

    def filter_records(self, kind):
        self.record_filter = kind
        self.show(reset=False)

    def selected(self):
        selected = self.tree.selection() if self.tree is not None else ()
        return self.store.items.get(selected[0]) if selected else None

    def select(self):
        item = self.selected()
        for button in (self.edit_btn, self.del_btn):
            button.state(["!disabled"] if item else ["disabled"])
        self.progress.pack_forget()
        if item is None:
            self.detail.configure(text="")
            return
        lines = [item.kind + "   ·   " + item.summary()]
        if isinstance(item, ScheduledItem):
            lines.append("Due " + item.date + " at " + (item.clock or "23:59"))
        if isinstance(item, FoodEntry):
            lines.append(f"{item.kcal100:g} kcal/100 g   ·   {item.source}")
        if item.notes and item.kind != "Study note":
            lines.append(item.notes[:350])
        elif item.kind == "Study note":
            lines = [item.kind, item.notes[:350]]
        self.detail.configure(text="\n".join(lines))
        if isinstance(item, Goal):
            self.progress.configure(value=item.percent)
            self.progress.pack(anchor="w", pady=5)

    def add(self, kinds):
        pick = self.record_filter if self.record_filter in kinds else kinds[0]
        self.active_editor = Editor(self, pick, kinds)

    def edit(self):
        item = self.selected()
        if item:
            self.active_editor = Editor(self, item.kind, (item.kind,), item)

    def delete(self):
        item = self.selected()
        if item and messagebox.askyesno("Delete entry", f'Delete “{item.title}”?', parent=self.root):
            try:
                self.store.save_items([], [item.id])
                self.show(reset=False)
            except OSError as exc:
                messagebox.showerror("Could not save", str(exc), parent=self.root)

    def my_foods(self):
        win = modal(self.root, "My foods", 540, 440)
        inner = box(win)
        inner.pack(fill="both", expand=True, padx=20, pady=16)
        label(inner, "My foods", 22, bold=True, serif=True).pack(anchor="w")
        label(inner, "Save a label value once and find it in your next meal.", 10, color=MUTED).pack(anchor="w", pady=5)
        listing = tk.Listbox(inner, height=6, bg=CARD, relief="flat", highlightthickness=1,
                             highlightbackground=LINE, exportselection=False)
        listing.pack(fill="both", expand=True)
        names = []
        def refresh():
            names[:] = sorted(self.store.personal, key=str.casefold)
            listing.delete(0, "end")
            for name in names:
                listing.insert("end", f"{name}   ·   {self.store.personal[name]:g} kcal/100 g")
        def remove():
            index = listing.curselection()
            if index and messagebox.askyesno("Delete my food", "Delete this saved food? Earlier meal logs keep their values.", parent=win):
                try:
                    self.store.delete_food(names[index[0]])
                    refresh()
                except (ValidationError, OSError) as exc:
                    messagebox.showerror("My foods", str(exc), parent=win)
        action(inner, "Delete selected food", remove).pack(anchor="w", pady=4)
        controls = box(inner)
        controls.pack(fill="x")
        name, kcal = tk.StringVar(), tk.StringVar()
        for col, (title, var) in enumerate((("Food name", name), ("kcal / 100 g", kcal))):
            controls.columnconfigure(col, weight=1)
            label(controls, title, 10).grid(row=0, column=col, sticky="w")
            ttk.Entry(controls, textvariable=var, width=14).grid(row=1, column=col, sticky="ew", padx=(0, 5))
        def save():
            try:
                self.store.save_food(name.get(), kcal.get())
                refresh()
                name.set("")
                kcal.set("")
            except (ValidationError, OSError) as exc:
                messagebox.showerror("My foods", str(exc), parent=win)
        action(inner, "Save food", save, True).pack(anchor="e", pady=8)
        refresh()

    def customize(self):
        panel = box(self.body, CARD, border=True)
        panel.pack(fill="x")
        inner = box(panel, CARD)
        inner.pack(fill="x", padx=18, pady=15)
        s = self.store.settings
        values = {}
        for key, title, choices in (("name", "Display name", None), ("accent", "Accent colour", tuple(ACCENTS)),
                                    ("currency", "Default expense currency", OPTIONS["currency"])):
            label(inner, title, 10, bold=True).pack(anchor="w", pady=(5, 3))
            var = values[key] = tk.StringVar(value=s[key])
            field = (ttk.Entry(inner, textvariable=var, width=29) if choices is None else
                     ttk.Combobox(inner, textvariable=var, values=choices, state="readonly", width=27))
            field.pack(anchor="w", pady=(0, 8))
        notify = tk.BooleanVar(value=s["notifications"])
        tk.Checkbutton(inner, text="Show reminder pop-ups", variable=notify, anchor="w",
                       fg=INK, bg=CARD, activebackground=CARD).pack(anchor="w", pady=(6, 0))
        label(inner, "Reminders run while Khata is open. Missed reminders appear together on your next visit.",
              10, color=MUTED, wraplength=420).pack(anchor="w", pady=(3, 14))
        result = label(inner, "", 10, color=self.accent)
        def save():
            try:
                self.store.save_settings({**{k: v.get() for k,v in values.items()}, "notifications": notify.get()})
                self.styles()
                self.show(reset=False)
                self.settings_result.configure(text="Preferences saved.")
            except (ValidationError, OSError) as exc:
                result.configure(text=str(exc), fg=RED)
        action(inner, "Save preferences", save, True).pack(anchor="w")
        result.pack(anchor="w", pady=5)
        self.settings_result = result

    def check_due(self, now):
        if not self.store.settings["notifications"]:
            return
        due = [i for i in self.store.items.values() if isinstance(i, ScheduledItem) and i.needs_notice(now)]
        if not due:
            return
        due.sort(key=lambda item: item.deadline)
        # Persist all notice keys together. A date/time edit creates a new key.
        self.store.save_items([replace(i, notified=i.reminder_key) for i in due])
        lines = [f"{i.date}  {i.clock or '23:59'}   ·   {i.title}" for i in due[:12]]
        if len(due) > 12:
            lines.append(f"… and {len(due)-12} more. See Education and Work.")
        messagebox.showinfo("Khata · Due reminders", "\n".join(lines), parent=self.root)

    def tick(self):
        now = datetime.now()
        try:
            # An open editor retains focus and its form values; missed items remain due.
            if self.root.grab_current() is None:
                self.check_due(now)
                minute = now.strftime("%Y-%m-%d %H:%M")
                if self.last_tick != minute:
                    if self.page == "Home":
                        self.show(reset=False)
                    elif self.page in ("Education", "Work") and self.tree:
                        for item_id in self.tree.get_children():
                            item = self.store.items[item_id]
                            if isinstance(item, ScheduledItem):
                                self.tree.set(item_id, "due", item.countdown(now))
                                self.tree.item(item_id, tags=("overdue",) if item.overdue(now) else ())
                    self.last_tick = minute
        except OSError as exc:
            if getattr(self, "last_io_error", None) != str(exc):
                self.last_io_error = str(exc)
                messagebox.showerror("Could not save reminder state", str(exc), parent=self.root)
        finally:
            self.timer = self.root.after(30_000, self.tick)

    def close(self):
        if self.timer:
            self.root.after_cancel(self.timer)
        self.store.close()
        self.root.destroy()


class Editor:
    """Build one form from PRESETS and translate its values into a typed record."""
    def __init__(self, app, kind, kinds, item=None):
        self.app, self.item, self.kind = app, item, kind
        self.win = modal(app.root, "Edit entry" if item else "New entry", 550, 710)
        footer = box(self.win, SIDE)
        footer.pack(side="bottom", fill="x")
        self.error = label(footer, "", 9, color=RED, wraplength=490)
        self.error.pack(anchor="w", padx=16)
        action(footer, "Save entry", self.save, True).pack(side="right", padx=12, pady=(0, 7))
        action(footer, "Cancel", self.win.destroy).pack(side="right", pady=(0, 7))
        self.scroll = ScrollArea(self.win)
        inside = box(self.scroll.body)
        inside.pack(fill="x", padx=20, pady=14)
        label(inside, "Edit entry" if item else "New entry", 22, serif=True, bold=True).pack(anchor="w")
        if len(kinds) > 1:
            label(inside, "Record type", 10, bold=True).pack(anchor="w", pady=(8, 2))
            picker = ttk.Combobox(inside, state="readonly", values=kinds)
            picker.set(kind)
            picker.pack(fill="x")
            picker.bind("<<ComboboxSelected>>", lambda e: self.build(picker.get()))
        else:
            label(inside, kind, 11, color=MUTED).pack(anchor="w", pady=(0, 4))
        self.form = box(inside)
        self.form.pack(fill="x")
        self.build(kind)

    def build(self, kind):
        # Keep shared inputs if the user switches between related presets.
        previous = self.fields() if hasattr(self, "variables") else {}
        for child in self.form.winfo_children():
            child.destroy()
        self.kind, self.variables, self.note = kind, {}, None
        self.error.configure(text="")
        defaults = {"date": self.app.day if kind in ("Expense", "Food log") else date.today().isoformat(),
                    "currency": self.app.store.settings["currency"], "remind": True,
                    "current": "0", "weight": "0", "sets": "3", "reps": "10"}
        defaults.update(previous)
        if self.item:
            defaults.update(self.item.to_row())
        if kind == "Food log":
            self.food_picker()
        for key in PRESETS[kind]:
            title = LABELS[key]
            if key == "title":
                title = {"Exercise": "Exercise name", "Personal goal": "Goal"}.get(kind, title)
            if key == "date" and kind == "Personal goal":
                title = "Goal date (YYYY-MM-DD)"
            if key == "clock":
                title = "Start time (HH:MM)" if kind in ("Work shift", "Tutoring session") else "Time (HH:MM, blank = 23:59)"
            if key == "remind":
                var = tk.BooleanVar(value=defaults.get(key, True))
                tk.Checkbutton(self.form, text=title, variable=var, bg=PAPER,
                               activebackground=PAPER, fg=INK).pack(anchor="w", pady=(5, 0))
                self.variables[key] = var
                continue
            label(self.form, title, 10, bold=True).pack(anchor="w", pady=(6, 2))
            if key == "notes":
                self.note = tk.Text(self.form, height=3, wrap="word", font=(FACE, 10), relief="solid",
                                    borderwidth=1, bg=CARD, fg=INK, padx=6, pady=5, undo=True)
                self.note.insert("1.0", defaults.get(key, ""))
                self.note.pack(fill="x")
                continue
            choices = OPTIONS.get(key)
            var = self.variables[key] = tk.StringVar(value=defaults.get(key, choices[0] if choices else ""))
            widget = (ttk.Combobox(self.form, values=choices, textvariable=var, state="readonly")
                      if choices else ttk.Entry(self.form, textvariable=var))
            widget.pack(fill="x")
            if key == "grams":
                var.trace_add("write", lambda *_: self.preview_kcal())
                self.preview_kcal()
        self.scroll.canvas.yview_moveto(0)

    def fields(self):
        fields = {key: value.get() for key, value in self.variables.items()}
        if self.note:
            fields["notes"] = self.note.get("1.0", "end-1c")
        return fields

    def food_picker(self):
        top = box(self.form)
        top.pack(fill="x", pady=(6, 0))
        self.food_mode = tk.StringVar(value="Catalogue")
        for option in ("Catalogue", "Custom"):
            ttk.Radiobutton(top, text=option, value=option, variable=self.food_mode,
                            command=self.food_panel).pack(side="left", padx=(0, 9))
        self.food_frame = box(self.form)
        self.food_frame.pack(fill="x")
        self.food_choice = None
        self.query = tk.StringVar()
        self.custom_name, self.custom_energy = tk.StringVar(), tk.StringVar()
        self.preview = tk.StringVar()
        self.food_info = tk.StringVar()
        self.food_panel()
        self.query.trace_add("write", lambda *_: self.refresh_matches())
        self.custom_energy.trace_add("write", lambda *_: self.preview_kcal())

    def food_panel(self):
        for child in self.food_frame.winfo_children():
            child.destroy()
        self.food_choice = None
        if self.food_mode.get() == "Catalogue":
            label(self.food_frame, "Find a food", 10, bold=True).pack(anchor="w", pady=(5, 2))
            search = ttk.Entry(self.food_frame, textvariable=self.query)
            search.pack(fill="x")
            wrap = box(self.food_frame)
            wrap.pack(fill="x", pady=2)
            self.matches = tk.Listbox(wrap, height=4, exportselection=False,
                                      font=(FACE, 10), bg=CARD, fg=INK, activestyle="dotbox",
                                      selectbackground=self.app.accent, relief="solid", bd=1)
            bar = ttk.Scrollbar(wrap, command=self.matches.yview)
            bar.pack(side="right", fill="y")
            self.matches.configure(yscrollcommand=bar.set)
            self.matches.pack(fill="x", expand=True)
            self.matches.bind("<<ListboxSelect>>", lambda e: self.pick_food())
            self.refresh_matches()
            self.food_info.set("Select a result to see its preparation and energy.")
            if self.item:
                self.food_choice = (self.item.title, self.item.kcal100, self.item.source)
                self.food_info.set(f"Saved entry · {self.item.title} · {self.item.kcal100:g} kcal/100 g")
            label(self.food_frame, "", 10, color=MUTED, wraplength=450,
                  textvariable=self.food_info).pack(anchor="w", pady=3)
            action(self.food_frame, "Source details", self.food_source).pack(anchor="w")
        else:
            for title, var in (("Food name", self.custom_name), ("Energy from label (kcal/100 g)", self.custom_energy)):
                label(self.food_frame, title, 10, bold=True).pack(anchor="w", pady=(5, 2))
                ttk.Entry(self.food_frame, textvariable=var).pack(fill="x")
            action(self.food_frame, "Save to my foods", self.save_personal).pack(anchor="w", pady=4)
            self.food_info.set("Save entry below to log this meal once.")
            label(self.food_frame, "", 10, color=MUTED, textvariable=self.food_info,
                  wraplength=435).pack(anchor="w")
        label(self.food_frame, "", 11, color=self.app.accent, bold=True,
              textvariable=self.preview).pack(anchor="w", pady=(5, 0))
        self.preview_kcal()

    def refresh_matches(self):
        if self.food_mode.get() != "Catalogue":
            return
        self.candidates = search_foods(self.query.get(), self.app.store.personal)
        self.matches.delete(0, "end")
        for name, personal in self.candidates:
            self.matches.insert("end", name + ("  (mine)" if personal else ""))
        self.food_choice = None
        self.food_info.set("Select a food." if self.candidates else "No matches. Choose Custom to enter your own food.")
        self.preview_kcal()

    def pick_food(self):
        index = self.matches.curselection()
        if not index:
            return
        name, personal = self.candidates[index[0]]
        if personal:
            value = self.app.store.personal[name]
            source = "My foods"
            info = "Personal label value"
        else:
            food = BUILTIN[name]
            value = food.kcal100
            source = "Khata CSV · " + food.evidence
            info = food.preparation + " · " + food.evidence
        self.food_choice = (name, value, source)
        self.food_info.set(f"{name} · {value:g} kcal/100 g\n{info}")
        self.preview_kcal()

    def food_source(self):
        if not self.food_choice:
            self.error.configure(text="Select a food first.")
            return
        name, value, source = self.food_choice
        food = BUILTIN.get(name)
        if food is None or not source.startswith("Khata CSV"):
            messagebox.showinfo("Food source", f"{source}\n{value:g} kcal per 100 g", parent=self.win)
            return
        win = modal(self.win, "Food source", 540, 485)
        def close():
            win.destroy()
            self.win.grab_set()
        win.protocol("WM_DELETE_WINDOW", close)
        win.bind("<Escape>", lambda e: close())
        panel = box(win)
        panel.pack(fill="both", expand=True, padx=15, pady=14)
        label(panel, name, 18, bold=True, serif=True, wraplength=430).pack(anchor="w")
        text = tk.Text(panel, wrap="word", font=(FACE, 10), bg=CARD, fg=INK,
                       relief="flat", padx=10, pady=10)
        text.pack(fill="both", expand=True, pady=8)
        text.insert("1.0", f"{value:g} kcal per 100 g\n{food.preparation}\n\n"
                    f"Evidence review · {food.evidence}\n{food.review}\n{food.check_url}\n\n"
                    f"Supplied CSV source · {food.publisher}\n{food.reference}\n{food.url}\n\n"
                    f"Original classification · {food.supplied_status}\n{food.original_note}")
        text.configure(state="disabled")
        action(panel, "Close", close).pack(anchor="e")

    def preview_kcal(self):
        try:
            grams = number(self.variables["grams"].get(), "Grams")
            value = energy(self.custom_energy.get()) if self.food_mode.get()=="Custom" else self.food_choice[1]
            self.preview.set(f"Meal energy   {grams * value / 100:,.1f} kcal")
        except (KeyError, TypeError, ValidationError):
            self.preview.set("")

    def save_personal(self):
        try:
            self.app.store.save_food(self.custom_name.get(), self.custom_energy.get())
            self.food_info.set("Saved to My foods. Choose Save entry to add this meal.")
            self.error.configure(text="")
        except (ValidationError, OSError) as exc:
            self.error.configure(text=str(exc))

    def save(self):
        try:
            fields = self.fields()
            fields["kind"] = self.kind
            if self.kind == "Food log":
                if self.food_mode.get() == "Custom":
                    name, value, source = self.custom_name.get(), self.custom_energy.get(), "Personal entry"
                elif self.food_choice:
                    name, value, source = self.food_choice
                else:
                    raise ValidationError("Select a food from the results or choose Custom.")
                fields.update(title=name, kcal100=value, source=source)
            elif self.kind == "Expense":
                fields["title"] = fields["category"]
            if self.kind == "Study note" and not fields["notes"].strip():
                raise ValidationError("Write a note before saving it.")
            if self.item:
                fields["id"] = self.item.id
                if isinstance(self.item, ScheduledItem):
                    fields["notified"] = self.item.notified
            item = make_item(fields)
            if isinstance(item, ScheduledItem) and self.item and self.item.reminder_key != item.reminder_key:
                item.notified = ""
            self.app.store.save_items([item])
        except (ValidationError, OSError) as exc:
            self.error.configure(text=str(exc))
            return
        if self.kind in ("Food log", "Expense"):
            self.app.day = item.date
        if self.app.record_filter not in ("All", self.kind):
            self.app.record_filter = self.kind
        self.win.destroy()
        self.app.show(reset=False)
        if self.app.tree and self.app.tree.exists(item.id):
            self.app.tree.selection_set(item.id)
            self.app.tree.see(item.id)
            self.app.select()


def main():
    root = tk.Tk()
    root.withdraw()
    try:
        store = Store()
    except OSError as exc:
        messagebox.showerror("Khata could not open the workspace", str(exc), parent=root)
        root.destroy()
        return
    app = Khata(root, store)
    root.deiconify()
    try:
        root.mainloop()
    finally:
        store.close()


if __name__ == "__main__":
    main()
