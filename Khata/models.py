"""Khata's records, validation and calculations. This module does not use Tk."""
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, time, timedelta
from decimal import Decimal, InvalidOperation
import math
import re
from uuid import uuid4


class ValidationError(ValueError):
    """A message that can be shown directly beside a form."""


STATUS = ("To do", "Doing", "Done")
PRIORITY = ("Medium", "High", "Low")
CURRENCIES = ("KRW", "BDT")
CATEGORIES = ("Food", "Transportation", "Shopping", "Education", "Bills",
              "Entertainment", "Health", "Other")
MEALS = ("Breakfast", "Lunch", "Dinner", "Snack")


def clean_text(value, label, required=True):
    if not isinstance(value, str):
        raise ValidationError(f"{label} must be text.")
    value = value.strip()
    if required and not value:
        raise ValidationError(f"Enter {label.lower()}.")
    if "\x00" in value:
        raise ValidationError(f"{label} contains an unsupported character.")
    return value


def check_date(value):
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() != value:
            raise ValueError
        return parsed
    except (TypeError, ValueError):
        raise ValidationError("Enter a real date in YYYY-MM-DD format.") from None


def check_time(value):
    if not isinstance(value, str) or not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", value):
        raise ValidationError("Use a 24-hour time such as 09:30 or 17:45.")
    return time.fromisoformat(value)


def number(value, label, zero=False, maximum=1_000_000_000):
    try:
        value = float(value)
    except (TypeError, ValueError, OverflowError):
        raise ValidationError(f"{label} must be a number.") from None
    if not math.isfinite(value) or value < 0 or (value == 0 and not zero) or value > maximum:
        lower = "zero or greater" if zero else "greater than zero"
        raise ValidationError(f"{label} must be {lower}, up to {maximum:,}.")
    return value


def integer(value, label):
    value = number(value, label, maximum=100_000)
    if not value.is_integer():
        raise ValidationError(f"{label} must be a whole number.")
    return int(value)


def energy(value):
    return number(value, "Calories per 100 g", maximum=900)


def choice(value, options, label):
    if value not in options:
        raise ValidationError(f"Choose a valid {label.lower()}.")
    return value


def normalized_name(value):
    return " ".join(clean_text(value, "Food name").casefold().split())


@dataclass(kw_only=True)
class Item:
    title: str
    date: str
    kind: str
    notes: str = ""
    id: str = field(default_factory=lambda: uuid4().hex)

    def __post_init__(self):
        self.title = clean_text(self.title, "Title")
        self.notes = clean_text(self.notes, "Notes", required=False)
        check_date(self.date)
        if not isinstance(self.id, str) or not re.fullmatch(r"[a-f0-9]{32}", self.id):
            raise ValidationError("Invalid record identifier.")

    def summary(self):
        return self.notes.splitlines()[0] if self.notes else "Study note"

    def to_row(self):
        return asdict(self)


@dataclass(kw_only=True)
class ScheduledItem(Item):
    clock: str = ""
    status: str = "To do"
    priority: str = "Medium"
    remind: bool = True
    notified: str = ""

    def __post_init__(self):
        super().__post_init__()
        choice(self.status, STATUS, "Status")
        choice(self.priority, PRIORITY, "Priority")
        if self.clock != "":
            check_time(self.clock)
        if type(self.remind) is not bool or not isinstance(self.notified, str):
            raise ValidationError("Invalid reminder settings.")

    @property
    def deadline(self):
        # A date-only task remains available until the end of that day.
        return datetime.combine(check_date(self.date), check_time(self.clock or "23:59"))

    @property
    def reminder_key(self):
        return self.deadline.isoformat(timespec="minutes")

    def overdue(self, now):
        return self.status != "Done" and self.deadline < now.replace(second=0, microsecond=0)

    def needs_notice(self, now):
        return (self.remind and self.status != "Done" and self.deadline <= now
                and self.notified != self.reminder_key)

    def countdown(self, now):
        if self.status == "Done":
            return "Completed"
        days = (check_date(self.date) - now.date()).days
        if days < 0:
            return f"Overdue by {-days} day{'s' if days < -1 else ''}"
        if self.overdue(now):
            return "Overdue today"
        if days == 0:
            return "Due today"
        return f"In {days} day{'s' if days > 1 else ''}"

    def summary(self):
        return f"{self.status} · {self.priority} priority"


class TestReminder(ScheduledItem):
    """Tests and examinations share scheduling behavior."""


class Assignment(ScheduledItem):
    """An assignment deadline uses the common reminder and countdown rules."""


