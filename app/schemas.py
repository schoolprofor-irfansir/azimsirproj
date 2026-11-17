from pydantic import BaseModel, ConfigDict, Field
from datetime import datetime, date
from typing import Optional, Literal

#response for login
class LoginRequest(BaseModel):
    role: str
    username: str
    password: str

#create a canteen admin account (admin only)
class CanteenAdminCreate(BaseModel):
    username: str
    password: str

class ClassResponse(BaseModel):
    id: int
    class_name: str

    model_config = {
        "from_attributes":True
    }

class CreateClassRequest(BaseModel):
    class_name: str
    subjects: list[int]

class StudentResponse(BaseModel):
    id:int
    roll_no: int
    full_name: str

class CreateStudentRequest(BaseModel):
    full_name: str
    roll_no: int
    username: str
    password: str
    parent_name: str
    parent_username: str
    parent_password: str

class UpdateStudentRequest(BaseModel):
    full_name: str
    roll_no: int
    username: str

class TeacherAssignmentResponse(BaseModel):
    class_name: str
    subject: str

class TeacherResponse(BaseModel):
    id: int
    username: str
    full_name: str
    assignments: list[TeacherAssignmentResponse]

class TeacherAssignment(BaseModel):
    class_id: int
    subject_id: int

class CreateTeacherRequest(BaseModel):
    full_name: str
    username: str
    role: Literal["teacher","supervisor"]
    password: str

    assignments: list[TeacherAssignment]

class SubjectResponse(BaseModel):
    id: int
    subject_name: str

    model_config = {
        "from_attributes": True
    }

class CreateSubjectRequest(BaseModel):
    subject_name: str = Field(min_length=1, max_length=120)

class ClassResponse(BaseModel):
    id: int
    class_name: str
    subjects: list[SubjectResponse]

class TeacherDashboardAssignment(BaseModel):
    subject_class_id: int
    class_name: str
    subject_name: str

class ParentAction(BaseModel):
    id: int
    student_name: str
    content: str
    response: str
    created_at: datetime

class TeacherDashboardResponse(BaseModel):
    teacher_name: str
    parent_actions: list[ParentAction]
    assignments: list[TeacherDashboardAssignment]

class CreateChapter(BaseModel):
    chapter_name: str
    subject_class_id: int

class ChapterNotesResp(BaseModel):
    role: str
    chapter_name: str
    is_finalized: bool

class NotesResponse(BaseModel):
    id: int
    chapter_id: int
    filepath: str

class WorksheerResponse(BaseModel):
    chapter_name: str
    id: int

class StudentSubject(BaseModel):
    subject_class_id: int
    subject_name: str

class StudentDashboardResp(BaseModel):
    student_name: str
    tokens: int = 0
    subjects: list[StudentSubject]

class StudentPurchaseResp(BaseModel):
    payment_id: str
    amount: int
    tokens: int
    status: str
    created_at: datetime
    completed_at: datetime | None = None
    cancelled_at: datetime | None = None

class ChapterInfo(BaseModel):
    id: int
    chapter_name: str
    is_finalized: bool

class ChaptersResponse(BaseModel):
    role: str
    chapters: list[ChapterInfo]

class Children(BaseModel):
    id: int
    name: str
    class_name: str

class Attentions(BaseModel):
    id: int
    type: str
    title: str
    description: str
    created_at: datetime
    child_id: int
    due_label: str | None = None
    urgent: bool

class ClassesSchema(BaseModel):
    id: int
    class_name: str
    subject_count: int

class ParentDashboardResp(BaseModel):
    parent_name: str
    child: list[Children]
    attention: list[Attentions]
    classes: list[ClassesSchema]

class ChildResp(BaseModel):

    student_id: int
    full_name: str
    roll_no: int

class ParentChildResp(BaseModel):

    parent_name: str
    children: list[ChildResp]

class AssignmentsResponse(BaseModel):
    id: int
    chapter_id: int
    chapter_name: str
    status: str
    assigned_at: datetime
    submitted_at: datetime | None

class QuestionItem(BaseModel):
    question_id: int
    section: str
    question: str
    options: Optional[list[str]]
    reference_answer: str
    max_marks: int

class Worksheet(BaseModel):
    title: str
    questions: list[QuestionItem]

class FlashcardItem(BaseModel):
    question_id: int
    question: str
    answer: str

class Flashcards(BaseModel):
    flashcards: list[FlashcardItem]

class NoticeRequestSchema(BaseModel):
    student_id: int | None
    notice_content: str
    for_class: bool
    which_class: int | None

class NoticeRequestResponse(BaseModel):
    request_id: int
    student_id: int | None = None
    notice_content: str
    requested_by: int
    status: str
    requested_at: datetime

    model_config = ConfigDict(from_attributes=True)

class NoticeResp(BaseModel):
    role: str
    requests: list[NoticeRequestResponse]  

