# Student Attendance & Performance Analyser

A Python-based console application designed to manage student records, track daily attendance, analyse academic performance, and generate individual student reports using JSON file storage.

## 1. Problem Statement

Managing student attendance and academic marks manually can be difficult and time-consuming. Paper-based records also make it challenging to calculate attendance percentages and identify students who need academic support.

This project provides a simple console-based solution to maintain student information, record attendance, manage subject marks, and generate performance reports.

## 2. Project Objectives

- Maintain student records efficiently.
- Track daily student attendance.
- Store and manage subject-wise marks.
- Calculate attendance percentages and academic grades.
- Identify students with low attendance or academic performance.
- Generate individual student performance reports.
- Store data persistently using JSON files.

## 3. Key Features

- **Student Management:** Add, view, search, update, and delete student records.
- **Attendance Management:** Record daily Present/Absent status and view attendance history.
- **Attendance Analysis:** Calculate attendance percentages and identify students below 75%.
- **Marks Management:** Enter, update, and view subject-wise marks.
- **Performance Analysis:** Calculate total marks, average percentage, grades, and identify top performers.
- **Grade Calculation:** Automatically assign grades based on average marks.
- **Report Generation:** Generate individual student reports containing personal details, attendance, marks, and performance.
- **Data Persistence:** Store student information, attendance, and marks in JSON files.
- **Input Validation:** Validate student details and prevent invalid data entry.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python 3.10+ | Application development |
| JSON | Data storage |
| Regular Expressions | Input validation |
| OOP | Classes and objects |
| File Handling | Reading and writing data |
| Exception Handling | Managing errors |
| Git & GitHub | Version control |

## 5. Python Concepts Used

- Classes and Objects
- Constructors
- Encapsulation
- Functions and Methods
- Lists and Dictionaries
- Loops and Conditional Statements
- File Handling
- JSON Serialization and Deserialization
- Regular Expressions
- Exception Handling
- Modular Programming

## 6. Project Folder Structure

```text
Student-Attendance-Performance-Analyzer/
│
├── README.md
├── main.py
├── .gitignore
│
├── modules/
│   ├── __init__.py
│   ├── attendance.py
│   ├── marks.py
│   ├── performance.py
│   ├── reports.py
│   ├── storage.py
│   └── student.py
│
├── data/
│   ├── students.json
│   ├── attendance.json
│   └── marks.json
│
├── tests/
│   └── test_project.py
│
├── screenshots/
│   └── .gitkeep
│
├── requirements.txt
│
└── Student_Analyser_Presentation.pptx
```

## 7. Module Description

| File | Description |
|---|---|
| `main.py` | Main application and menu navigation |
| `modules/student.py` | Student information and CRUD operations |
| `modules/attendance.py` | Attendance recording and calculations |
| `modules/marks.py` | Subject-wise marks management |
| `modules/performance.py` | Performance analysis and grade calculation |
| `modules/reports.py` | Individual student report generation |
| `modules/storage.py` | JSON file storage and data handling |
| `tests/test_project.py` | Automated test cases |

## 8. Application Workflow

1. Start the application using the main Python file.
2. Add student details.
3. Record daily attendance.
4. Enter subject-wise marks.
5. Calculate attendance percentages.
6. Analyse academic performance and grades.
7. Generate individual student reports.
8. Exit the application.

All successful changes are saved in JSON files and remain available after restarting the application.

## 9. Grade Calculation

| Average Percentage | Grade |
|---|---|
| 90–100% | A+ |
| 80–89% | A |
| 70–79% | B |
| 60–69% | C |
| 50–59% | D |
| Below 50% | Fail |

Students with an average below 60% are identified as needing improvement.

The attendance warning threshold is 75%.

## 10. Installation and Setup

**Prerequisites**

- Python 3.10 or later
- Visual Studio Code (recommended)

**Step 1: Clone the repository**

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

**Step 2: Open the project folder**

```bash
cd Student-Attendance-Performance-Analyzer
```

**Step 3: Run the application**

```bash
python3 main.py
```

No third-party packages are required to run the application because it uses Python's standard library.

## 11. Run Automated Tests

Using Python's built-in unittest:

```bash
python3 -m unittest discover -s tests -v
```

Alternatively, if pytest is installed:

```bash
python3 -m pytest tests/ -v
```

The tests use temporary JSON files to avoid modifying the application's actual data.

## 12. Sample Console Output

```text
********* Welcome to Student Attendance & Performance Analyser *****

1. Add Student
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
13. Exit

Enter your choice:
```

## 13. Future Enhancements

- Export student reports to CSV and PDF.
- Add graphical dashboards for attendance and performance.
- Introduce date-range attendance analysis.
- Add semester and course management.
- Develop a web-based user interface.
- Introduce role-based access for administrators and teachers.

## 14. Project Information

**Project Name:** Student Attendance & Performance Analyser

**Project Type:** Console-Based Application

**Programming Language:** Python

**Data Storage:** JSON

**Architecture:** Modular Programming and Object-Oriented Programming

**Developer:** Ram Mohan Sai

---

*This project demonstrates practical Python programming, object-oriented concepts, data management, file handling, and modular application development.*