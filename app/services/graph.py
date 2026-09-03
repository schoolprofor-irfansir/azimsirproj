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
)
from .nodes import (
    preprocess_submitted_imgs,
    extract_question_regions,
    ocr_questions,
    build_student_answers,
    evaluate_answers,
    generate_feedback,
    save_assignment_result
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

assignment_graph = StateGraph(AssignmentState)


assignment_graph.add_node(
    "preprocess_images",
    preprocess_submitted_imgs
)

assignment_graph.add_node(
    "extract_question_regions",
    extract_question_regions
)

assignment_graph.add_node(
    "ocr_questions",
    ocr_questions
)

assignment_graph.add_node(
    "build_student_answers",
    build_student_answers
)

assignment_graph.add_node(
    "evaluate_answers",
    evaluate_answers
)

assignment_graph.add_node(
    "generate_feedback",
    generate_feedback
)

assignment_graph.add_node(
    "save_assignment_result",
    save_assignment_result
)


assignment_graph.add_edge(
    START,
    "preprocess_images"
)

assignment_graph.add_edge(
    "preprocess_images",
    "extract_question_regions"
)

assignment_graph.add_edge(
    "extract_question_regions",
    "ocr_questions"
)

assignment_graph.add_edge(
    "ocr_questions",
    "build_student_answers"
)

assignment_graph.add_edge(
    "build_student_answers",
    "evaluate_answers"
)

assignment_graph.add_edge(
    "evaluate_answers",
    "generate_feedback"
)

assignment_graph.add_edge(
    "generate_feedback",
    "save_assignment_result"
)

assignment_graph.add_edge(
    "save_assignment_result",
    END
)


assignment_check = assignment_graph.compile()
