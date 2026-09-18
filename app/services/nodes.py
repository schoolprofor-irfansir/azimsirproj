from .state import ProcessState, AssignmentState
from .paddle import ocr
import os, json, fitz, cv2
from .llm import generate_marksheet, generate_flashcards, model, summarizer_model
from app.database import Session
from app.models import AIContent, Chapter, Assignment
from .prompts import structuring_prompt, worksheet_structuring_prompt
import numpy as np
from .prompts import GRADING_PROMPT
from groq import Groq
from app.schemas import QuestionEvaluation

API_KEY = os.getenv("GROQ_KEY")
client = Groq(api_key=API_KEY)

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

    return {
        "flashcard":{}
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

def preprocess_submitted_imgs(state: AssignmentState):

    print(">>> NODE 1: preprocess_submitted_imgs")

    submission_files = state["submission_file"]
    layout = state["worksheet_layout_json"]

    # =====================================================
    # OUTPUT DIRECTORY
    # =====================================================

    normalized_dir = os.path.join(
        "uploads",
        "TEMP",
        "normalized"
    )

    os.makedirs(
        normalized_dir,
        exist_ok=True
    )

    # =====================================================
    # NORMALIZED PAGE SIZE
    # =====================================================

    normalized_width = 595
    normalized_height = 842

    # =====================================================
    # PDF PAGE SIZE
    # =====================================================

    pdf_width = float(
        layout["page_size"]["width"]
    )

    pdf_height = float(
        layout["page_size"]["height"]
    )

    # =====================================================
    # MARKER SIZE
    #
    # Markers in the generated worksheet are 14 points.
    # Their centers are 7 points from the page edges.
    # =====================================================

    marker_size = 14

    marker_center_offset = (
        marker_size / 2
    )

    # =====================================================
    # DESTINATION MARKER CENTERS
    #
    # OpenCV coordinate system:
    # origin = top-left
    # =====================================================

    destination_points = np.float32([

        # TOP LEFT
        [
            marker_center_offset,
            marker_center_offset
        ],

        # TOP RIGHT
        [
            normalized_width - marker_center_offset,
            marker_center_offset
        ],

        # BOTTOM RIGHT
        [
            normalized_width - marker_center_offset,
            normalized_height - marker_center_offset
        ],

        # BOTTOM LEFT
        [
            marker_center_offset,
            normalized_height - marker_center_offset
        ]
    ])

    # =====================================================
    # DEBUG DIRECTORY
    # =====================================================

    debug_dir = os.path.join(
        "uploads",
        "TEMP",
        "marker_debug"
    )

    os.makedirs(
        debug_dir,
        exist_ok=True
    )

    # =====================================================
    # NORMALIZED PAGE OUTPUTS
    # =====================================================

    normalized_pages = []

    # =====================================================
    # PROCESS EACH SUBMITTED IMAGE
    # =====================================================

    for page_number, image_path in enumerate(
        submission_files,
        start=1
    ):

        print()
        print(
            "=========================================="
        )

        print(
            f"PROCESSING SUBMITTED PAGE {page_number}"
        )

        print(
            "IMAGE:",
            image_path
        )

        # =================================================
        # READ IMAGE
        # =================================================

        image = cv2.imread(
            image_path
        )

        if image is None:

            raise RuntimeError(
                f"Could not read submitted image: "
                f"{image_path}"
            )

        image_height, image_width = (
            image.shape[:2]
        )

        print(
            "IMAGE SIZE:",
            image_width,
            "x",
            image_height
        )

        # =================================================
        # GRAYSCALE
        # =================================================

        gray = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY
        )

        # =================================================
        # CORNER SEARCH SIZE
        #
        # Search roughly the outer 20% of the image.
        #
        # This gives the detector enough room to handle
        # perspective distortion and camera framing.
        # =================================================

        corner_width = int(
            image_width * 0.20
        )

        corner_height = int(
            image_height * 0.20
        )

        # =================================================
        # CORNER REGIONS
        # =================================================

        corner_regions = {

            "top_left": (
                0,
                0,
                corner_width,
                corner_height
            ),

            "top_right": (
                image_width - corner_width,
                0,
                image_width,
                corner_height
            ),

            "bottom_right": (
                image_width - corner_width,
                image_height - corner_height,
                image_width,
                image_height
            ),

            "bottom_left": (
                0,
                image_height - corner_height,
                corner_width,
                image_height
            )
        }

        # =================================================
        # DEBUG IMAGE
        # =================================================

        debug_image = image.copy()

        # =================================================
        # DETECT EACH MARKER
        # =================================================

        detected_markers = {}

        for corner_name, (
            cx1,
            cy1,
            cx2,
            cy2
        ) in corner_regions.items():

            # ---------------------------------------------
            # GET CORNER IMAGE
            # ---------------------------------------------

            corner = gray[
                cy1:cy2,
                cx1:cx2
            ]

            # ---------------------------------------------
            # ADAPTIVE THRESHOLD
            #
            # More robust against:
            # - shadows
            # - uneven lighting
            # - camera exposure
            # - gray markers
            # ---------------------------------------------

            threshold = cv2.adaptiveThreshold(
                corner,
                255,
                cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                cv2.THRESH_BINARY_INV,
                31,
                10
            )

            # ---------------------------------------------
            # REMOVE SMALL NOISE
            # ---------------------------------------------

            kernel = np.ones(
                (3, 3),
                np.uint8
            )

            threshold = cv2.morphologyEx(
                threshold,
                cv2.MORPH_OPEN,
                kernel
            )

            # ---------------------------------------------
            # FIND CONTOURS
            # ---------------------------------------------

            contours, _ = cv2.findContours(
                threshold,
                cv2.RETR_EXTERNAL,
                cv2.CHAIN_APPROX_SIMPLE
            )

            candidates = []

            # =================================================
            # ANALYZE CONTOURS
            # =================================================

            for contour in contours:

                area = cv2.contourArea(
                    contour
                )

                # ---------------------------------------------
                # AREA FILTER
                #
                # More tolerant than before.
                # ---------------------------------------------

                if area < 40:
                    continue

                if area > (
                    corner_width
                    * corner_height
                    * 0.40
                ):
                    continue

                # ---------------------------------------------
                # BOUNDING BOX
                # ---------------------------------------------

                x, y, w, h = (
                    cv2.boundingRect(
                        contour
                    )
                )

                if w <= 0 or h <= 0:
                    continue

                # ---------------------------------------------
                # ASPECT RATIO
                # ---------------------------------------------

                aspect_ratio = (
                    w / float(h)
                )

                if not (
                    0.45
                    <= aspect_ratio
                    <= 1.60
                ):
                    continue

                # ---------------------------------------------
                # FILL RATIO
                #
                # Filled dark squares have a relatively
                # high fill ratio.
                # ---------------------------------------------

                fill_ratio = (
                    area
                    / float(w * h)
                )

                if fill_ratio < 0.35:
                    continue

                # ---------------------------------------------
                # GLOBAL IMAGE COORDINATES
                # ---------------------------------------------

                global_x = (
                    cx1 + x
                )

                global_y = (
                    cy1 + y
                )

                center_x = (
                    global_x
                    + w / 2.0
                )

                center_y = (
                    global_y
                    + h / 2.0
                )

                candidates.append({

                    "x": global_x,

                    "y": global_y,

                    "w": w,

                    "h": h,

                    "area": area,

                    "aspect_ratio":
                        aspect_ratio,

                    "fill_ratio":
                        fill_ratio,

                    "center": (
                        center_x,
                        center_y
                    )
                })

            # =================================================
            # PRINT DETECTION RESULT
            # =================================================

            print(
                f"{corner_name}: "
                f"{len(candidates)} candidates"
            )

            # =================================================
            # NO CANDIDATE
            # =================================================

            if not candidates:

                # Draw the search area so we can inspect
                # where the detector was looking.

                cv2.rectangle(
                    debug_image,
                    (cx1, cy1),
                    (cx2, cy2),
                    (0, 0, 255),
                    3
                )

                debug_path = os.path.join(
                    debug_dir,
                    f"marker_debug_page_{page_number}.jpg"
                )

                cv2.imwrite(
                    debug_path,
                    debug_image
                )

                raise RuntimeError(
                    f"Could not find marker in "
                    f"{corner_name} corner of image: "
                    f"{image_path}. "
                    f"Debug image: {debug_path}"
                )

            # =================================================
            # SELECT BEST CANDIDATE
            # =================================================

            def candidate_score(candidate):

                aspect_error = abs(
                    1.0
                    - candidate["aspect_ratio"]
                )

                return (
                    candidate["area"]
                    * candidate["fill_ratio"]
                    / (
                        1.0
                        + aspect_error
                    )
                )

            best_candidate = max(
                candidates,
                key=candidate_score
            )

            detected_markers[
                corner_name
            ] = best_candidate

            # =================================================
            # DEBUG DRAWING
            # =================================================

            bx = best_candidate["x"]
            by = best_candidate["y"]
            bw = best_candidate["w"]
            bh = best_candidate["h"]

            center_x, center_y = (
                best_candidate["center"]
            )

            # ---------------------------------------------
            # DRAW DETECTED MARKER
            # ---------------------------------------------

            cv2.rectangle(
                debug_image,
                (
                    bx,
                    by
                ),
                (
                    bx + bw,
                    by + bh
                ),
                (0, 255, 0),
                3
            )

            # ---------------------------------------------
            # DRAW CENTER
            # ---------------------------------------------

            cv2.circle(
                debug_image,
                (
                    int(center_x),
                    int(center_y)
                ),
                5,
                (255, 0, 0),
                -1
            )

            # ---------------------------------------------
            # LABEL
            # ---------------------------------------------

            cv2.putText(
                debug_image,
                corner_name,
                (
                    bx,
                    max(
                        20,
                        by - 10
                    )
                ),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

            # ---------------------------------------------
            # PRINT MARKER INFORMATION
            # ---------------------------------------------

            print(
                f"FOUND {corner_name}:",
                "center=",
                (
                    round(
                        center_x,
                        2
                    ),
                    round(
                        center_y,
                        2
                    )
                ),
                "size=",
                (
                    bw,
                    bh
                ),
                "area=",
                round(
                    best_candidate["area"],
                    2
                ),
                "aspect=",
                round(
                    best_candidate["aspect_ratio"],
                    3
                ),
                "fill=",
                round(
                    best_candidate["fill_ratio"],
                    3
                )
            )

        # =====================================================
        # EXTRACT MARKER CENTERS
        # =====================================================

        top_left = (
            detected_markers[
                "top_left"
            ]["center"]
        )

        top_right = (
            detected_markers[
                "top_right"
            ]["center"]
        )

        bottom_right = (
            detected_markers[
                "bottom_right"
            ]["center"]
        )

        bottom_left = (
            detected_markers[
                "bottom_left"
            ]["center"]
        )

        # =====================================================
        # SOURCE POINTS
        # =====================================================

        source_points = np.float32([

            top_left,

            top_right,

            bottom_right,

            bottom_left
        ])

        # =====================================================
        # PRINT SOURCE POINTS
        # =====================================================

        print(
            "SOURCE MARKER CENTERS:"
        )

        print(
            "TL:",
            top_left
        )

        print(
            "TR:",
            top_right
        )

        print(
            "BR:",
            bottom_right
        )

        print(
            "BL:",
            bottom_left
        )

        # =====================================================
        # DRAW PAGE OUTLINE
        # =====================================================

        source_polygon = np.int32(
            source_points
        )

        cv2.polylines(
            debug_image,
            [
                source_polygon
            ],
            True,
            (255, 0, 0),
            3
        )

        # =====================================================
        # SAVE MARKER DEBUG IMAGE
        # =====================================================

        debug_path = os.path.join(
            debug_dir,
            f"marker_debug_page_{page_number}.jpg"
        )

        success = cv2.imwrite(
            debug_path,
            debug_image
        )

        if not success:

            raise RuntimeError(
                f"Could not save marker debug image: "
                f"{debug_path}"
            )

        print(
            "MARKER DEBUG:",
            os.path.abspath(
                debug_path
            )
        )

        # =====================================================
        # PERSPECTIVE TRANSFORMATION
        # =====================================================

        transformation_matrix = (
            cv2.getPerspectiveTransform(
                source_points,
                destination_points
            )
        )

        normalized = cv2.warpPerspective(
            image,
            transformation_matrix,
            (
                normalized_width,
                normalized_height
            )
        )

        # =====================================================
        # SAVE NORMALIZED PAGE
        # =====================================================

        normalized_path = os.path.join(
            normalized_dir,
            f"assignment_"
            f"{state['assignment_id']}"
            f"_page_{page_number}.jpg"
        )

        success = cv2.imwrite(
            normalized_path,
            normalized
        )

        if not success:

            raise RuntimeError(
                f"Could not save normalized page: "
                f"{normalized_path}"
            )

        print(
            "NORMALIZED PAGE:",
            os.path.abspath(
                normalized_path
            )
        )

        normalized_pages.append(
            normalized_path
        )

    # =====================================================
    # NODE COMPLETE
    # =====================================================

    print()
    print(
        ">>> NODE 1 FINISHED"
    )

    print(
        "NORMALIZED PAGES:",
        normalized_pages
    )

    # =====================================================
    # RETURN
    # =====================================================

    return {
        "normalized_pages":
            normalized_pages
    }


def extract_question_regions(state: AssignmentState):
    print(">>> NODE 2: extract_question_regions")
    pages = state["normalized_pages"]
    layout = state["worksheet_layout_json"]

    question_crops = []

    # =====================================================
    # NORMALIZED PAGE SIZE
    # =====================================================

    page_width = 595
    page_height = 842

    # =====================================================
    # PDF → IMAGE SCALE
    # =====================================================

    pdf_width = float(
        layout["page_size"]["width"]
    )

    pdf_height = float(
        layout["page_size"]["height"]
    )

    scale_x = (
        page_width / pdf_width
    )

    scale_y = (
        page_height / pdf_height
    )

    # =====================================================
    # DEBUG OUTPUT DIRECTORY
    # =====================================================

    debug_dir = os.path.join(
        "uploads",
        "TEMP",
        "question_crops",
        str(state["assignment_id"])
    )

    os.makedirs(
        debug_dir,
        exist_ok=True
    )

    # =====================================================
    # DEBUG PAGE COPIES
    # =====================================================

    debug_pages = {}

    for page_number, page_path in enumerate(
        pages,
        start=1
    ):

        image = cv2.imread(page_path)

        if image is None:

            raise RuntimeError(
                f"Could not read normalized page: "
                f"{page_path}"
            )

        debug_pages[page_number] = image.copy()

    # =====================================================
    # PROCESS EACH QUESTION
    # =====================================================

    for question in layout["questions"]:

        question_id = question["question_id"]

        page_number = question["page"]

        region = question["answer_region"]

        # =================================================
        # GET PAGE
        # =================================================

        page_index = page_number - 1

        if page_index < 0:

            raise RuntimeError(
                f"Invalid page number "
                f"{page_number} for Q{question_id}"
            )

        if page_index >= len(pages):

            raise RuntimeError(
                f"Page {page_number} for "
                f"Q{question_id} does not exist"
            )

        image = cv2.imread(
            pages[page_index]
        )

        if image is None:

            raise RuntimeError(
                f"Could not read normalized "
                f"page: {pages[page_index]}"
            )

        # =================================================
        # PDF COORDINATES
        # =================================================

        pdf_x = float(
            region["x"]
        )

        pdf_y = float(
            region["y"]
        )

        pdf_width_region = float(
            region["width"]
        )

        pdf_height_region = float(
            region["height"]
        )

        # =================================================
        # PDF → IMAGE COORDINATES
        # =================================================

        x = int(
            pdf_x * scale_x
        )

        y = int(
            (
                pdf_height
                - pdf_y
                - pdf_height_region
            )
            * scale_y
        )

        width = int(
            pdf_width_region
            * scale_x
        )

        height = int(
            pdf_height_region
            * scale_y
        )

        # =================================================
        # CLAMP TO IMAGE
        # =================================================

        image_height, image_width = (
            image.shape[:2]
        )

        x1 = max(
            0,
            x
        )

        y1 = max(
            0,
            y
        )

        x2 = min(
            image_width,
            x + width
        )

        y2 = min(
            image_height,
            y + height
        )

        if x1 >= x2 or y1 >= y2:

            raise RuntimeError(
                f"Invalid crop for Q{question_id}"
            )

        # =================================================
        # CROP
        # =================================================

        crop = image[
            y1:y2,
            x1:x2
        ]

        # =================================================
        # SAVE INDIVIDUAL CROP
        # =================================================

        crop_path = os.path.join(
            debug_dir,
            f"question_{question_id}.jpg"
        )

        success = cv2.imwrite(
            crop_path,
            crop
        )

        if not success:

            raise RuntimeError(
                f"Could not save crop for "
                f"Q{question_id}"
            )

        # =================================================
        # DRAW DEBUG REGION
        # =================================================

        debug_image = debug_pages[
            page_number
        ]

        cv2.rectangle(
            debug_image,
            (x1, y1),
            (x2, y2),
            (0, 0, 255),
            2
        )

        # Question label

        label = f"Q{question_id}"

        cv2.putText(
            debug_image,
            label,
            (x1, max(20, y1 - 8)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 0, 255),
            2
        )

        # =================================================
        # STORE CROP INFORMATION
        # =================================================

        question_crops.append({

            "question_id": question_id,

            "page": page_number,

            "image_path": crop_path,

            "x": x1,

            "y": y1,

            "width": x2 - x1,

            "height": y2 - y1
        })

    # =====================================================
    # SAVE DEBUG PAGES
    # =====================================================

    debug_page_paths = []

    for page_number, debug_image in (
        debug_pages.items()
    ):

        debug_path = os.path.join(
            debug_dir,
            f"debug_page_{page_number}.jpg"
        )

        success = cv2.imwrite(
            debug_path,
            debug_image
        )

        if not success:

            raise RuntimeError(
                f"Could not save debug page "
                f"{page_number}"
            )

        debug_page_paths.append(
            debug_path
        )

    # =====================================================
    # RETURN
    # =====================================================

    return {

        "question_crops": question_crops,

        "debug_page_paths": debug_page_paths
    }


def ocr_questions(state: AssignmentState):

    crops = state["question_crops"]

    print(">>> NODE 3: ocr_questions")

    results = []

    for crop in crops:

        question_id = crop["question_id"]
        image_path = crop["image_path"]

        # =================================================
        # DETERMINE QUESTION TYPE
        # =================================================

        question_type = crop.get("type", "written")

        print(
            f"OCR Q{question_id} "
            f"({question_type})..."
        )

        # =================================================
        # MCQ OCR
        # =================================================

        if question_type == "mcq":

            image = cv2.imread(image_path)

            if image is None:
                raise RuntimeError(
                    f"Could not read image for Q{question_id}: "
                    f"{image_path}"
                )

            # ---------------------------------------------
            # ADD VERTICAL PADDING
            # ---------------------------------------------

            image = cv2.copyMakeBorder(
                image,
                15,
                15,
                10,
                10,
                cv2.BORDER_CONSTANT,
                value=(255, 255, 255)
            )

            # ---------------------------------------------
            # UPSCALE
            # ---------------------------------------------

            image = cv2.resize(
                image,
                None,
                fx=4,
                fy=4,
                interpolation=cv2.INTER_CUBIC
            )

            # ---------------------------------------------
            # GRAYSCALE
            # ---------------------------------------------

            gray = cv2.cvtColor(
                image,
                cv2.COLOR_BGR2GRAY
            )

            # ---------------------------------------------
            # OCR PASS 1
            # ---------------------------------------------

            ocr_results = ocr.predict(
                image
            )

            texts_1 = []
            scores_1 = []

            for page_result in ocr_results:

                data = page_result.json

                texts_1.extend(
                    data["res"]["rec_texts"]
                )

                scores_1.extend(
                    data["res"]["rec_scores"]
                )

            # ---------------------------------------------
            # OCR PASS 2 - THRESHOLDED
            # ---------------------------------------------

            thresholded = cv2.threshold(
                gray,
                0,
                255,
                cv2.THRESH_BINARY
                + cv2.THRESH_OTSU
            )[1]

            ocr_results = ocr.predict(
                thresholded
            )

            texts_2 = []
            scores_2 = []

            for page_result in ocr_results:

                data = page_result.json

                texts_2.extend(
                    data["res"]["rec_texts"]
                )

                scores_2.extend(
                    data["res"]["rec_scores"]
                )

            # ---------------------------------------------
            # COMBINE OCR RESULTS
            # ---------------------------------------------

            candidates = []

            for text, score in zip(
                texts_1,
                scores_1
            ):

                if text.strip():

                    candidates.append(
                        (
                            text.strip(),
                            float(score)
                        )
                    )

            for text, score in zip(
                texts_2,
                scores_2
            ):

                if text.strip():

                    candidates.append(
                        (
                            text.strip(),
                            float(score)
                        )
                    )

            # ---------------------------------------------
            # SELECT BEST RESULT
            # ---------------------------------------------

            if candidates:

                candidates.sort(
                    key=lambda item: item[1],
                    reverse=True
                )

                best_text = candidates[0][0]
                best_confidence = candidates[0][1]

            else:

                best_text = ""
                best_confidence = 0.0

            full_text = best_text

        # =================================================
        # WRITTEN ANSWER OCR
        # =================================================

        else:

            ocr_result = ocr.predict(
                image_path
            )

            detected_text = []
            confidence_scores = []

            for page_result in ocr_result:

                data = page_result.json

                detected_text.extend(
                    data["res"]["rec_texts"]
                )

                confidence_scores.extend(
                    data["res"]["rec_scores"]
                )

            full_text = "\n".join(
                detected_text
            ).strip()

            best_confidence = (
                sum(confidence_scores)
                / len(confidence_scores)
                if confidence_scores
                else 0.0
            )

        # =================================================
        # STORE RESULT
        # =================================================

        print(
            f"Q{question_id} OCR:"
        )

        print(
            f"Text: {full_text}"
        )

        print(
            f"Confidence: "
            f"{best_confidence}"
        )

        results.append({

            "question_id":
                question_id,

            "page":
                crop["page"],

            "image_path":
                image_path,

            "text":
                full_text,

            "confidence":
                best_confidence
        })

    # =====================================================
    # FINISHED
    # =====================================================

    print(
        ">>> NODE 3 FINISHED"
    )

    return {
        "ocr_results": results
    }

def build_student_answers(state):
    worksheet = state["worksheet_json"]
    ocr_results = state["ocr_results"]
    print(">>> NODE 4: build_student_answers")
    questions = worksheet["questions"]

    question_map = {
        question["question_id"]: question
        for question in questions
    }

    student_answers = []

    for ocr in ocr_results:
        question_id = ocr["question_id"]

        question = question_map.get(question_id)

        if not question:
            raise RuntimeError(
                f"Question {question_id} found in OCR "
                f"but not in worksheet JSON"
            )

        student_answers.append({
            "question_id": question_id,
            "question": question["question"],
            "section": question["section"],
            "type": (
                "mcq"
                if question["options"]
                else "written"
            ),
            "options": question["options"],
            "student_answer": ocr["text"],
            "reference_answer": question["reference_answer"],
            "max_marks": question["max_marks"],
            "ocr_confidence": ocr.get("confidence", 0.0)
        })

    student_answers.sort(
        key=lambda answer: answer["question_id"]
    )

    return {
        "student_answers": student_answers
    }

def evaluate_answers(state: AssignmentState):

    student_answers = state["student_answers"]

    print(">>> NODE 5: evaluate_answers")

    evaluation_results = []

    for answer in student_answers:

        question_id = answer["question_id"]

        print(
            f"Evaluating Q{question_id}..."
        )

        # =================================================
        # CHECK FOR BLANK ANSWER
        # =================================================

        student_answer = (
            answer["student_answer"] or ""
        ).strip()

        if not student_answer:

            print(
                f"Q{question_id}: "
                f"No answer provided."
            )

            evaluation_results.append({

                "question_id":
                    question_id,

                "obtained_marks":
                    0,

                "max_marks":
                    answer["max_marks"],

                "feedback":
                    "No answer provided."
            })

            continue

        # =================================================
        # OPTIONS
        # =================================================

        options_text = ""

        if answer.get("options"):

            options_text = (
                "\nOptions:\n"
                + "\n".join(
                    f"- {option}"
                    for option in answer["options"]
                )
            )

        # =================================================
        # BUILD PROMPT
        # =================================================

        prompt = GRADING_PROMPT.format(

            question=(
                answer["question"]
                + options_text
            ),

            reference_answer=(
                answer["reference_answer"]
            ),

            student_answer=(
                student_answer
            ),

            max_marks=(
                answer["max_marks"]
            )
        )

        # =================================================
        # CALL GROQ
        # =================================================

        completion = client.chat.completions.create(

            model="openai/gpt-oss-20b",

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            response_format={
                "type": "json_object"
            }
        )

        # =================================================
        # GET RAW RESPONSE
        # =================================================

        raw_content = (
            completion
            .choices[0]
            .message
            .content
        )

        print(
            f"RAW LLM RESPONSE Q{question_id}:"
        )

        print(
            raw_content
        )

        if not raw_content:

            raise RuntimeError(
                f"LLM returned an empty response "
                f"for Q{question_id}"
            )

        # =================================================
        # PARSE JSON
        # =================================================

        try:

            evaluation_data = json.loads(
                raw_content
            )

        except json.JSONDecodeError as e:

            raise RuntimeError(
                f"LLM returned invalid JSON "
                f"for Q{question_id}: "
                f"{e}"
            )

        # =================================================
        # VALIDATE WITH PYDANTIC
        # =================================================

        try:

            evaluation = QuestionEvaluation(
                **evaluation_data
            )

        except Exception as e:

            raise RuntimeError(
                f"LLM returned invalid evaluation "
                f"for Q{question_id}: "
                f"{e}"
            )

        # =================================================
        # VALIDATE MARKS
        # =================================================

        if evaluation.obtained_marks < 0:

            raise RuntimeError(
                f"LLM returned negative marks "
                f"for Q{question_id}"
            )

        if (
            evaluation.obtained_marks
            > answer["max_marks"]
        ):

            raise RuntimeError(
                f"LLM awarded too many marks "
                f"for Q{question_id}. "
                f"Obtained: "
                f"{evaluation.obtained_marks}, "
                f"Maximum: "
                f"{answer['max_marks']}"
            )

        # =================================================
        # STORE RESULT
        # =================================================

        evaluation_results.append({

            "question_id":
                question_id,

            "obtained_marks":
                evaluation.obtained_marks,

            "max_marks":
                answer["max_marks"],

            "feedback":
                evaluation.feedback
        })

        # =================================================
        # LOG RESULT
        # =================================================

        print(
            f"Q{question_id} evaluated:"
        )

        print(
            f"Marks: "
            f"{evaluation.obtained_marks}/"
            f"{answer['max_marks']}"
        )

        print(
            f"Feedback: "
            f"{evaluation.feedback}"
        )

    # =====================================================
    # RETURN
    # =====================================================

    print(
        ">>> NODE 5 FINISHED"
    )

    print(
        "Evaluation results:",
        evaluation_results
    )

    return {
        "evaluation_results":
            evaluation_results
    }

def generate_feedback(state):
    evaluation_results = state["evaluation_results"]

    feedback_parts = []

    for result in evaluation_results:
        question_id = result["question_id"]
        feedback = result["feedback"].strip()

        feedback_parts.append(
            f"Question {question_id}: {feedback}"
        )

    ai_feedback = "\n\n".join(feedback_parts)

    return {
        "ai_feedback": ai_feedback
    }

def save_assignment_result(state):

    db = Session()

    try:

        assignment = (
            db.query(Assignment)
            .filter(
                Assignment.id == state["assignment_id"]
            )
            .first()
        )

        if not assignment:

            raise RuntimeError(
                f"Assignment "
                f"{state['assignment_id']} "
                f"not found"
            )


        # =================================================
        # CALCULATE TOTAL MARKS
        # =================================================

        evaluation_results = (
            state["evaluation_results"]
        )


        total_obtained = sum(
            result["obtained_marks"]
            for result in evaluation_results
        )


        total_possible = sum(
            result["max_marks"]
            for result in evaluation_results
        )


        # =================================================
        # DETERMINE PASS / FAIL
        # =================================================

        if total_possible == 0:

            status = "failed"

        else:

            percentage = (
                total_obtained
                / total_possible
            ) * 100


            if percentage >= 50:

                status = "passed"

            else:

                status = "failed"


        # =================================================
        # SAVE RESULT
        # =================================================

        assignment.ai_feedback = (
            state["ai_feedback"]
        )

        assignment.status = status


        db.commit()


        print(
            f"Assignment "
            f"{assignment.id}: "
            f"{total_obtained}/"
            f"{total_possible} "
            f"({percentage:.2f}%) "
            f"-> {status}"
        )


        return {

            "status":
                status,

            "total_obtained":
                total_obtained,

            "total_possible":
                total_possible,

            "percentage":
                percentage
        }


    except Exception:

        db.rollback()

        raise


    finally:

        db.close()