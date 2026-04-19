from __future__ import annotations

import random
from datetime import datetime

from faker import Faker
from sqlalchemy import delete
from sqlalchemy.exc import SQLAlchemyError

from stc.database import get_session
from stc.logger import Logger
from stc.models import Grade, Group, Student, Subject, Teacher

logger = Logger()

fake = Faker("en_US")
Faker.seed(42)
random.seed(42)

NUM_GROUPS = 3
NUM_TEACHERS_RANGE = (3, 5)
NUM_SUBJECTS_RANGE = (5, 8)
NUM_STUDENTS_RANGE = (30, 50)
MAX_GRADES_PER_STUDENT = 20


def _clear_tables(session) -> None:
    session.execute(delete(Grade))
    session.execute(delete(Student))
    session.execute(delete(Subject))
    session.execute(delete(Teacher))
    session.execute(delete(Group))
    session.flush()


def seed() -> None:
    fake.unique.clear()
    with get_session() as session:
        _clear_tables(session)

        groups = [Group(name=name) for name in ("F-21", "F-22", "F-23")[:NUM_GROUPS]]
        session.add_all(groups)
        session.flush()

        n_teachers = random.randint(*NUM_TEACHERS_RANGE)
        teachers = [
            Teacher(
                name=fake.first_name(),
                surname=fake.last_name(),
                email=fake.unique.email(),
            )
            for _ in range(n_teachers)
        ]
        session.add_all(teachers)
        session.flush()

        n_subjects = random.randint(*NUM_SUBJECTS_RANGE)
        subject_templates = [
            "Higher Mathematics",
            "Python Programming",
            "Database",
            "Web Development",
            "English Language",
            "Physics",
            "Economics",
        ]
        random.shuffle(subject_templates)
        subject_names: list[str] = []
        for i in range(n_subjects):
            if i < len(subject_templates):
                subject_names.append(subject_templates[i])
            else:
                subject_names.append(fake.catch_phrase()[:80])
        subjects = [
            Subject(name=name, teacher_id=teachers[i % len(teachers)].id)
            for i, name in enumerate(subject_names)
        ]
        session.add_all(subjects)
        session.flush()

        n_students = random.randint(*NUM_STUDENTS_RANGE)
        students: list[Student] = []
        for _ in range(n_students):
            g = random.choice(groups)
            students.append(
                Student(
                    name=fake.first_name(),
                    surname=fake.last_name(),
                    email=fake.unique.email(),
                    group_id=g.id,
                )
            )
        session.add_all(students)
        session.flush()

        subject_ids = [s.id for s in subjects]
        grades: list[Grade] = []
        for student in students:
            n_grades = random.randint(1, MAX_GRADES_PER_STUDENT)
            used_pairs: set[tuple[int, int]] = set()
            for _ in range(n_grades):
                subject_id = random.choice(subject_ids)
                key = (student.id, subject_id)
                if key in used_pairs:
                    continue
                used_pairs.add(key)
                graded_at = fake.date_time_between(
                    start_date="-2y",
                    end_date="now",
                )
                if graded_at > datetime.now():
                    graded_at = datetime.now()
                grades.append(
                    Grade(
                        student_id=student.id,
                        subject_id=subject_id,
                        value=random.randint(60, 100),
                        graded_at=graded_at,
                    )
                )
        session.add_all(grades)
        session.commit()


def main() -> None:
    try:
        seed()
    except SQLAlchemyError as exc:
        logger.error(f"Database error during seed: {exc}")
        raise


if __name__ == "__main__":
    main()