@dataclass(kw_only=True)
class WorkTask(ScheduledItem):
    end: str = ""

    def __post_init__(self):
        super().__post_init__()
        if self.kind in ("Work shift", "Tutoring session") and not self.clock:
            raise ValidationError("Enter a start time.")
        if self.end:
            finish = check_time(self.end)
            if not self.clock or finish <= check_time(self.clock):
                raise ValidationError("End time must be later on the same date.")

    def summary(self):
        if self.end:
            return f"{self.clock}–{self.end} · {self.status} · {self.priority}"
        return super().summary()


@dataclass(kw_only=True)
class Goal(Item):
    target: float
    current: float = 0

    def __post_init__(self):
        super().__post_init__()
        self.target = number(self.target, "Target")
        self.current = number(self.current, "Progress", zero=True)

    @property
    def percent(self):
        # Capping before division also handles very small positive targets.
        return 100 * (min(self.current, self.target) / self.target)

    def summary(self):
        return f"{self.current:g} of {self.target:g} · {self.percent:.0f}%"


@dataclass(kw_only=True)
class WorkoutLog(Item):
    sets: int
    reps: int
    weight: float = 0

    def __post_init__(self):
        super().__post_init__()
        self.sets = integer(self.sets, "Sets")
        self.reps = integer(self.reps, "Repetitions")
        self.weight = number(self.weight, "Weight", zero=True)

    def summary(self):
        return f"{self.sets} × {self.reps} · {self.weight:g} kg"


@dataclass(kw_only=True)
class ExpenseEntry(Item):
    category: str
    amount: str
    currency: str

    def __post_init__(self):
        super().__post_init__()
        choice(self.category, CATEGORIES, "Category")
        choice(self.currency, CURRENCIES, "Currency")
        try:
            value = Decimal(str(self.amount))
            if not value.is_finite() or not 0 < value <= 1_000_000_000_000:
                raise ValueError
            if value != value.quantize(Decimal("0.01")):
                raise ValueError
        except (InvalidOperation, ValueError):
            raise ValidationError("Enter a positive amount up to one trillion with at most two decimals.") from None
        self.amount = format(value.quantize(Decimal("0.01")), "f")

    def summary(self):
        return f"{self.currency} {Decimal(self.amount):,.2f} · {self.category}"


@dataclass(kw_only=True)
class FoodEntry(Item):
    grams: float
    kcal100: float
    meal: str
    source: str = "Personal entry"

    def __post_init__(self):
        super().__post_init__()
        self.grams = number(self.grams, "Weight in grams")
        self.kcal100 = energy(self.kcal100)
        choice(self.meal, MEALS, "Meal")
        self.source = clean_text(self.source, "Source")

    @property
    def calories(self):
        # Each log owns its energy snapshot even if its catalogue food is deleted.
        return self.grams * self.kcal100 / 100

    def to_row(self):
        row = super().to_row()
        row["total_kcal"] = self.calories
        return row

    def summary(self):
        return f"{self.grams:g} g · {self.calories:,.1f} kcal · {self.meal}"


TYPES = {
    "Test reminder": TestReminder, "Exam reminder": TestReminder,
    "Assignment": Assignment, "Academic task": ScheduledItem, "Study note": Item,
    "Work task": WorkTask, "Work shift": WorkTask, "Tutoring session": WorkTask,
    "Work reminder": WorkTask, "Personal goal": Goal, "Expense": ExpenseEntry,
    "Exercise": WorkoutLog, "Food log": FoodEntry,
}


def make_item(fields):
    if not isinstance(fields, dict) or fields.get("kind") not in TYPES:
        raise ValidationError("Unknown record type.")
    fields = fields.copy()
    stored_total = fields.pop("total_kcal", None)
    item = TYPES[fields["kind"]](**fields)
    if stored_total is not None:
        if (not isinstance(item, FoodEntry) or type(stored_total) not in (float, int)
                or not math.isclose(item.calories, stored_total, abs_tol=1e-8)):
            raise ValidationError("The saved calorie total does not match the food snapshot.")
    return item


def workout_streak(items, today):
    days = {check_date(item.date) for item in items if isinstance(item, WorkoutLog)}
    cursor = today if today in days else today - timedelta(days=1)
    count = 0
    while cursor in days:
        count += 1
        if cursor == date.min:
            break
        cursor -= timedelta(days=1)
    return count


def expense_totals(items, day):
    totals = {}
    for item in items:
        if isinstance(item, ExpenseEntry) and item.date == day:
            by_category = totals.setdefault(item.currency, {})
            by_category[item.category] = by_category.get(item.category, Decimal(0)) + Decimal(item.amount)
    return totals


def calorie_total(items, day):
    return sum(item.calories for item in items if isinstance(item, FoodEntry) and item.date == day)
