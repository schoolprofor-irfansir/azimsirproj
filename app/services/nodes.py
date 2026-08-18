from .state import ProcessState, AssignmentState
from .paddle import ocr
import os, json, fitz
from .llm import generate_marksheet, generate_flashcards, model, summarizer_model
from app.database import Session
from app.models import AIContent, Chapter
from .prompts import structuring_prompt, worksheet_structuring_prompt

def classify_files(state: ProcessState):

    image_files = []
    pdf_files = []

    for file in state["files"]:

        extension = os.path.splitext(file.filepath)[1].lower()

        if extension in [".jpg", ".jpeg", ".png", ".webp"]:
            image_files.append(file.filepath)

        elif extension == ".pdf":
            pdf_files.append(file.filepath)

    return {
        "image_files": image_files,
        "pdf_files": pdf_files
    }

def pdf_to_images(state:ProcessState):

    os.makedirs("pdf_images", exist_ok=True)
    pdf_images = []

    for pdf in state["pdf_files"]:
        pdf_path = os.path.join("uploads", pdf)
        doc = fitz.open(pdf_path)

        pdf_name = os.path.splitext(
            os.path.basename(pdf)
        )[0]

        for page_number in range(len(doc)):
            page = doc.load_page(page_number)
            pix = page.get_pixmap(dpi=300)
            output = os.path.join(
                "pdf_images"
                f"{pdf_name}_{page_number}.png"
            )
            pix.save(output)
            pdf_images.append(output)
        doc.close()
    return {
        "pdf_images":pdf_images
    }

def all_images(state: ProcessState):

    imgs = []

    # Images generated from PDFs already exist in pdf_images/
    imgs.extend(state["pdf_images"])

    # Uploaded images are stored as relative paths in the DB
    for image in state["image_files"]:
        imgs.append(
            os.path.join("uploads", image)
        )

    return {
        "merged_images": imgs
    }

def ocr_node(state:ProcessState):

    text = ""
    try:
        for image in state["merged_images"]:
            result = ocr.predict(image)
            text += "\n".join(result[0]["rec_texts"])
    except Exception as e:
        print(f"OCR failed for {image}: {e}")
    return {
        "extracted_text":text
    }

def summarizer_node(state: ProcessState):
    
    summary = summarizer_model(state["extracted_text"])

    return {
        "summary":summary
    }

def marksheet(state: ProcessState):

    text = state["summary"]

    worksheet = generate_marksheet(text)

    return {
        "worksheet_json": worksheet.model_dump()
    }

def flashcard(state: ProcessState):

    text = state["summary"]

    output = generate_flashcards(text)

    flashcard_json = json.loads(
        output.choices[0].message.content
    )

    return {
        "flashcard": flashcard_json
    }

def save_content(state:ProcessState):
    db = Session()

    try:
        existing = (
            db.query(AIContent)
            .filter(AIContent.chapter_id==state["chapter_id"])
            .first()
        )

        if existing:
            return {
                "message":"already exists"
            }
        
        ai_content = AIContent(
            chapter_id=state["chapter_id"],
            flashcard_json=state["flashcard"],
            worksheet_json=state["worksheet_json"]
        )

        chapter_for_dis = (
            db.query(Chapter)
            .filter(Chapter.id==state["chapter_id"])
            .first()
        )
        chapter_for_dis.generated_status = "COMPLETED"

        db.add(ai_content)
        db.commit()
        db.refresh(ai_content)

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()

    return {}

def get_worksheet(state:AssignmentState):
    db = Session()

    try:
        worksheet = (
            db.query(AIContent)
            .filter(AIContent.id==state["ai_content_id"])
            .first()
        )

        if not worksheet:
            raise ValueError("worksheet not found")
        return {
            "worksheet_text":worksheet.marksheet
        }
    finally:
        db.close()


def assignment_ocr(state: AssignmentState):
    
    ocr_pages = []
    for file in state["submission_file"]:
        text=""
    
        response = ocr.predict(file)

        for page in response:
            texts = page.get("rec_texts",[])
            text += "\n".join(texts)

        ocr_pages.append(text)

    return {
        "ocr_text":ocr_pages
    }

def structure_page(
    page_text: str,
    previous_section: str | None,
    last_question_number: int | None
):

    prompt = structuring_prompt.format(
        previous_section=previous_section or "None",
        last_question_number=(
            last_question_number
            if last_question_number is not None
            else "None"
        ),
        ocr_text=page_text
    )

    messages = [
        ("human",prompt)
    ]

    response = model.invoke(messages)

    return response.content

def structure_answers(state:AssignmentState):

    answers = []

    current_section = state["current_section"]
    last_question = state["last_question_number"]

    for page_text in state["ocr_text"]:

        result = structure_page(
            page_text,
            current_section,
            last_question
        )

        page_data = json.loads(result)

        page_answers = page_data["answers"]

        answers.extend(page_answers)

        if page_answers:

            current_section = page_answers[-1]["section"]
            last_question = page_answers[-1]["question_number"]

    return {
        "question_answers":answers,
        "current_section": current_section,
        "last_question_number": last_question
    }