"""Unit tests for the Student Attendance & Performance Analyser."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from modules.attendance import AttendanceManager
from modules.marks import MarksManager
from modules.performance import PerformanceAnalyzer
from modules.reports import ReportGenerator
from modules import storage
from modules.student import Student, StudentManager


class ProjectTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.data_directory = Path(self.temporary_directory.name)
        self.student_manager = StudentManager(self.data_directory / "students.json")
        self.attendance_manager = AttendanceManager(
            self.student_manager,
            self.data_directory / "attendance.json",
        )
        self.marks_manager = MarksManager(
            self.student_manager,
            self.data_directory / "marks.json",
        )

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    @staticmethod
    def make_student(student_id: str = "S001", **updates: object) -> Student:
        details: dict[str, object] = {
            "student_id": student_id,
            "student_name": "Asha Patel",
            "age": 20,
            "gender": "Female",
            "email": "asha@example.com",
            "mobile": "+1 555 123 4567",
            "department": "Computer Science",
            "year": 2025,
        }
        details.update(updates)
        return Student(**details)

    def test_add_and_search_student(self) -> None:
        student = self.student_manager.add_student(self.make_student())
        found = self.student_manager.search_student("s001")
        self.assertIsNotNone(found)
        self.assertEqual(found.to_dict(), student.to_dict())
        self.assertEqual(len(self.student_manager.get_all_students()), 1)

    def test_duplicate_student_id_is_rejected(self) -> None:
        self.student_manager.add_student(self.make_student())
        with self.assertRaisesRegex(ValueError, "already exists"):
            self.student_manager.add_student(self.make_student(student_id="s001"))

    def test_update_and_delete_student(self) -> None:
        self.student_manager.add_student(self.make_student())
        updated = self.student_manager.update_student("S001", department="Mathematics")
        self.assertEqual(updated.department, "Mathematics")
        self.assertTrue(self.student_manager.delete_student("S001"))
        self.assertIsNone(self.student_manager.search_student("S001"))

    def test_attendance_summary_and_duplicate_date(self) -> None:
        self.student_manager.add_student(self.make_student())
        self.attendance_manager.mark_attendance("S001", "present", "2026-01-01")
        self.attendance_manager.mark_attendance("S001", "Absent", "2026-01-02")
        summary = self.attendance_manager.get_summary("S001")
        self.assertEqual(summary, {
            "total_classes": 2,
            "present_days": 1,
            "absent_days": 1,
            "percentage": 50.0,
        })
        with self.assertRaisesRegex(ValueError, "already recorded"):
            self.attendance_manager.mark_attendance("S001", "Present", "2026-01-01")
        self.assertEqual(self.attendance_manager.students_below_threshold(), [("S001", 50.0)])

    def test_attendance_rejects_invalid_date_and_unknown_student(self) -> None:
        self.student_manager.add_student(self.make_student())
        with self.assertRaisesRegex(ValueError, "YYYY-MM-DD"):
            self.attendance_manager.mark_attendance("S001", "Present", "2026-02-30")
        with self.assertRaisesRegex(ValueError, "not found"):
            self.attendance_manager.mark_attendance("S999", "Present", "2026-01-01")

    def test_marks_validation_and_update(self) -> None:
        self.student_manager.add_student(self.make_student())
        self.marks_manager.set_mark("S001", "python", 75)
        self.marks_manager.set_mark("S001", "Python", 88.5)
        self.assertEqual(self.marks_manager.get_marks("S001"), {"Python": 88.5})
        with self.assertRaisesRegex(ValueError, "between 0 and 100"):
            self.marks_manager.set_mark("S001", "SQL", 101)
        with self.assertRaisesRegex(ValueError, "not found"):
            self.marks_manager.set_mark("S999", "SQL", 80)
        with self.assertRaisesRegex(ValueError, "Subject must"):
            self.marks_manager.set_mark("S001", "History", 80)

    def test_grade_calculations_and_empty_marks(self) -> None:
        expected_grades = {
            95: "A+",
            85: "A",
            75: "B",
            65: "C",
            55: "D",
            49: "Fail",
        }
        for average, grade in expected_grades.items():
            with self.subTest(average=average):
                self.assertEqual(PerformanceAnalyzer.grade_for(average), grade)
        self.assertEqual(
            PerformanceAnalyzer.analyze_marks({"Python": 80, "SQL": 100}),
            {"total": 180, "average": 90.0, "grade": "A+"},
        )
        self.assertEqual(
            PerformanceAnalyzer.analyze_marks({}),
            {"total": 0, "average": None, "grade": "N/A"},
        )

    def test_performance_groups_and_student_report(self) -> None:
        top_student = self.student_manager.add_student(self.make_student())
        support_student = self.student_manager.add_student(
            self.make_student("S002", student_name="Ben Lee", email="ben@example.com")
        )
        self.marks_manager.set_mark("S001", "Python", 95)
        self.marks_manager.set_mark("S002", "Python", 45)
        marks_by_student = self.marks_manager.get_all_marks()

        self.assertEqual(
            PerformanceAnalyzer.top_performers([top_student, support_student], marks_by_student),
            [(top_student, 95.0), (support_student, 45.0)],
        )
        self.assertEqual(
            PerformanceAnalyzer.students_needing_improvement(
                [top_student, support_student],
                marks_by_student,
            ),
            [(support_student, 45.0)],
        )

        report = ReportGenerator(
            self.student_manager,
            self.attendance_manager,
            self.marks_manager,
        ).generate_report("S001")
        self.assertIn("Subject-wise Marks", report)
        self.assertIn("Python: 95/100", report)
        self.assertIn("Grade: A+", report)

    def test_invalid_student_fields_are_rejected(self) -> None:
        with self.assertRaisesRegex(ValueError, "valid email"):
            self.make_student(email="not-an-email")
        with self.assertRaisesRegex(ValueError, "valid mobile"):
            self.make_student(mobile="123")
        with self.assertRaisesRegex(ValueError, "Student ID"):
            self.make_student(student_id=" ")

    def test_json_data_persists_after_reopening_managers(self) -> None:
        self.student_manager.add_student(self.make_student())
        self.attendance_manager.mark_attendance("S001", "Present", "2026-03-01")
        self.marks_manager.set_mark("S001", "SQL", 91)

        reopened_students = StudentManager(self.data_directory / "students.json")
        reopened_attendance = AttendanceManager(
            reopened_students,
            self.data_directory / "attendance.json",
        )
        reopened_marks = MarksManager(reopened_students, self.data_directory / "marks.json")
        self.assertEqual(reopened_students.search_student("S001").student_name, "Asha Patel")
        self.assertEqual(reopened_attendance.get_summary("S001")["percentage"], 100.0)
        self.assertEqual(reopened_marks.get_marks("S001"), {"SQL": 91})

        stored_records = json.loads((self.data_directory / "students.json").read_text())
        self.assertEqual(stored_records[0]["student_id"], "S001")

    def test_combined_data_file_is_migrated_to_separate_files(self) -> None:
        legacy_data = {
            "students": [{"student_id": "S001"}],
            "attendance": [{"student_id": "S001", "status": "Present"}],
            "marks": [{"student_id": "S001", "subjects": {"Python": 90}}],
        }
        with tempfile.TemporaryDirectory() as temporary_directory:
            project_directory = Path(temporary_directory)
            data_directory = project_directory / "data"
            data_directory.mkdir()
            combined_file = data_directory / "student_data.json"
            combined_file.write_text(json.dumps(legacy_data))
            separate_files = {
                collection: data_directory / f"{collection}.json"
                for collection in legacy_data
            }

            with (
                patch.object(storage, "PROJECT_DIR", project_directory),
                patch.object(storage, "DATA_DIR", data_directory),
                patch.object(storage, "DATA_FILES", separate_files),
                patch.object(storage, "COMBINED_DATA_FILE", combined_file),
            ):
                storage.ensure_project_structure()

            for collection, data_file in separate_files.items():
                self.assertEqual(json.loads(data_file.read_text()), legacy_data[collection])
            self.assertFalse(combined_file.exists())


if __name__ == "__main__":
    unittest.main()