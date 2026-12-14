"""Academic performance calculations and student rankings."""

from collections.abc import Mapping

from modules.student import Student


class PerformanceAnalyzer:
    """Calculate averages, grades, and performance groupings."""

    @staticmethod
    def grade_for(average: float) -> str:
        if not 0 <= average <= 100:
            raise ValueError("Average must be between 0 and 100.")
        if average >= 90:
            return "A+"
        if average >= 80:
            return "A"
        if average >= 70:
            return "B"
        if average >= 60:
            return "C"
        if average >= 50:
            return "D"
        return "Fail"

    @classmethod
    def analyze_marks(cls, subjects: Mapping[str, int | float]) -> dict[str, int | float | str | None]:
        if not subjects:
            return {"total": 0, "average": None, "grade": "N/A"}
        scores = list(subjects.values())
        if any(not isinstance(score, (int, float)) or not 0 <= score <= 100 for score in scores):
            raise ValueError("Every subject mark must be a number between 0 and 100.")
        total = sum(scores)
        average = total / len(scores)
        return {"total": total, "average": average, "grade": cls.grade_for(average)}

    @classmethod
    def top_performers(
        cls,
        students: list[Student],
        marks_by_student: Mapping[str, Mapping[str, int | float]],
        limit: int = 3,
    ) -> list[tuple[Student, float]]:
        if limit < 1:
            raise ValueError("Limit must be at least 1.")
        scored_students = []
        for student in students:
            result = cls.analyze_marks(marks_by_student.get(student.student_id, {}))
            if result["average"] is not None:
                scored_students.append((student, float(result["average"])))
        return sorted(scored_students, key=lambda item: item[1], reverse=True)[:limit]

    @classmethod
    def students_needing_improvement(
        cls,
        students: list[Student],
        marks_by_student: Mapping[str, Mapping[str, int | float]],
        threshold: float = 60.0,
    ) -> list[tuple[Student, float]]:
        if not 0 <= threshold <= 100:
            raise ValueError("Improvement threshold must be between 0 and 100.")
        result = []
        for student in students:
            analysis = cls.analyze_marks(marks_by_student.get(student.student_id, {}))
            average = analysis["average"]
            if average is not None and average < threshold:
                result.append((student, float(average)))
        return sorted(result, key=lambda item: item[1])