class ParentNoticeResp(BaseModel):
    notice_id: int
    teacher_name: str
    notice_content: str
    notice_date: datetime

class ParentRespPost(BaseModel):
    notice_id: int
    student_id: int
    parent_comment: str

class CommentResp(BaseModel):
    parent: str  
    student: str       
    comment_content: str
    commented_at: datetime

class SlipPost(BaseModel):
    content: str
    target_student: int | None = None
    for_class: bool 
    which_class: int | None = None
    expiry: datetime

class ParentPermissionSchema(BaseModel):
    child_name: str
    content: str
    teacher_name: str
    expiry_date: str
    posted_at: str
    class_name: str

class ParentSlipResponse(BaseModel):
    slip_id: int
    response: str

class QuestionEvaluation(BaseModel):
    obtained_marks: int = Field(ge=0)
    feedback: str

class TeacherSlips(BaseModel):
    slip_id: int
    slip_content: str
    upload_date: str

class slipResponses(BaseModel):
    parent_name: str
    student_name: str
    response: str
    responded_at: str

class NotificationResp(BaseModel):
    id: int
    title: str
    message: str
    type: str
    created_at: datetime
    is_read: bool
    link: str | None = None
# ============================================
# CANTEEN SCHEMAS
# ============================================

class CanteenItemCreate(BaseModel):
    name: str
    price: float
    type: str
    is_available: bool = True

class CanteenItemUpdate(CanteenItemCreate):
    pass

class CanteenItemResp(BaseModel):
    id: int
    name: str
    price: float
    type: str
    is_available: bool
    created_at: datetime

class WeeklyDayIn(BaseModel):
    day_of_week: int
    is_enabled: bool
    opening_time: str
    closing_time: str

class WeeklyScheduleIn(BaseModel):
    days: list[WeeklyDayIn]

class WeeklyDayResp(BaseModel):
    day_of_week: int
    is_enabled: bool
    opening_time: str
    closing_time: str

class CanteenWindowCreate(BaseModel):
    window_date: date
    opening_time: str
    closing_time: str

class CanteenWindowUpdate(CanteenWindowCreate):
    pass

class CanteenWindowResp(BaseModel):
    id: int
    window_date: date
    opening_time: str
    closing_time: str
    status: str
    created_at: datetime
    item_count: int
    session_id: int | None = None

class WindowMenuItemIn(BaseModel):
    item_id: int
    selling_price: float

class WindowMenuIn(BaseModel):
    items: list[WindowMenuItemIn]

# ============================================
# CANTEEN OPERATIONS / CHECKOUT SCHEMAS
# ============================================

class CanteenOperationItemResp(BaseModel):
    window_item_id: int
    item_id: int
    item_name: str
    type: str
    selling_price: float
    is_available: bool

class CanteenOperationResp(BaseModel):
    session_id: int
    session_status: str
    session_started_at: datetime
    window_id: int
    window_date: date
    opening_time: str
    closing_time: str
    window_status: str
    items: list[CanteenOperationItemResp]

class CanteenIdentifiedStudentResp(BaseModel):
    student_id: int
    student_name: str
    roll_no: int
    class_name: str | None = None
    tokens: int

class CanteenCartItemIn(BaseModel):
    window_item_id: int
    quantity: int = Field(ge=1, le=99)

class CanteenCheckoutIn(BaseModel):
    payment_method: Literal["CASH", "TOKENS"]
    request_id: str = Field(min_length=8, max_length=64)
    items: list[CanteenCartItemIn] = Field(min_length=1)
    cash_received: bool = False

class CanteenPurchaseItemResp(BaseModel):
    item_name: str
    quantity: int
    unit_price: float
    line_total: float

class CanteenPurchaseResp(BaseModel):
    purchase_id: str
    payment_method: str
    total_amount: float
    status: str
    created_at: datetime
    completed_at: datetime | None = None
    student_name: str | None = None
    student_roll_no: int | None = None
    balance_before: int | None = None
    balance_after: int | None = None
    tokens_deducted: int = 0
    items: list[CanteenPurchaseItemResp]

# ============================================
# WALLET (SANDBOX) SCHEMAS
# ============================================

class PaymentCreate(BaseModel):
    student_id: int
    amount: int = Field(ge=1)
    origin: str = Field(min_length=8, max_length=200)

class PaymentDetailResp(BaseModel):
    payment_id: str
    student_id: int
    student_name: str
    amount: int
    tokens: int
    status: str
    created_at: datetime
    expires_at: datetime
    completed_at: datetime | None = None
    cancelled_at: datetime | None = None
    seconds_remaining: int = 0

class PaymentHistoryResp(BaseModel):
    payment_id: str
    parent_name: str
    student_name: str
    amount: int
    tokens: int
    status: str
    created_at: datetime
    completed_at: datetime | None = None
    cancelled_at: datetime | None = None
