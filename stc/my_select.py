from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.sql import func

from stc.logger import Logger
from stc.models import Grade, Group, Student, Subject, Teacher

logger = Logger()

_LOG_RULE = "-" * 50


def select_1(session: Session):
    """Find the 5 students with the highest average scores in all subjects."""
    logger.info(
        f"{_LOG_RULE}\n"
        "Find the 5 students with the highest average scores in all subjects.",
        title="select_1",
    )
    avg_value = func.avg(Grade.value)
    stmt = (
        select(
            Student.id,
            (Student.name + " " + Student.surname).label("full_name"),
            func.round(avg_value, 2).label("average_score"),
        )
        .join(Grade, Grade.student_id == Student.id)
        .group_by(Student.id)
        .order_by(avg_value.desc())
        .limit(5)
    )
    rows = session.execute(stmt).all()
    if not rows:
        logger.warning(
            "No students with grades to rank (missing grades or empty database)."
        )
        return rows
    for row in rows:
        logger.info(
            f"id={row.id} | {row.full_name} | average score={row.average_score}"
        )
    return rows


def select_2(session: Session, subject_id: int = 1):
    """Find the student with the highest GPA in a particular subject."""
    logger.info(
        f"{_LOG_RULE}\n"
        f"Find the student with the highest GPA in subject id={subject_id}.",
        title="select_2",
    )
    avg_value = func.avg(Grade.value)
    stmt = (
        select(
            Student.id,
            (Student.name + " " + Student.surname).label("full_name"),
            func.round(avg_value, 2).label("average_score"),
        )
        .join(Grade, Grade.student_id == Student.id)
        .where(Grade.subject_id == subject_id)
        .group_by(Student.id)
        .order_by(avg_value.desc())
    )
    rows = session.execute(stmt).first()

    if rows:
        logger.info(
            f"Student: {rows.full_name} for subject {subject_id} | Average score: {rows.average_score}"
        )
        return rows
    else:
        logger.warning(f"No student with grades found for subject id={subject_id}.")
        return None


def select_3(session: Session, subject_id: int = 1):
    """Find the average score in groups in a specific subject."""
    logger.info(
        f"{_LOG_RULE}\n"
        f"Find the average score in groups in subject id={subject_id}.",
        title="select_3",
    )
    avg_value = func.avg(Grade.value)
    stmt = (
        select(
            Group.id,
            Group.name,
            func.round(avg_value, 2).label("average_score"),
        )
        .join(Student, Student.group_id == Group.id)
        .join(Grade, Grade.student_id == Student.id)
        .where(Grade.subject_id == subject_id)
        .group_by(Group.id)
        .order_by(Group.id)
    )
    rows = session.execute(stmt).all()
    if not rows:
        logger.warning(
            f"No grade data for subject id={subject_id} (averages per group are empty)."
        )
        return rows
    for row in rows:
        logger.info(
            f"group id={row.id} | {row.name} | subject_id={subject_id} | "
            f"average score={row.average_score}"
        )
    return rows


def select_4(session: Session):
    """Find the average score on the stream (across the entire grade table)."""
    logger.info(
        f"{_LOG_RULE}\n"
        "Find the average score on the stream (across the entire grade table).",
        title="select_4",
    )
    stmt = select(func.round(func.avg(Grade.value), 2))
    overall = session.scalar(stmt)
    if overall is None:
        logger.warning("No grades in the database; cannot compute average.")
    else:
        logger.info(f"Average score on the stream (grades): {overall}")
    return overall


def select_5(session: Session, teacher_id: int = 1):
    """Find out what courses a certain teacher teaches."""
    logger.info(
        f"{_LOG_RULE}\n" f"Find out what courses teacher id={teacher_id} teaches.",
        title="select_5",
    )
    teacher = session.get(Teacher, teacher_id)
    if teacher is None:
        logger.warning(f"Teacher with id={teacher_id} not found.")
        return []
    subjects = teacher.subjects
    if not subjects:
        logger.warning(
            f"Teacher id={teacher_id} ({teacher.name} {teacher.surname}) "
            "has no subjects assigned."
        )
        return []
    logger.info(f"Teacher: {teacher.name} {teacher.surname} teaches subjects:")
    for subject in subjects:
        logger.info(f" - {subject.name}")
    return list(subjects)


def select_6(session: Session, group_id: int = 1):
    """Find a list of students in a specific group."""
    logger.info(
        f"{_LOG_RULE}\n" f"Find a list of students in group id={group_id}.",
        title="select_6",
    )
    stmt = select(Student).where(Student.group_id == group_id)
    students = session.scalars(stmt).all()
    if not students:
        logger.warning(f"No students found for group id={group_id}.")
        return students
    logger.info(f"Students in group {group_id}:")
    for student in students:
        logger.info(f" - {student.id} | {student.name} {student.surname}")
    return students


def select_7(session: Session, group_id: int = 1, subject_id: int = 1):
    """Find the grades of students in a particular group in a specific subject."""
    logger.info(
        f"{_LOG_RULE}\n"
        f"Find the grades of students in group id={group_id} in subject id={subject_id}.",
        title="select_7",
    )
    stmt = (
        select(Grade, Student)
        .join(Student, Grade.student_id == Student.id)
        .where(Student.group_id == group_id, Grade.subject_id == subject_id)
        .order_by(Student.surname, Student.name)
    )
    rows = session.execute(stmt).all()
    if not rows:
        logger.warning(
            f"No grades for group id={group_id} and subject id={subject_id}."
        )
        return []
    logger.info(
        f"Grades of students in group id={group_id} in subject id={subject_id}:"
    )
    for grade, student in rows:
        logger.info(f"  {student.name} {student.surname} | grade={grade.value}")
    return [g for g, _ in rows]


