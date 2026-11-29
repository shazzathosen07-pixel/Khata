# Khata

*Your life, one page at a time.*

Khata is an offline desktop notebook built with Python and Tkinter. It brings study deadlines, work shifts, expenses, workouts and meals into one place.

## Run locally

Install Python 3.10 or newer with Tkinter support. Clone or download this repository, open a terminal in the folder containing `main.py`, and run the command for your system.

| System | Command |
| --- | --- |
| macOS or Linux | `python3 main.py` |
| Windows | `py -3 main.py` |

The application uses the Python standard library. To check Tkinter on macOS or Linux, run `python3 -m tkinter`.

## Features

- **Education and Work** — Manage assignments, exams, notes, shifts and tutoring sessions. Track deadlines and receive reminders while Khata is open.
- **Daily Life** — Set goals, log workouts, follow your streak and track spending by category. KRW and BDT each have their own totals.
- **Food log** — Search 50 foods, enter the weight eaten in grams and calculate daily calorie totals. Each food includes preparation and source notes. Some values are recipe estimates. Personal foods can be saved for reuse.
- **Home and Customize** — View what is due today and choose your display name, accent colour, currency and reminder preferences.

## Source files

| File | Responsibility |
| --- | --- |
| `main.py` | Tkinter screens, forms, navigation and reminder scheduling |
| `models.py` | Record classes, validation and calculations |
| `data.py` | Local storage, form presets and the built-in food catalogue |

On first launch, Khata creates a `data/` folder beside the source files. The included Git ignore rules keep local records, personal foods and preferences out of version control.
