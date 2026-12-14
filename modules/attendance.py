"""Attendance tracking and summary calculations."""

from datetime import date
from pathlib import Path

from modules.storage import DATA_DIR, DataStoreError, JsonFileStore
from modules.student import Student, StudentManager


class AttendanceManager:
    """Record and summarize daily student attendance."""

    def __init__(
        self,
        student_manager: StudentManager | None = None,
        data_file: str | Path | None = None,
    ) -> None:
        self.student_manager = student_manager
        self.store = JsonFileStore(data_file or DATA_DIR / "attendance.json")

    def _read_records(self) -> list[dict[str, str]]:
        records = self.store.read()
        if not isinstance(records, list):
            raise DataStoreError("Attendance data must be a JSON list.")
        if any(not isinstance(record, dict) for record in records):
            raise DataStoreError("Every attendance record must be a JSON object.")
        return records

    def _validate_student(self, student_id: str) -> str:
        normalized_id = Student.validate_student_id(student_id)
        if self.student_manager is not None and self.student_manager.search_student(normalized_id) is None:
            raise ValueError(f"Student ID {normalized_id} was not found.")
        return normalized_id

    @staticmethod
    def _validate_date(attendance_date: str | date) -> str:
        try:
            parsed_date = attendance_date if isinstance(attendance_date, date) else date.fromisoformat(attendance_date)
        except (TypeError, ValueError) as error:
            raise ValueError("Date must be a valid YYYY-MM-DD date.") from error
        return parsed_date.isoformat()

    def mark_attendance(
        self,
        student_id: str,
        status: str,
        attendance_date: str | date | None = None,
    ) -> dict[str, str]:
        normalized_id = self._validate_student(student_id)
        normalized_date = self._validate_date(attendance_date or date.today())
        normalized_status = str(status).strip().title()
        if normalized_status not in {"Present", "Absent"}:
            raise ValueError("Attendance status must be Present or Absent.")

        records = self._read_records()
        if any(
            record.get("student_id") == normalized_id and record.get("date") == normalized_date
            for record in records
        ):
            raise ValueError(f"Attendance is already recorded for {normalized_id} on {normalized_date}.")

        record = {"student_id": normalized_id, "date": normalized_date, "status": normalized_status}
        records.append(record)
        self.store.write(records)
        return record

    def get_attendance(self, student_id: str | None = None) -> list[dict[str, str]]:
        records = self._read_records()
        if student_id is None:
            return sorted(records, key=lambda record: (record.get("date", ""), record.get("student_id", "")))
        normalized_id = self._validate_student(student_id)
        return sorted(
            (record for record in records if record.get("student_id") == normalized_id),
            key=lambda record: record.get("date", ""),
        )

    def get_summary(self, student_id: str) -> dict[str, int | float]:
        records = self.get_attendance(student_id)
        present_days = sum(record.get("status") == "Present" for record in records)
        absent_days = sum(record.get("status") == "Absent" for record in records)
        total_classes = present_days + absent_days
        percentage = (present_days / total_classes * 100) if total_classes else 0.0
        return {
            "total_classes": total_classes,
            "present_days": present_days,
            "absent_days": absent_days,
            "percentage": percentage,
        }

    def students_below_threshold(
        self,
        students: list[Student] | None = None,
        threshold: float = 75.0,
    ) -> list[tuple[str, float]]:
        if not 0 <= threshold <= 100:
            raise ValueError("Attendance threshold must be between 0 and 100.")
        if students is None:
            if self.student_manager is None:
                raise ValueError("A StudentManager is required to list students below the threshold.")
            students = self.student_manager.get_all_students()
        below_threshold = []
        for student in students:
            summary = self.get_summary(student.student_id)
            if summary["total_classes"] > 0 and summary["percentage"] < threshold:
                below_threshold.append((student.student_id, float(summary["percentage"])))
        return below_threshold