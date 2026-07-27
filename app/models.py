from .database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, ForeignKey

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
    class_id: Mapped[int] = mapped_column(Integer, ForeignKey("class.id"))

class Classes(Base):
    __tablename__ = "class"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    class_name: Mapped[str] = mapped_column(String)
    teachers = relationship(
        "TeacherClass",
        back_populates="classroom"
    )

class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    username: Mapped[str] = mapped_column(String)
    hashed_pass: Mapped[str] = mapped_column(String, nullable=False)
    classes = relationship(
        "TeacherClass",
        back_populates="teacher",
        cascade="all, delete-orphan"
    )

class TeacherClass(Base):
    __tablename__ = "teacherclass"
    teacher_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("teachers.id"),
        primary_key=True
    )
    class_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("class.id"),
        primary_key=True
    )
    subject: Mapped[str] = mapped_column(String)

    teacher = relationship(
        "Teacher",
        back_populates="classes"
    )

    classroom = relationship(
        "Classes",
        back_populates="teachers"
    )