def select_8(session: Session, teacher_id: int = 1):
    """Find the average score that a certain teacher gives in his subjects."""
    logger.info(
        f"{_LOG_RULE}\n"
        f"Find the average score that teacher id={teacher_id} gives in his subjects.",
        title="select_8",
    )
    avg_value = func.avg(Grade.value)
    stmt = (
        select(func.round(avg_value, 2).label("average_score"))
        .join(Subject, Grade.subject_id == Subject.id)
        .join(Teacher, Subject.teacher_id == Teacher.id)
        .where(Teacher.id == teacher_id)
    )
    average_score = session.scalar(stmt)
    if average_score is None:
        logger.warning(
            f"No grades for subjects taught by teacher id={teacher_id}; "
            "average is undefined."
        )
    else:
        logger.info(f"Average score for teacher id={teacher_id}: {average_score}")
    return average_score


def select_9(session: Session, student_id: int = 1):
    """Find a list of courses a specific student is taking."""
    logger.info(
        f"{_LOG_RULE}\n"
        f"Find a list of courses a specific student id={student_id} is taking.",
        title="select_9",
    )
    student = session.get(Student, student_id)
    if student is None:
        logger.warning(f"Student with id={student_id} not found.")
        return []
    stmt = (
        select(Subject)
        .join(Grade, Grade.subject_id == Subject.id)
        .where(Grade.student_id == student_id)
        .distinct()
        .order_by(Subject.name)
    )
    subjects = session.scalars(stmt).all()
    logger.info(f"Student: {student.name} {student.surname} is taking subjects:")
    if not subjects:
        logger.warning(f"Student id={student_id} has no grades (no subjects yet).")
    for subject in subjects:
        logger.info(f" - {subject.name}")
    return list(subjects)


def select_10(session: Session, student_id: int = 1, teacher_id: int = 1):
    """A list of courses taught by a particular teacher to a particular student."""
    logger.info(
        f"{_LOG_RULE}\n"
        f"A list of courses taught by teacher id={teacher_id} to student id={student_id}.",
        title="select_10",
    )
    student = session.get(Student, student_id)
    if student is None:
        logger.warning(f"Student with id={student_id} not found.")
        return []
    teacher = session.get(Teacher, teacher_id)
    if teacher is None:
        logger.warning(f"Teacher with id={teacher_id} not found.")
        return []
    stmt = (
        select(Subject)
        .join(Grade, Grade.subject_id == Subject.id)
        .join(Teacher, Subject.teacher_id == Teacher.id)
        .where(Grade.student_id == student_id, Teacher.id == teacher_id)
        .distinct()
        .order_by(Subject.name)
    )
    subjects = session.scalars(stmt).all()
    logger.info(
        f"Subjects taught by teacher id={teacher_id} to student id={student_id}:"
    )
    if not subjects:
        logger.warning(
            f"No matching grades: student id={student_id} has no grades from "
            f"teacher id={teacher_id}'s subjects."
        )
    for subject in subjects:
        logger.info(f" - {subject.name}")
    return list(subjects)


def select_11(session: Session, student_id: int = 1, teacher_id: int = 1):
    """The average grade that a particular teacher will give to a particular student."""
    logger.info(
        f"{_LOG_RULE}\n"
        f"The average grade that teacher id={teacher_id} will give to student id={student_id}.",
        title="select_11",
    )
    avg_value = func.avg(Grade.value)
    stmt = (
        select(func.round(avg_value, 2).label("average_grade"))
        .join(Subject, Grade.subject_id == Subject.id)
        .join(Teacher, Subject.teacher_id == Teacher.id)
        .where(Grade.student_id == student_id, Teacher.id == teacher_id)
    )
    average_grade = session.scalar(stmt)
    if average_grade is None:
        logger.warning(
            f"No grades for student id={student_id} in subjects taught by "
            f"teacher id={teacher_id}; "
            "average is undefined."
        )
    else:
        logger.info(
            f"Average grade for student id={student_id} from teacher "
            f"id={teacher_id}: {average_grade}"
        )
    return average_grade


def select_12(session: Session, group_id: int = 1, subject_id: int = 1):
    """The grades of students in a particular group in a particular subject in the last lesson."""
    logger.info(
        f"{_LOG_RULE}\n"
        f"The grades of students in a particular group in a particular subject in the last lesson.",
        title="select_12",
    )
    stmt_last_lesson = (
        select(func.max(Grade.graded_at))
        .join(Student, Grade.student_id == Student.id)
        .where(Student.group_id == group_id, Grade.subject_id == subject_id)
    )
    last_lesson = session.scalar(stmt_last_lesson)
    if last_lesson is None:
        logger.warning(
            f"No grades for group id={group_id} and subject id={subject_id}; "
            "cannot determine the last lesson."
        )
        return []

    stmt = (
        select(Grade, Student)
        .join(Student, Grade.student_id == Student.id)
        .join(Group, Student.group_id == Group.id)
        .join(Subject, Grade.subject_id == Subject.id)
        .where(
            Group.id == group_id,
            Subject.id == subject_id,
            Grade.graded_at == last_lesson,
        )
        .order_by(Student.id)
    )
    rows = session.execute(stmt).all()
    if not rows:
        logger.warning(
            f"No grades for group id={group_id} and subject id={subject_id} in the last lesson."
        )
        return []
    logger.info(
        f"Grades of students in group id={group_id} in subject id={subject_id} in the last lesson:"
    )
    for grade, student in rows:
        logger.info(f"  {student.name} {student.surname} | grade={grade.value}")
    return [grade for grade, _ in rows]
