from .state import ProcessState
from .paddle import ocr
import os
import fitz
from .llm import generate_marksheet, generate_flashcards
from app.database import Session
from app.models import AIContent, Chapter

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

def marksheet(state:ProcessState):

    text = state["extracted_text"]
    output = generate_marksheet(text)

    return {
        "marksheet":output
    }

def flashcard(state:ProcessState):

    text = state["extracted_text"]
    output = generate_flashcards(text)

    return {
        "flashcard":output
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
            marksheet=state["marksheet"],
            flashcard=state["flashcard"]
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
        