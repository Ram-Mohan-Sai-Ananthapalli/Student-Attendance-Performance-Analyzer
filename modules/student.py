
"""Student records, validation, and JSON-backed student management."""

import re
from pathlib import Path

from modules.storage import DATA_DIR, DataStoreError, JsonFileStore


class Student:
    """A validated student record."""

    def __init__(
        self,
        student_id: str,
        student_name: str,
        age: int,
        gender: str,
        email: str,
        mobile: str,
        department: str,
        year: int,
    ) -> None:
        self.student_id = self.validate_student_id(student_id)
        self.student_name = self.validate_name(student_name)
        self.age = self.validate_integer(age, "Age", 1, 120)
        self.gender = self.validate_text(gender, "Gender")
        self.email = self.validate_email(email)
        self.mobile = self.validate_mobile(mobile)
        self.department = self.validate_text(department, "Department")

        # Admission year validation (e.g. 2025, 2026)
        self.year = self.validate_integer(year, "Year", 2000, 2100)

    @staticmethod
    def validate_student_id(value: str) -> str:
        student_id = str(value).strip().upper()
        if not re.fullmatch(r"[A-Z0-9][A-Z0-9_-]{1,19}", student_id):
            raise ValueError(
                "Student ID must be 2-20 letters, digits, '_' or '-'."
            )
        return student_id

    @staticmethod
    def validate_text(value: str, field_name: str) -> str:
        text = str(value).strip()
        if not text:
            raise ValueError(f"{field_name} cannot be empty.")
        return text

    @classmethod
    def validate_name(cls, value: str) -> str:
        name = cls.validate_text(value, "Student name")
        if not re.fullmatch(r"[A-Za-z][A-Za-z .'-]{0,59}", name):
            raise ValueError(
                "Name must contain 1-60 letters, spaces, apostrophes, or hyphens."
            )
        return name

    @staticmethod
    def validate_integer(
        value: int | str,
        field_name: str,
        minimum: int,
        maximum: int
    ) -> int:
        try:
            number = int(value)
        except (TypeError, ValueError) as error:
            raise ValueError(
                f"{field_name} must be a whole number."
            ) from error

        if not minimum <= number <= maximum:
            raise ValueError(
                f"{field_name} must be between {minimum} and {maximum}."
            )

        return number

    @staticmethod
    def validate_email(value: str) -> str:
        email = str(value).strip()
        pattern = (
            r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@"
            r"[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+$"
        )

        if not re.fullmatch(pattern, email):
            raise ValueError("Enter a valid email address.")

        return email

    @staticmethod
    def validate_mobile(value: str) -> str:
        mobile = str(value).strip()
        digits = re.sub(r"\D", "", mobile)

        if (
            not re.fullmatch(r"\+?[0-9][0-9()\-\s]{5,19}", mobile)
            or not 7 <= len(digits) <= 15
        ):
            raise ValueError(
                "Enter a valid mobile number containing 7-15 digits."
            )

        return mobile

    def to_dict(self) -> dict[str, str | int]:
        return {
            "student_id": self.student_id,
            "student_name": self.student_name,
            "age": self.age,
            "gender": self.gender,
            "email": self.email,
            "mobile": self.mobile,
            "department": self.department,
            "year": self.year,
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "Student":
        return cls(**data)


class StudentManager:
    """Manage student records stored in a JSON list."""

    def __init__(self, data_file: str | Path | None = None) -> None:
        self.store = JsonFileStore(data_file or DATA_DIR / "students.json")

    def _read_records(self) -> list[dict[str, object]]:
        records = self.store.read()

        if not isinstance(records, list):
            raise DataStoreError("Student data must be a JSON list.")

        if any(not isinstance(record, dict) for record in records):
            raise DataStoreError(
                "Every student record must be a JSON object."
            )

        return records

    def get_all_students(self) -> list[Student]:
        try:
            return [
                Student.from_dict(record)
                for record in self._read_records()
            ]
        except (TypeError, ValueError) as error:
            raise DataStoreError(
                f"Student data contains an invalid record: {error}"
            ) from error

    def search_student(self, student_id: str) -> Student | None:
        normalized_id = Student.validate_student_id(student_id)

        for student in self.get_all_students():
            if student.student_id == normalized_id:
                return student

        return None

    def add_student(self, student: Student) -> Student:
        if not isinstance(student, Student):
            raise TypeError("add_student expects a Student object.")

        records = self._read_records()

        if any(
            record.get("student_id") == student.student_id
            for record in records
        ):
            raise ValueError(
                f"Student ID {student.student_id} already exists."
            )

        records.append(student.to_dict())
        self.store.write(records)

        return student

    def update_student(
        self,
        student_id: str,
        **updates: object
    ) -> Student:
        current = self.search_student(student_id)

        if current is None:
            raise ValueError(
                f"Student ID {student_id} was not found."
            )

        updated_fields = current.to_dict()

        if "student_id" in updates:
            raise ValueError("Student ID cannot be changed.")

        updated_fields.update(updates)

        updated_student = Student(**updated_fields)

        records = self._read_records()

        for index, record in enumerate(records):
            if record.get("student_id") == current.student_id:
                records[index] = updated_student.to_dict()
                break

        self.store.write(records)

        return updated_student

    def delete_student(self, student_id: str) -> bool:
        normalized_id = Student.validate_student_id(student_id)

        records = self._read_records()

        remaining = [
            record
            for record in records
            if record.get("student_id") != normalized_id
        ]

        if len(remaining) == len(records):
            return False

        self.store.write(remaining)

        return True
