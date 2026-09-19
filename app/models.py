from .database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, DateTime, Text
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB

#admin table model
class Admin(Base):
    __tablename__ = "admin"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    hashed_pass: Mapped[str] = mapped_column(String)

#student table model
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
    )  #signifies what class the student belongs to

    classroom = relationship(
        "Classes",
        back_populates="students"
    ) #junction relationship between student-class to simplify querying

    parents = relationship(
        "ParentStudent",
        back_populates="student"
    ) #junction relationship between student-parent to simplify querying

    permission_slips = relationship(
        "PermissionSlip",
        back_populates="student"
    )

    permission_boards = relationship(
        "PermissionBoard",
        back_populates="student"
    )

    user_student = relationship(
        "Users",
        back_populates="student"
    )

#parent table model
class Parent(Base):
    __tablename__ = "parents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    hashed_pass: Mapped[str] = mapped_column(String, nullable=False)
    username: Mapped[str] = mapped_column(String)
    relation: Mapped[str] = mapped_column(String, nullable=True) #nullable for now will later be fixed

    children = relationship(
        "ParentStudent",
        back_populates="parent"
    )

    permission_responses = relationship(
        "PermissionResp",
        back_populates="parent"
    )

    user_parent = relationship(
        "Users",
        back_populates="parent"
    )

#parent-student relationship junction table model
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

#class table model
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

    permission_slips = relationship(
        "PermissionSlip",
        back_populates="classroom"
    )

#teacher table model
class Teacher(Base):
    __tablename__ = "teachers"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    full_name: Mapped[str] = mapped_column(String, nullable=False)
    username: Mapped[str] = mapped_column(String)
    hashed_pass: Mapped[str] = mapped_column(String, nullable=False)
    role: Mapped[str] = mapped_column(String, default="teacher")

    assignments = relationship(
        "SubjectClass",
        back_populates="teacher"
    )

    permission_slips = relationship(
        "PermissionSlip",
        back_populates="teacher"
    )

    notice_requests = relationship(
        "NoticeRequest",
        back_populates="teachers_request"
    )

    permission_boards = relationship(
        "PermissionBoard",
        back_populates="teacher"
    )

    user_teacher = relationship(
        "Users",
        back_populates="teacher"
    )

#subjects table model
class Subjects(Base):
    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    subject_name: Mapped[str] = mapped_column(String, unique=True)

    classes = relationship(
        "SubjectClass",
        back_populates="subject",
        cascade="all, delete-orphan"
    )

#subject-class junction table model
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

#chapter table model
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

#notes table model
class Notes(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    filepath: Mapped[str] = mapped_column(String, unique=True)
    chapter_id: Mapped[int] = mapped_column(Integer, ForeignKey("chapter.id"))

    chapter = relationship(
        "Chapter",
        back_populates="notes"
    )

#ai content table model
class AIContent(Base):
    __tablename__ = "aicontent"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    chapter_id: Mapped[int] = mapped_column(Integer, ForeignKey("chapter.id"))

    worksheet_json = Column(JSONB, nullable=True)
    flashcard_json = Column(JSONB, nullable=True)

    worksheet_layout_json: Mapped[dict | None] = mapped_column(
        JSONB,
        nullable=True
    )

    which_chapter = relationship(
        "Chapter",
        back_populates="ai_content"
    )

    assignment = relationship(
        "Assignment",
        back_populates="aicontent"
    )

class Assignment(Base):
    __tablename__ = "assignments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ai_content_id: Mapped[int] = mapped_column(Integer, ForeignKey("aicontent.id"))
    chapter_id: Mapped[int] = mapped_column(Integer, ForeignKey("chapter.id"))
    student_id: Mapped[int] = mapped_column(Integer, ForeignKey("students.id"))
    teacher_id: Mapped[int] = mapped_column(Integer, ForeignKey("teachers.id"))
    assigned_at: Mapped[datetime | None] = mapped_column(DateTime, default=datetime.utcnow)
    status: Mapped[str] = mapped_column(String, default="pending")
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    submission_file: Mapped[str] = mapped_column(String, nullable=True)
    ai_feedback: Mapped[str] = mapped_column(String, default="pending")

    aicontent = relationship(
        "AIContent",
        back_populates="assignment"
    )

    chapter = relationship(
        "Chapter" 
    )

    student = relationship(
        "Student"
    )

    teacher = relationship(
        "Teacher"
    )


class NoticeRequest(Base):
    __tablename__ = "noticerequests"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    requested_by: Mapped[int] = mapped_column(Integer, ForeignKey("teachers.id"))
    requested_for: Mapped[int] = mapped_column(Integer, ForeignKey("students.id"), nullable=True)
    requested_content: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String, default="PENDING")
    requested_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    for_class: Mapped[bool] = mapped_column(Boolean, default=False)
    class_id: Mapped[int] = mapped_column(Integer, ForeignKey("class.id"), nullable=True)

    teachers_request = relationship(
        "Teacher",
        back_populates="notice_requests"
    )

    published_notices = relationship(
        "NoticeBoard",
        back_populates="notice_request"
    )

