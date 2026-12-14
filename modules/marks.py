"""Examination marks management with JSON persistence."""

from pathlib import Path

from modules.storage import DATA_DIR, DataStoreError, JsonFileStore
from modules.student import Student, StudentManager


class MarksManager:
    """Store one subject-to-score mapping for each student."""

    SUBJECTS = ("Python", "SQL", "Mathematics", "English", "Computer Science")

    def __init__(
        self,
        student_manager: StudentManager | None = None,
        data_file: str | Path | None = None,
    ) -> None:
        self.student_manager = student_manager
        self.store = JsonFileStore(data_file or DATA_DIR / "marks.json")

    def _read_records(self) -> list[dict[str, object]]:
        records = self.store.read()
        if not isinstance(records, list):
            raise DataStoreError("Marks data must be a JSON list.")
        if any(not isinstance(record, dict) for record in records):
            raise DataStoreError("Every marks record must be a JSON object.")
        return records

    def _validate_student(self, student_id: str) -> str:
        normalized_id = Student.validate_student_id(student_id)
        if self.student_manager is not None and self.student_manager.search_student(normalized_id) is None:
            raise ValueError(f"Student ID {normalized_id} was not found.")
        return normalized_id

    @classmethod
    def _validate_subject(cls, subject: str) -> str:
        for valid_subject in cls.SUBJECTS:
            if valid_subject.casefold() == str(subject).strip().casefold():
                return valid_subject
        options = ", ".join(cls.SUBJECTS)
        raise ValueError(f"Subject must be one of: {options}.")

    @staticmethod
    def _validate_score(score: int | float | str) -> int | float:
        try:
            numeric_score = float(score)
        except (TypeError, ValueError) as error:
            raise ValueError("Marks must be a number between 0 and 100.") from error
        if not 0 <= numeric_score <= 100:
            raise ValueError("Marks must be between 0 and 100.")
        return int(numeric_score) if numeric_score.is_integer() else numeric_score

    def set_mark(self, student_id: str, subject: str, score: int | float | str) -> dict[str, object]:
        normalized_id = self._validate_student(student_id)
        normalized_subject = self._validate_subject(subject)
        numeric_score = self._validate_score(score)
        records = self._read_records()
        record = next(
            (item for item in records if item.get("student_id") == normalized_id),
            None,
        )
        if record is None:
            record = {"student_id": normalized_id, "subjects": {}}
            records.append(record)
        subjects = record.get("subjects")
        if not isinstance(subjects, dict):
            raise DataStoreError(f"Subjects for {normalized_id} must be a JSON object.")
        subjects[normalized_subject] = numeric_score
        self.store.write(records)
        return {"student_id": normalized_id, "subjects": dict(subjects)}

    def get_marks(self, student_id: str) -> dict[str, int | float]:
        normalized_id = self._validate_student(student_id)
        for record in self._read_records():
            if record.get("student_id") == normalized_id:
                subjects = record.get("subjects")
                if not isinstance(subjects, dict):
                    raise DataStoreError(f"Subjects for {normalized_id} must be a JSON object.")
                return dict(subjects)
        return {}

    def get_all_marks(self) -> dict[str, dict[str, int | float]]:
        result: dict[str, dict[str, int | float]] = {}
        for record in self._read_records():
            student_id = record.get("student_id")
            subjects = record.get("subjects")
            if not isinstance(student_id, str) or not isinstance(subjects, dict):
                raise DataStoreError("Each marks record needs a student ID and a subjects object.")
            result[student_id] = dict(subjects)
        return result