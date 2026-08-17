from langgraph.graph import StateGraph, START, END

from .state import ProcessState, AssignmentState
from .nodes import (
    classify_files,
    pdf_to_images,
    all_images,
    ocr_node,
    marksheet,
    flashcard,
    save_content,
    summarizer_node,
    assignment_ocr,
)

builder = StateGraph(ProcessState)

# Register nodes
builder.add_node("classify_files", classify_files)
builder.add_node("pdf_to_images", pdf_to_images)
builder.add_node("all_images", all_images)
builder.add_node("ocr_node", ocr_node)
builder.add_node("summarize", summarizer_node)  # <-- FIX
builder.add_node("marksheet", marksheet)
builder.add_node("flashcard", flashcard)
builder.add_node("save_content", save_content)

builder.add_edge(START, "classify_files")
builder.add_edge("classify_files", "pdf_to_images")
builder.add_edge("pdf_to_images", "all_images")
builder.add_edge("all_images", "ocr_node")
builder.add_edge("ocr_node", "summarize")
builder.add_edge("summarize", "marksheet")
builder.add_edge("marksheet", "flashcard")
builder.add_edge("flashcard", "save_content")
builder.add_edge("save_content", END)

graph = builder.compile()