class NoticeBoard(Base):
    __tablename__ = "noticeboard"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    notice_request_id: Mapped[int] = mapped_column(
        ForeignKey("noticerequests.id"),
        nullable=False
    )

    published_by: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("teachers.id")
    )

    target_teacher: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("teachers.id"),
        nullable=True
    )

    target_student: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("students.id"),
        nullable=True
    )

    content: Mapped[str] = mapped_column(
        Text
    )

    published_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    notice_request = relationship(
        "NoticeRequest",
        back_populates="published_notices"
    )

class NoticeResponse(Base):
    __tablename__ = "noticeresponses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)

    publisher_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("teachers.id")
    )

    notice_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("noticeboard.id")
    )

    parent_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("parents.id")
    )

    student_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("students.id")
    )

    parent_comment: Mapped[str] = mapped_column(Text)

    commented_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    publisher = relationship("Teacher")
    notice = relationship("NoticeBoard")
    parent = relationship("Parent")
    student = relationship("Student")

class PermissionSlip(Base):
    __tablename__ = "permissionslip"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    created_by: Mapped[int] = mapped_column(Integer, ForeignKey("teachers.id"))
    content: Mapped[str] = mapped_column(Text, nullable=False)
    target_student: Mapped[int] = mapped_column(Integer, ForeignKey("students.id"), nullable=True)
    for_class: Mapped[bool] = mapped_column(Boolean, default=False)
    which_class: Mapped[int] = mapped_column(Integer, ForeignKey("class.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    teacher = relationship(
        "Teacher",
        back_populates="permission_slips"
    )

    student = relationship(
        "Student",
        back_populates="permission_slips"
    )

    classroom = relationship(
        "Classes",
        back_populates="permission_slips"
    )

    boards = relationship(
        "PermissionBoard",
        back_populates="permission_slip",
        cascade="all, delete-orphan"
    )

class PermissionBoard(Base):
    __tablename__ = "permissionboard"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True
    )

    target_stud: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("students.id")
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    teacher_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("teachers.id")
    )

    permission_slip_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("permissionslip.id")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    expiry: Mapped[datetime | None] = mapped_column(
        DateTime,
        nullable=True
    )

    user_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("users.id")
    )

    user = relationship(
        "Users",
        back_populates="permissionslip"
    )

    permission_slip = relationship(
        "PermissionSlip",
        back_populates="boards"
    )

    student = relationship(
        "Student",
        back_populates="permission_boards"
    )

    teacher = relationship(
        "Teacher",
        back_populates="permission_boards"
    )

    responses = relationship(
        "PermissionResp",
        back_populates="slip_obj",
        cascade="all, delete-orphan"
    )

class PermissionResp(Base):
    __tablename__ = "permissionresponses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    slip: Mapped[int] = mapped_column(Integer, ForeignKey("permissionboard.id"))
    response: Mapped[str] = mapped_column(String, default="WAITING FOR RESPONSE")
    responded_at: Mapped[datetime] = mapped_column(DateTime, default = datetime.utcnow)
    parent_id: Mapped[int] = mapped_column(Integer, ForeignKey("parents.id"))

    seen_at: Mapped[datetime|None] = mapped_column(DateTime, nullable=True)

    slip_obj = relationship(
        "PermissionBoard",
        back_populates="responses"
    )

    parent = relationship(
        "Parent",
        back_populates="permission_responses"
    )

class Users(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    role: Mapped[str] = mapped_column(String)
    student_id: Mapped[int] = mapped_column(
        Integer, 
        ForeignKey("students.id"),
        nullable=True
    )

    teacher_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("teachers.id"),
        nullable=True
    )

    parent_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("parents.id"),
        nullable=True
    )

    student = relationship(
        "Student",
        back_populates="user_student"
    )

    parent = relationship(
        "Parent",
        back_populates="user_parent"
    )

    teacher = relationship(
        "Teacher",
        back_populates="user_teacher"
    )

    notifications = relationship(
        "Notification",
        back_populates="recipient"
    )

    permissionslip = relationship(
        "PermissionBoard",
        back_populates="user"
    )

class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    recipient_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"))
    type: Mapped[String] = mapped_column(String)
    title: Mapped[str] = mapped_column(String, nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    seen_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    is_seen: Mapped[bool] = mapped_column(Boolean, default=False)

    recipient = relationship(
        "Users",
        back_populates="notifications"
    )