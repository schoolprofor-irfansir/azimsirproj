from .database import Base
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Column, Integer, String, ForeignKey, Boolean, DateTime, Text, Float, Date, UniqueConstraint
from datetime import datetime
from sqlalchemy.dialects.postgresql import JSONB
import secrets

#admin table model
class Admin(Base):
    __tablename__ = "admin"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    hashed_pass: Mapped[str] = mapped_column(String)

#canteen admin table model
class CanteenAdmin(Base):
    __tablename__ = "canteenadmin"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    hashed_pass: Mapped[str] = mapped_column(String, nullable=False)

    user_canteen_admin = relationship(
        "Users",
        back_populates="canteen_admin"
    )

    canteen_items = relationship(
        "CanteenItem",
        back_populates="canteen_admin",
        cascade="all, delete-orphan"
    )

    weekly_schedules = relationship(
        "CanteenWeeklySchedule",
        back_populates="canteen_admin",
        cascade="all, delete-orphan"
    )

    windows = relationship(
        "CanteenWindow",
        back_populates="canteen_admin",
        cascade="all, delete-orphan"
    )

    purchases = relationship(
        "Purchase",
        back_populates="canteen_admin"
    )

    sessions = relationship(
        "CanteenSession",
        back_populates="canteen_admin",
        cascade="all, delete-orphan"
    )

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
    tokens: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        server_default="0"
    )  #current sandbox token balance
    qr_token: Mapped[str] = mapped_column(
        String,
        unique=True,
        nullable=False,
        default=lambda: secrets.token_urlsafe(32)
    )  #permanent opaque QR identity, generated once and never regenerated

    classroom = relationship(
        "Classes",
        back_populates="students"
    ) #junction relationship between student-class to simplify querying

    parents = relationship(
        "ParentStudent",
        back_populates="student"
    ) #junction relationship between student-parent to simplify querying

    payments = relationship(
        "Payment",
        back_populates="student"
    )

    purchases = relationship(
        "Purchase",
        back_populates="student"
    )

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

    payments = relationship(
        "Payment",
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

    canteen_admin_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("canteenadmin.id"),
        nullable=True
    )

    # the Users row of the Admin who created and owns this account (NULL for everyone except canteen admins)
    admin_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("users.id"),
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

    canteen_admin = relationship(
        "CanteenAdmin",
        back_populates="user_canteen_admin"
    )

    # self-referential: who created this account (canteen admins only)
    admin = relationship(
        "Users",
        foreign_keys=[admin_id],
        remote_side=[id],
        back_populates="canteen_admins"
    )

    canteen_admins = relationship(
        "Users",
        foreign_keys=[admin_id],
        back_populates="admin"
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
    link: Mapped[str | None] = mapped_column(String, nullable=True)

    recipient = relationship(
        "Users",
        back_populates="notifications"
    )
#canteen item table model
class CanteenItem(Base):
    __tablename__ = "canteenitem"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    canteen_admin_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("canteenadmin.id"),
        nullable=False
    )  #owner of this item
    name: Mapped[str] = mapped_column(String, nullable=False)
    price: Mapped[float] = mapped_column(Float, nullable=False)
    type: Mapped[str] = mapped_column(String, nullable=False)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    canteen_admin = relationship(
        "CanteenAdmin",
        back_populates="canteen_items"
    )

    window_items = relationship(
        "CanteenWindowItem",
        back_populates="item",
        cascade="all, delete-orphan"
    )

