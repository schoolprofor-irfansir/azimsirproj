from .database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey, Boolean

class Admin(Base):
    __tablename__ = "admin"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    hashed_pass: Mapped[str] = mapped_column(String)

class Student(Base):
    __tablename__ = "students"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String)
    roll_no: Mapped[int] = mapped_column(Integer, nullable=False)
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    hashed_pass: Mapped[str] = mapped_column(String, nullable=False)
    class_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("class.id")
    )

    classroom = relationship(
        "Classes",
        back_populates="students"
    )

    parents = relationship(
        "ParentStudent",
        back_populates="student"
    )

class Parent(Base):
    __tablename__ = "parents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    hashed_pass: Mapped[str] = mapped_column(String, nullable=False)
    username: Mapped[str] = mapped_column(String)
    relation: Mapped[str] = mapped_column(String, nullable=True)

    children = relationship(
        "ParentStudent",
        back_populates="parent"
    )

class ParentStudent(Base):
    __tablename__ = "parentstudent"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("students.id"))
    parent_id: Mapped[int] = mapped_column(Integer, ForeignKey("parents.id"))

    student = relationship(
        "Student",
        back_populates="parents"
    )

    parent = relationship(
        "Parent",
        back_populates="children"
    )
 
class Classes(Base):
    __tablename__ = "class"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    class_name: Mapped[str] = mapped_column(String)

    students = relationship(
        "Student",
        back_populates="classroom",
        cascade="all, delete-orphan"
    )

    subjects = relationship(
        "SubjectClass",
        back_populates="classroom",
        cascade="all, delete-orphan"
    )


class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    username: Mapped[str] = mapped_column(String)
    hashed_pass: Mapped[str] = mapped_column(String, nullable=False)

    assignments = relationship(
        "SubjectClass",
        back_populates="teacher",
        cascade="all, delete-orphan"
    )

class Subjects(Base):
    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    subject_name: Mapped[str] = mapped_column(String, unique=True)

    classes = relationship(
        "SubjectClass",
        back_populates="subject",
        cascade="all, delete-orphan"
    )

class SubjectClass(Base):
    __tablename__ = "subjectclass"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    class_id: Mapped[int] = mapped_column(Integer, ForeignKey("class.id"))
    teacher_id: Mapped[int] = mapped_column(Integer, ForeignKey("teachers.id"), nullable=True)
    subject_id: Mapped[int] = mapped_column(Integer, ForeignKey("subjects.id"))

    teacher = relationship(
        "Teacher",
        back_populates="assignments"
    )

    subject = relationship(
        "Subjects",
        back_populates="classes"
    )

    classroom = relationship(
        "Classes",
        back_populates="subjects"
    )

    chapters = relationship(
        "Chapter",
        back_populates="subject_class",
        cascade="all, delete-orphan"
    )

class Chapter(Base):
    __tablename__ = "chapter"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    chapter_name: Mapped[str] = mapped_column(String)
    subject_class_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("subjectclass.id")
    )

    subject_class = relationship(
        "SubjectClass",
        back_populates="chapters"
    )

    is_finalized: Mapped[bool] = mapped_column(Boolean, default=False)

    generated_status: Mapped[str] = mapped_column(String, nullable=False, default="PENDING")

    notes = relationship(
        "Notes",
        back_populates="chapter",
        cascade="all, delete-orphan"
    )

    ai_content = relationship(
        "AIContent",
        back_populates="which_chapter",
        cascade="all, delete-orphan"
    )

class Notes(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    filepath: Mapped[str] = mapped_column(String, unique=True)
    chapter_id: Mapped[int] = mapped_column(Integer, ForeignKey("chapter.id"))

    chapter = relationship(
        "Chapter",
        back_populates="notes"
    )

class AIContent(Base):
    __tablename__ = "aicontent"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    marksheet: Mapped[str] = mapped_column(String)
    flashcard: Mapped[str] = mapped_column(String, nullable=True)
    chapter_id: Mapped[int] = mapped_column(Integer, ForeignKey("chapter.id"))

    which_chapter = relationship(
        "Chapter",
        back_populates="ai_content"
    )