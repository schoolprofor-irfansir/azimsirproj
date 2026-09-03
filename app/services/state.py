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
    worksheet_json: dict
    worksheet_layout_json: dict
    submission_file: list[str]

    normalized_pages: list[str]
    question_crops: list[dict]
    ocr_results: list[dict]
    student_answers: list[dict]
    evaluation_results: list[dict]
    debug_page_paths: list[str]

    ai_feedback: str

    status: str
    error: str | None