from langchain_groq import ChatGroq
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os
from dotenv import load_dotenv
from .prompts import MARKSHEET_PROMPT, FLASHCARD_PROMPT

load_dotenv()
API_KEY = os.getenv("GROQ_KEY")

splitter = RecursiveCharacterTextSplitter(
    chunk_size=2000,
    chunk_overlap=250
)

def generate_marksheet(text: str):
    model = ChatGroq(model="openai/gpt-oss-20b", api_key=API_KEY)

    result = ""
    splits = splitter.split_text(text)

    for split in splits:
        messages = (
            [
                ("system",MARKSHEET_PROMPT),
                ("human",split)
            ]
        )
        
        output = model.invoke(messages)
        result += f"{output.content} \n"

    return result

def generate_flashcards(text: str):
    model = ChatGroq(model="openai/gpt-oss-20b", api_key=API_KEY)

    result = ""
    splits = splitter.split_text(text)

    for split in splits:
        messages = (
            [
                ("system",FLASHCARD_PROMPT),
                ("human",split)
            ]
        )
        output = model.invoke(messages)

        result += f"{output.content}\n"

    return result
