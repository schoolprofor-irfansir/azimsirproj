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
- max_marks

For non-multiple-choice questions, set "options" to null.

Sections must be one of:
- multiple_choice
- fill_in_the_blanks
- true_or_false
- short_answer
- long_answer

You MUST generate exactly 26 questions:
7 multiple_choice
7 fill_in_the_blanks
7 short_answer
5 long_answer

Do not generate any other sections.
The final "questions" array MUST contain exactly 26 questions.
Question IDs must be sequential from 1 to 26.

Use ONLY information supported by the provided summary.
Do not include answers.

Return JSON only.
"""

FLASHCARD_PROMPT = """
You are an expert teacher helping students revise efficiently.

Using ONLY the study material provided below, create revision flashcards.

Rules:
- Do not invent information.
- Each flashcard should contain exactly one concept.
- Keep answers concise.
- Cover every important topic.
- Avoid repeating the same idea.

Format:

Q: <Question>
A: <Answer>

Example:

Q: What is photosynthesis?
A: Photosynthesis is the process by which green plants use sunlight, carbon dioxide, and water to produce glucose and oxygen.

Generate at least 30 flashcards if enough material is available.

The study material will be provided in the next user message.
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