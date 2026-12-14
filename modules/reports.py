"""Text-based individual student report generation."""

from modules.attendance import AttendanceManager
from modules.marks import MarksManager
from modules.performance import PerformanceAnalyzer
from modules.student import StudentManager


class ReportGenerator:
    """Combine student, attendance, and academic data into a readable report."""

    def __init__(
        self,
        student_manager: StudentManager,
        attendance_manager: AttendanceManager,
        marks_manager: MarksManager,
    ) -> None:
        self.student_manager = student_manager
        self.attendance_manager = attendance_manager
        self.marks_manager = marks_manager

    def generate_report(self, student_id: str) -> str:
        student = self.student_manager.search_student(student_id)
        if student is None:
            raise ValueError(f"Student ID {student_id} was not found.")

        attendance = self.attendance_manager.get_summary(student.student_id)
        subjects = self.marks_manager.get_marks(student.student_id)
        performance = PerformanceAnalyzer.analyze_marks(subjects)
        if performance["average"] is None:
            status = "No marks recorded"
        elif performance["average"] < 60:
            status = "Needs Improvement"
        else:
            status = "Satisfactory"
        if attendance["total_classes"]:
            attendance_status = (
                "Below 75% minimum" if attendance["percentage"] < 75 else "Meets 75% minimum"
            )
        else:
            attendance_status = "No attendance recorded"

        lines = [
            "=" * 58,
            f"STUDENT REPORT: {student.student_name} ({student.student_id})",
            "=" * 58,
            "Student Details",
            f"  Name: {student.student_name}",
            f"  ID: {student.student_id}",
            f"  Age / Gender: {student.age} / {student.gender}",
            f"  Email: {student.email}",
            f"  Mobile: {student.mobile}",
            f"  Department / Year: {student.department} / {student.year}",
            "",
            "Attendance Summary",
            f"  Classes: {attendance['total_classes']}",
            f"  Present: {attendance['present_days']}",
            f"  Absent: {attendance['absent_days']}",
            f"  Attendance: {attendance['percentage']:.2f}%",
            f"  Status: {attendance_status}",
            "",
            "Subject-wise Marks",
        ]
        if subjects:
            lines.extend(f"  {subject}: {score:g}/100" for subject, score in sorted(subjects.items()))
        else:
            lines.append("  No marks recorded.")
        average = performance["average"]
        lines.extend(
            [
                f"  Total Marks: {performance['total']}",
                f"  Average: {average:.2f}%" if average is not None else "  Average: N/A",
                f"  Grade: {performance['grade']}",
                f"  Performance Status: {status}",
                "=" * 58,
            ]
        )
        return "\n".join(lines)