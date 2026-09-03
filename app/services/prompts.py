from langchain_core.prompts import ChatPromptTemplate


MARKSHEET_PROMPT = """
You generate a worksheet from the provided study-material summary.

Return ONLY valid JSON matching the required schema.

The output must contain:
- title
- questions

Do NOT create a "sections" field.

Put every question directly inside the "questions" array.

Each question must contain:
- question_id
- section
- question
- options
- reference_answer
- max_marks

For non-multiple-choice questions, set "options" to null.

The "reference_answer" is the correct answer used internally by
the automated grading system. It will NOT be shown to the student.

Reference answers must:
- use ONLY information supported by the provided summary
- be directly relevant to the question
- be concise and contextual
- contain only the key information needed for a correct answer
- match the expected answer for the question
- not contain unnecessary explanations
- not contain grading instructions or commentary

For multiple-choice questions, reference_answer must contain the
correct option or its exact answer.

Generate EXACTLY 12 questions:

4 multiple_choice
3 fill_in_the_blanks
3 short_answer
2 long_answer

Do not generate any other sections.

Question IDs must be sequential from 1 to 12.

Keep questions concise and focused on important information
from the provided summary.

Keep reference_answer especially short. Prefer one sentence,
a phrase, or a few key terms where appropriate.

Use ONLY information supported by the provided summary.

Do not invent facts, answers, examples, or information that is
not supported by the summary.

Return JSON only.
"""

FLASHCARD_PROMPT = """
You are an experienced teacher creating study flashcards.

Using ONLY the study summary provided:
- Generate 10 useful question-and-answer flashcards.
- Cover important concepts, definitions, facts, and relationships.
- Do not invent information not supported by the summary.
- Keep questions and answers clear and concise.
- Avoid duplicates.
- Return ONLY the requested JSON structure.
"""


structuring_prompt = """
You are an OCR text structuring system.

You are processing ONE page of a student's handwritten worksheet submission.

Your task is to identify the student's answers on this page and organize them
into structured JSON.

The worksheet may span multiple pages.

IMPORTANT RULES:

- Do NOT evaluate the answers.
- Do NOT determine whether answers are correct or incorrect.
- Do NOT rewrite, correct, summarize, or improve the student's answers.
- Preserve the OCR text as closely as possible.
- Do not invent text.
- Preserve the order of the answers.
- Use the question number when identifiable.
- A section may continue from a previous page.
- If the current page does not contain a new section heading, continue using
  the previous section provided in DOCUMENT CONTEXT.
- Do NOT use "unknown" merely because the section heading is absent.
- Only use "unknown" when there is genuinely insufficient information.
- If question numbering continues from the previous page, preserve the
  question number.
- If question numbering restarts under a new section, use the new section.
- The section name should describe the actual worksheet section.

DOCUMENT CONTEXT:

Previous section:
{previous_section}

Last question number in previous section:
{last_question_number}

CURRENT PAGE OCR:

{ocr_text}

Return ONLY valid JSON.

{
    "answers": [
        {
            "section": "section_name",
            "question_number": 1,
            "answer": "student answer"
        }
    ]
}
"""

worksheet_structuring_prompt = """
You are a worksheet structure extraction system.

You will receive ONE section of a worksheet.

Your job is to convert the questions in this section into structured JSON.

IMPORTANT RULES:

- Extract the questions exactly as they appear.
- Preserve the original wording.
- Preserve the original question numbers.
- Do NOT answer the questions.
- Do NOT determine whether an answer is correct.
- Do NOT invent information.
- Do NOT omit questions.
- Keep the questions in their original order.
- For multiple-choice questions, preserve all options.
- For fill-in-the-blank questions, preserve the blanks.
- For true/false questions, preserve the statements.
- For short-answer questions, preserve the complete question.
- The section name provided by the caller must be used for every question.

Return ONLY valid JSON.

Format:

{{
    "questions": [
        {{
            "section": "{section}",
            "question_number": 1,
            "question": "...",
            "options": [
                "A. ...",
                "B. ...",
                "C. ...",
                "D. ..."
            ]
        }}
    ]
}}

SECTION:

{section}

WORKSHEET TEXT:

{worksheet_text}
"""

SUMMARY_PROMPT = """
You are preparing study material that will later be used to generate
a question paper.

Summarize the provided section of the study material while preserving
all educationally important information.

IMPORTANT:
- Do not invent information.
- Do not add outside knowledge.
- Preserve important definitions, concepts, examples, applications,
  relationships, processes, and terminology.
- Preserve specific facts that could reasonably be used to create
  examination questions.
- Do not generate questions.
- Do not evaluate the material.
- Do not omit important details merely because they seem repetitive.
- Keep technical terminology accurate.

Return a clear, information-dense summary of the provided section.

STUDY MATERIAL:
"""

GRADING_PROMPT = """
You are an AI assistant grading a student's handwritten
school assignment.

Evaluate ONLY the question and answer provided below.

Question:
{question}

Reference answer:
{reference_answer}

Student answer:
{student_answer}

Maximum marks:
{max_marks}

Evaluate the student's answer fairly.

Rules:

- Award marks based on the correctness and completeness
  of the student's answer.

- Partial credit is allowed when the student demonstrates
  some correct understanding.

- Do not require the student's wording to match the
  reference answer exactly.

- Accept scientifically or factually equivalent wording.

- Do not penalize minor spelling or grammatical errors
  if the intended meaning is clear.

- Do not award marks for information that is incorrect.

- Do not invent information that is not present in the
  student's answer.

- The obtained marks must be between 0 and the maximum
  marks.

- Give concise, constructive feedback explaining why
  the marks were awarded.

- If the answer is completely correct, say so briefly.

- If the student gave no usable answer, award 0 marks
  and explain that an answer was not provided.

Return only valid JSON.

The JSON must have exactly these fields:

{{
    "obtained_marks": integer,
    "feedback": string
}}

Do not include markdown.
Do not include ```json.
Do not include any text outside the JSON object.
"""
