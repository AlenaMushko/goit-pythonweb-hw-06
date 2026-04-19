from __future__ import annotations

from datetime import datetime
from typing import List

from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship,
    validates,
)


class Base(DeclarativeBase):
    pass


class Group(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)

    students: Mapped[List["Student"]] = relationship("Student", back_populates="group")

    @validates("name")
    def validate_name(self, key, value):
        if not value:
            raise ValueError("Group name cannot be empty")
        return value


class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    surname: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    group_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("groups.id", ondelete="RESTRICT"), nullable=False
    )

    group: Mapped["Group"] = relationship("Group", back_populates="students")
    grades: Mapped[List["Grade"]] = relationship("Grade", back_populates="student")

    @validates("name")
    def validate_name(self, key, value):
        if not value:
            raise ValueError("Student name cannot be empty")
        return value

    @validates("surname")
    def validate_surname(self, key, value):
        if not value:
            raise ValueError("Student surname cannot be empty")
        return value

    @validates("email")
    def validate_email(self, key, value):
        if not value:
            raise ValueError("Student email cannot be empty")
        return value

    @validates("group_id")
    def validate_group_id(self, key, value):
        if not value:
            raise ValueError("Student group ID cannot be empty")
        return value


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    surname: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)

    subjects: Mapped[List["Subject"]] = relationship(
        "Subject", back_populates="teacher"
    )

    @validates("name")
    def validate_name(self, key, value):
        if not value:
            raise ValueError("Teacher name cannot be empty")
        return value

    @validates("surname")
    def validate_surname(self, key, value):
        if not value:
            raise ValueError("Teacher surname cannot be empty")
        return value

    @validates("email")
    def validate_email(self, key, value):
        if not value:
            raise ValueError("Teacher email cannot be empty")
        return value


class Subject(Base):
    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(150), nullable=False)
    teacher_id: Mapped[int] = mapped_column(
        ForeignKey("teachers.id", ondelete="RESTRICT")
    )

    teacher: Mapped["Teacher"] = relationship("Teacher", back_populates="subjects")
    grades: Mapped[List["Grade"]] = relationship("Grade", back_populates="subject")

    @validates("name")
    def validate_name(self, key, value):
        if not value:
            raise ValueError("Subject name cannot be empty")
        return value


class Grade(Base):
    __tablename__ = "grades"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    student_id: Mapped[int] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"), nullable=False
    )
    subject_id: Mapped[int] = mapped_column(
        ForeignKey("subjects.id", ondelete="CASCADE"), nullable=False
    )
    value: Mapped[int] = mapped_column(Integer, nullable=False)
    graded_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)

    student: Mapped["Student"] = relationship("Student", back_populates="grades")
    subject: Mapped["Subject"] = relationship("Subject", back_populates="grades")

    @validates("value")
    def validate_value(self, key, value):
        if value is None:
            raise ValueError("Grade value cannot be empty")
        if value < 0 or value > 100:
            raise ValueError("Grade value must be between 0 and 100")
        return value

    @validates("graded_at")
    def validate_graded_at(self, key, value):
        if value is None:
            raise ValueError("Grade graded at cannot be empty")
        if value > datetime.now():
            raise ValueError("Grade graded at cannot be in the future")
        return value

    @validates("student_id")
    def validate_student_id(self, key, value):
        if not value:
            raise ValueError("Grade student cannot be empty")
        return value

    @validates("subject_id")
    def validate_subject_id(self, key, value):
        if not value:
            raise ValueError("Grade subject cannot be empty")
        return value
