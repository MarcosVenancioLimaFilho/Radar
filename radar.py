import csv
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import time
import pygetwindow as gw

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "historico_radar.csv"
SUMMARY_PATH = BASE_DIR / "resumo_diario.txt"

MIN_SECONDS_TO_SAVE = 3
POLL_INTERVAL_SECONDS = 2

STUDY_KEYWORDS = (
    "visual studio code",
    "python",
    "estácio",
    "github",
    "postgres",
    "pgadmin",
    "sql",
    "udemy",
    "coursera",
    "youtube",
)

WORK_KEYWORDS = (
    "ciss",
    "saipos",
    "whatsapp",
    "remote desktop",
    "mstsc",
    "excel",
    "odbc",
    "nfe",
)


@dataclass
class ActivitySession:
    start_at: datetime
    end_at: datetime
    duration_seconds: int
    category: str
    window_title: str

    def to_csv_row(self) -> dict[str, str]:
        return {
            "date": self.start_at.strftime("%Y-%m-%d"),
            "start_time": self.start_at.strftime("%H:%M:%S"),
            "end_time": self.end_at.strftime("%H:%M:%S"),
            "duration_seconds": str(self.duration_seconds),
            "category": self.category,
            "window_title": self.window_title,
        }


def get_active_window_title() -> str:
    try:
        window = gw.getActiveWindow()
        if window is not None and window.title:
            return window.title.strip()
    except Exception:
        return "Window Read Error"
    return "Locked Screen / Desktop"


def classify_window(title: str) -> str:
    normalized = title.lower()
    if any(keyword in normalized for keyword in STUDY_KEYWORDS):
        return "STUDY"
    if any(keyword in normalized for keyword in WORK_KEYWORDS):
        return "WORK"
    return "OTHER"


def append_session_csv(session: ActivitySession, csv_path: Path) -> None:
    fieldnames = [
        "date",
        "start_time",
        "end_time",
        "duration_seconds",
        "category",
        "window_title",
    ]
    file_exists = csv_path.exists()

    with csv_path.open("a", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(session.to_csv_row())


def write_daily_summary(totals_by_category: dict[str, int], summary_path: Path) -> None:
    today = datetime.now().strftime("%Y-%m-%d")
    lines = [
        f"Radar de Disciplina - Resumo ({today})",
        "-" * 42,
    ]
    for category in ("STUDY", "WORK", "OTHER"):
        seconds = totals_by_category.get(category, 0)
        minutes = seconds / 60
        lines.append(f"{category:<8}: {seconds:5d}s ({minutes:6.1f} min)")

    summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_monitor() -> None:
    print("=== RADAR DE DISCIPLINA INICIADO ===")
    current_title = get_active_window_title()
    start_time = datetime.now()
    totals_by_category = {"STUDY": 0, "WORK": 0, "OTHER": 0}

    try:
        while True:
            time.sleep(POLL_INTERVAL_SECONDS)
            active_title = get_active_window_title()

            if active_title != current_title:
                end_time = datetime.now()
                duration = int((end_time - start_time).total_seconds())

                if duration >= MIN_SECONDS_TO_SAVE:
                    category = classify_window(current_title)
                    session = ActivitySession(
                        start_at=start_time,
                        end_at=end_time,
                        duration_seconds=duration,
                        category=category,
                        window_title=current_title,
                    )
                    totals_by_category[category] = (
                        totals_by_category.get(category, 0) + duration
                    )
                    append_session_csv(session, CSV_PATH)
                    write_daily_summary(totals_by_category, SUMMARY_PATH)
                    print(
                        f"[{session.start_at.strftime('%H:%M:%S')} -> "
                        f"{session.end_at.strftime('%H:%M:%S')}] "
                        f"({duration}s) [{category}] | {current_title}"
                    )

                current_title = active_title
                start_time = datetime.now()
    except KeyboardInterrupt:
        end_time = datetime.now()
        duration = int((end_time - start_time).total_seconds())
        if duration >= MIN_SECONDS_TO_SAVE:
            category = classify_window(current_title)
            session = ActivitySession(
                start_at=start_time,
                end_at=end_time,
                duration_seconds=duration,
                category=category,
                window_title=current_title,
            )
            totals_by_category[category] = (
                totals_by_category.get(category, 0) + duration
            )
            append_session_csv(session, CSV_PATH)
            write_daily_summary(totals_by_category, SUMMARY_PATH)

        print("\n=== MONITORAMENTO ENCERRADO ===")
        write_daily_summary(totals_by_category, SUMMARY_PATH)


if __name__ == "__main__":
    run_monitor()