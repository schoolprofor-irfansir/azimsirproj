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
                            "type": "string"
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