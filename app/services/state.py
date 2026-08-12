from typing import TypedDict
from app.models import Notes

class ProcessState(TypedDict):
    chapter_id: int
    files: list[Notes]

    image_files: list[str]
    pdf_files: list[str]

    pdf_images: list[str]

    merged_images: list[str]
    extracted_text: str

    marksheet: str
    flashcard: str

class AssignmentState(TypedDict):

    assignment_id: int
    ai_content_id: int

    submission_file: str
    ocr_text: str

    worksheet_text: str

    ai_decision: str
    ai_feedback: str
    reviewed_by: str

    status: str