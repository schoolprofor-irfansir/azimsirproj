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

    summary: str

    worksheet_json: dict
    flashcard: dict


class AssignmentState(TypedDict):

    assignment_id: int
    ai_content_id: int

    submission_file: list[str]

    ocr_text: list[str]

    question_answers: list[dict]

    evaluation_results: list[str]

    ai_decision: str
    ai_feedback: str

    status: str