#recurring weekly template for canteen operating days
class CanteenWeeklySchedule(Base):
    __tablename__ = "canteenweeklyschedule"
    __table_args__ = (
        UniqueConstraint(
            "canteen_admin_id",
            "day_of_week",
            name="uq_weeklyschedule_admin_day"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    canteen_admin_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("canteenadmin.id"),
        nullable=False
    )
    day_of_week: Mapped[int] = mapped_column(Integer, nullable=False)  #0=Monday ... 6=Sunday
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    opening_time: Mapped[str] = mapped_column(String(5), nullable=False, default="11:00")
    closing_time: Mapped[str] = mapped_column(String(5), nullable=False, default="14:00")

    canteen_admin = relationship(
        "CanteenAdmin",
        back_populates="weekly_schedules"
    )

#an operating window on a specific date
class CanteenWindow(Base):
    __tablename__ = "canteenwindow"
    __table_args__ = (
        UniqueConstraint(
            "canteen_admin_id",
            "window_date",
            "opening_time",
            "closing_time",
            name="uq_window_admin_date_period"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    canteen_admin_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("canteenadmin.id"),
        nullable=False
    )
    window_date: Mapped[Date] = mapped_column(Date, nullable=False)
    opening_time: Mapped[str] = mapped_column(String(5), nullable=False)
    closing_time: Mapped[str] = mapped_column(String(5), nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False, default="scheduled")  #scheduled/open/closed
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    canteen_admin = relationship(
        "CanteenAdmin",
        back_populates="windows"
    )

    menu_items = relationship(
        "CanteenWindowItem",
        back_populates="window",
        cascade="all, delete-orphan"
    )

    session = relationship(
        "CanteenSession",
        back_populates="window",
        cascade="all, delete-orphan",
        uselist=False
    )

    purchases = relationship(
        "Purchase",
        back_populates="window"
    )

#items selected for a window, with a per-window selling price
class CanteenWindowItem(Base):
    __tablename__ = "canteenwindowitem"
    __table_args__ = (
        UniqueConstraint(
            "window_id",
            "item_id",
            name="uq_windowitem_window_item"
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    window_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("canteenwindow.id"),
        nullable=False
    )
    item_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("canteenitem.id"),
        nullable=False
    )
    selling_price: Mapped[float] = mapped_column(Float, nullable=False)
    item_name: Mapped[str] = mapped_column(String, nullable=False)  #snapshot of name at time of selection

    window = relationship(
        "CanteenWindow",
        back_populates="menu_items"
    )

    item = relationship(
        "CanteenItem",
        back_populates="window_items"
    )

#an operating session powering a window (one per window)
class CanteenSession(Base):
    __tablename__ = "canteensession"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    window_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("canteenwindow.id"),
        nullable=False,
        unique=True
    )
    canteen_admin_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("canteenadmin.id"),
        nullable=False
    )
    status: Mapped[str] = mapped_column(String, nullable=False, default="open")  #open/closed
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    ended_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    window = relationship(
        "CanteenWindow",
        back_populates="session"
    )

    canteen_admin = relationship(
        "CanteenAdmin",
        back_populates="sessions"
    )

    purchases = relationship(
        "Purchase",
        back_populates="session"
    )

#completed canteen purchase (cash or student-token payment)
class Purchase(Base):
    __tablename__ = "purchases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    purchase_id: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    request_id: Mapped[str] = mapped_column(String, unique=True, nullable=False)  #idempotency key from the operating screen
    student_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("students.id"),
        nullable=True
    )  #null for anonymous cash purchases
    canteen_admin_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("canteenadmin.id"),
        nullable=False
    )
    window_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("canteenwindow.id"),
        nullable=False
    )
    session_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("canteensession.id"),
        nullable=False
    )
    payment_method: Mapped[str] = mapped_column(String, nullable=False)  #CASH/TOKENS
    total_amount: Mapped[float] = mapped_column(Float, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False, default="COMPLETED")  #COMPLETED
    balance_before: Mapped[int | None] = mapped_column(Integer, nullable=True)  #token purchases only
    balance_after: Mapped[int | None] = mapped_column(Integer, nullable=True)  #token purchases only
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    student = relationship(
        "Student",
        back_populates="purchases"
    )

    canteen_admin = relationship(
        "CanteenAdmin",
        back_populates="purchases"
    )

    window = relationship(
        "CanteenWindow",
        back_populates="purchases"
    )

    session = relationship(
        "CanteenSession",
        back_populates="purchases"
    )

    items = relationship(
        "PurchaseItem",
        back_populates="purchase",
        cascade="all, delete-orphan"
    )

#line items of a completed purchase (name/price snapshotted at purchase time)
class PurchaseItem(Base):
    __tablename__ = "purchaseitems"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    purchase_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("purchases.id"),
        nullable=False
    )
    item_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("canteenitem.id"),
        nullable=False
    )
    item_name: Mapped[str] = mapped_column(String, nullable=False)  #snapshot
    quantity: Mapped[int] = mapped_column(Integer, nullable=False)
    unit_price: Mapped[float] = mapped_column(Float, nullable=False)  #window selling price at purchase time
    line_total: Mapped[float] = mapped_column(Float, nullable=False)

    purchase = relationship(
        "Purchase",
        back_populates="items"
    )

#sandbox wallet payment ticket (created by a parent, confirmed by the same parent after QR scan)
class Payment(Base):
    __tablename__ = "payments"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    payment_id: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    parent_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("parents.id"),
        nullable=False
    )
    student_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("students.id"),
        nullable=False
    )
    amount: Mapped[int] = mapped_column(Integer, nullable=False)  #integer amount; credits the same number of tokens
    status: Mapped[str] = mapped_column(String, nullable=False, default="PROCESSING")  #PROCESSING/COMPLETED/CANCELLED/FAILED
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    cancelled_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)

    parent = relationship(
        "Parent",
        back_populates="payments"
    )

    student = relationship(
        "Student",
        back_populates="payments"
    )
