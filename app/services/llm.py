from langchain_groq import ChatGroq
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os
from app.schemas import Worksheet, Flashcards
from groq import Groq, RateLimitError
from dotenv import load_dotenv
import json
from datetime import time
from .prompts import MARKSHEET_PROMPT, FLASHCARD_PROMPT, structuring_prompt, SUMMARY_PROMPT

load_dotenv()
API_KEY = os.getenv("GROQ_KEY")
client = Groq(api_key=API_KEY)

splitter = RecursiveCharacterTextSplitter(
    chunk_size=2000,
    chunk_overlap=250
)

def summarizer_model(text: str):

    model = ChatGroq(
        model="openai/gpt-oss-20b",
        api_key=API_KEY
    )

    result = ""

    splits = splitter.split_text(text)

    for i, split in enumerate(splits):

        messages = [
            ("system", SUMMARY_PROMPT),
            ("human", split)
        ]

        while True:
            try:
                resp = model.invoke(messages)
                result += "\n" + resp.content
                break

            except RateLimitError:
                print(f"rate limit hit on chunk {i + 1}. Waiting 10 seconds...")
                time.sleep(10)

    return result

def generate_marksheet(text: str):

    client = Groq(api_key=API_KEY)

    worksheet_schema = {
        "type": "object",
        "properties": {
            "title": {
                "type": "string"
            },
            "questions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "question_id": {
                            "type": "integer"
                        },
                        "section": {
                            "type": "string",
                            "enum": [
                                "Multiple Choice Questions",
                                "Fill in the Blanks",
                                "Short Answer Questions",
                                "Long Answer Questions"
                            ]
                        },
                        "question": {
                            "type": "string"
                        },
                        "options": {
                            "type": ["array", "null"],
                            "items": {
                                "type": "string"
                            }
                        },
                        "reference_answer": {
                            "type": "string"
                        },
                        "max_marks": {
                            "type": "integer"
                        }
                    },
                    "required": [
                        "question_id",
                        "section",
                        "question",
                        "options",
                        "reference_answer",
                        "max_marks"
                    ],
                    "additionalProperties": False
                }
            }
        },
        "required": [
            "title",
            "questions"
        ],
        "additionalProperties": False
    }

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",

        messages=[
            {
                "role": "system",
                "content": MARKSHEET_PROMPT
            },
            {
                "role": "user",
                "content": text
            }
        ],

        max_tokens=5000,

        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "worksheet",
                "strict": True,
                "schema": worksheet_schema
            }
        }
    )

    raw_json = response.choices[0].message.content

    worksheet = Worksheet.model_validate(
        json.loads(raw_json)
    )

    # =================================================
    # VALIDATE WORKSHEET STRUCTURE
    # =================================================

    questions = worksheet.questions

    if len(questions) != 18:
        raise ValueError(
            f"Expected 18 questions, got {len(questions)}"
        )

    expected_sections = [
        ("Multiple Choice Questions", 6, 1),
        ("Fill in the Blanks", 6, 1),
        ("Short Answer Questions", 4, 2),
        ("Long Answer Questions", 2, 5)
    ]

    for section, expected_count, expected_marks in expected_sections:

        section_questions = [
            q for q in questions
            if q.section == section
        ]

        if len(section_questions) != expected_count:
            raise ValueError(
                f"{section}: expected "
                f"{expected_count} questions, got "
                f"{len(section_questions)}"
            )

        for q in section_questions:

            if q.max_marks != expected_marks:
                raise ValueError(
                    f"Question {q.question_id} in "
                    f"{section} must be worth "
                    f"{expected_marks} mark(s)"
                )

    # =================================================
    # VALIDATE QUESTION IDS
    # =================================================

    question_ids = [
        q.question_id
        for q in questions
    ]

    if question_ids != list(range(1, 19)):
        raise ValueError(
            "Question IDs must be sequential from 1 to 18"
        )

    # =================================================
    # VALIDATE OPTIONS
    # =================================================

    for q in questions:

        if q.section == "Multiple Choice Questions":

            if not q.options or len(q.options) != 4:
                raise ValueError(
                    f"MCQ {q.question_id} must have "
                    f"exactly 4 options"
                )

        else:

            if q.options is not None:
                raise ValueError(
                    f"Question {q.question_id} must have "
                    f"options set to null"
                )

    return worksheet

def generate_flashcards(text: str):

    client = Groq(api_key=API_KEY)
    flashcard_schema = Flashcards.model_json_schema()

    flashcard_schema["additionalProperties"] = False

    for definition in flashcard_schema.get("$defs", {}).values():
        if definition.get("type") == "object":
            definition["additionalProperties"] = False
    
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": FLASHCARD_PROMPT
            },
            {
                "role": "user",
                "content": text
            }
        ],
        response_format={
            "type": "json_schema",
            "json_schema": {
                "name": "flashcards",
                "schema": flashcard_schema,
                "strict": True
            }
        }
    )

    return response

model = ChatGroq(model="openai/gpt-oss-20b", api_key=API_KEY)