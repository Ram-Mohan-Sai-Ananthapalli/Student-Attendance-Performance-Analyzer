"""Console entry point for Student Attendance & Performance Analyser."""

from datetime import date

from modules.attendance import AttendanceManager
from modules.marks import MarksManager
from modules.performance import PerformanceAnalyzer
from modules.reports import ReportGenerator
from modules.storage import DataStoreError, ensure_project_structure
from modules.student import Student, StudentManager

print()
print("********* Welcome to Student Attendance & Performance Analyser *****")
MENU = """\n1. Add Student
2. View All Students
3. Search Student
4. Update Student
5. Delete Student
6. Mark Attendance
7. View Attendance
8. Calculate Attendance Percentage
9. Enter Student Marks
10. View Student Marks
11. Calculate Performance & Grade
12. Generate Student Report
13. Exit"""


class AttendancePerformanceApp:
    """Coordinate console input and the application managers."""

    def __init__(self) -> None:
        ensure_project_structure()
        self.students = StudentManager()
        self.attendance = AttendanceManager(self.students)
        self.marks = MarksManager(self.students)
        self.reports = ReportGenerator(self.students, self.attendance, self.marks)

    @staticmethod
    def _input(prompt: str) -> str:
        value = input(prompt).strip()
        if not value:
            raise ValueError("Input cannot be empty.")
        return value

    @staticmethod
    def _print_student(student: Student) -> None:
        print(
            f"{student.student_id} | {student.student_name} | Age {student.age} | "
            f"{student.department} | Year {student.year} | {student.email} | {student.mobile}"
        )

    def add_student(self) -> None:
        student = Student(
            self._input("Student ID: "),
            self._input("Student name: "),
            self._input("Age: "),
            self._input("Gender: "),
            self._input("Email: "),
            self._input("Mobile: "),
            self._input("Department: "),
            self._input("Year: "),
        )
        self.students.add_student(student)
        print(f"Student {student.student_id} added successfully.")

    def view_all_students(self) -> None:
        students = self.students.get_all_students()
        if not students:
            print("No students found.")
            return
        for student in students:
            self._print_student(student)

    def search_student(self) -> None:
        student = self.students.search_student(self._input("Student ID: "))
        if student is None:
            print("Student not found.")
            return
        self._print_student(student)

    def update_student(self) -> None:
        student_id = self._input("Student ID to update: ")
        student = self.students.search_student(student_id)
        if student is None:
            print("Student not found.")
            return
        fields = student.to_dict()
        updates: dict[str, object] = {}
        for field in ("student_name", "age", "gender", "email", "mobile", "department", "year"):
            current_value = fields[field]
            value = input(f"{field.replace('_', ' ').title()} [{current_value}]: ").strip()
            if value:
                updates[field] = value
        updated = self.students.update_student(student_id, **updates)
        print(f"Student {updated.student_id} updated successfully.")

    def delete_student(self) -> None:
        student_id = self._input("Student ID to delete: ")
        if self.students.delete_student(student_id):
            print(f"Student {student_id.upper()} deleted.")
        else:
            print("Student not found.")

    def mark_attendance(self) -> None:
        student_id = self._input("Student ID: ")
        status = self._input("Status (Present/Absent): ")
        attendance_date = input(f"Date (YYYY-MM-DD) [{date.today().isoformat()}]: ").strip()
        record = self.attendance.mark_attendance(student_id, status, attendance_date or None)
        print(f"Attendance saved: {record['student_id']} - {record['status']} on {record['date']}.")

    def view_attendance(self) -> None:
        student_id = input("Student ID (leave blank for all): ").strip()
        records = self.attendance.get_attendance(student_id or None)
        if not records:
            print("No attendance records found.")
            return
        for record in records:
            print(f"{record['date']} | {record['student_id']} | {record['status']}")

    def calculate_attendance(self) -> None:
        student_id = self._input("Student ID: ")
        summary = self.attendance.get_summary(student_id)
        print(
            f"Classes: {summary['total_classes']} | Present: {summary['present_days']} | "
            f"Absent: {summary['absent_days']} | Attendance: {summary['percentage']:.2f}%"
        )
        if summary["total_classes"] and summary["percentage"] < 75:
            print("Warning: attendance is below 75%.")
        below_threshold = self.attendance.students_below_threshold()
        if below_threshold:
            print("Students below 75% attendance:")
            for below_id, percentage in below_threshold:
                print(f"  {below_id}: {percentage:.2f}%")

    def enter_marks(self) -> None:
        student_id = self._input("Student ID: ")
        if self.students.search_student(student_id) is None:
            raise ValueError(f"Student ID {student_id} was not found.")
        print("Subjects:", ", ".join(MarksManager.SUBJECTS))
        print("Enter a blank subject when finished.")
        while True:
            subject = input("Subject: ").strip()
            if not subject:
                break
            score = self._input("Marks (0-100): ")
            result = self.marks.set_mark(student_id, subject, score)
            print(f"{subject} marks saved for {result['student_id']}.")

    def view_marks(self) -> None:
        student_id = self._input("Student ID: ")
        subjects = self.marks.get_marks(student_id)
        if not subjects:
            print("No marks recorded.")
            return
        for subject, score in sorted(subjects.items()):
            print(f"{subject}: {score}/100")

    def calculate_performance(self) -> None:
        student_id = self._input("Student ID: ")
        student = self.students.search_student(student_id)
        if student is None:
            raise ValueError(f"Student ID {student_id} was not found.")
        analysis = PerformanceAnalyzer.analyze_marks(self.marks.get_marks(student_id))
        if analysis["average"] is None:
            print(f"No marks recorded for {student.student_name}.")
        else:
            print(
                f"{student.student_name}: Total {analysis['total']} | "
                f"Average {analysis['average']:.2f}% | Grade {analysis['grade']}"
            )
        students = self.students.get_all_students()
        marks_by_student = self.marks.get_all_marks()
        top_students = PerformanceAnalyzer.top_performers(students, marks_by_student)
        students_to_support = PerformanceAnalyzer.students_needing_improvement(
            students,
            marks_by_student,
        )
        print("Top performers:")
        if top_students:
            for ranked_student, average in top_students:
                print(f"  {ranked_student.student_name}: {average:.2f}%")
        else:
            print("  No marks recorded.")
        print("Students needing improvement (average below 60%):")
        if students_to_support:
            for student_to_support, average in students_to_support:
                print(f"  {student_to_support.student_name}: {average:.2f}%")
        else:
            print("  None.")

    def generate_report(self) -> None:
        print(self.reports.generate_report(self._input("Student ID: ")))

    def run(self) -> None:
        actions = {
            "1": self.add_student,
            "2": self.view_all_students,
            "3": self.search_student,
            "4": self.update_student,
            "5": self.delete_student,
            "6": self.mark_attendance,
            "7": self.view_attendance,
            "8": self.calculate_attendance,
            "9": self.enter_marks,
            "10": self.view_marks,
            "11": self.calculate_performance,
            "12": self.generate_report,
        }
        while True:
            print(MENU)
            choice = input("Enter your choice: ").strip()
            if choice == "13":
                print("Thank you for using Student Attendance & Performance Analyser.")
                return
            action = actions.get(choice)
            if action is None:
                print("Invalid menu choice. Enter a number from 1 to 13.")
                continue
            try:
                action()
            except (ValueError, DataStoreError, OSError) as error:
                print(f"Error: {error}")


def main() -> None:
    try:
        AttendancePerformanceApp().run()
    except (DataStoreError, OSError) as error:
        print(f"Application could not start: {error}")


if __name__ == "__main__":
    main()