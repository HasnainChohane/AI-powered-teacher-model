"""
quiz_service.py — AI writes MCQ quizzes (Structured Output)
"""

from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

from llm import get_llm
from notes_service import chunks_to_text, search_notes

LETTERS = ["A", "B", "C", "D"]


class Question(BaseModel):
    question: str = Field(description="The question text")
    options: list[str] = Field(description="Exactly 4 answer choices, without letters")
    answer: str = Field(description="Letter of the correct option: A, B, C or D")
    explanation: str = Field(description="One short sentence explaining the answer")


class Quiz(BaseModel):
    title: str = Field(description="A short title for the quiz")
    questions: list[Question]


QUIZ_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are an expert teacher who writes clear multiple-choice quizzes for "
            "{grade} students. Every question has exactly 4 options and one correct answer.\n\n"
            "You MUST respond ONLY with valid JSON matching this exact structure:\n"
            '{{"title": "Quiz Title", "questions": [{{"question": "...", "options": ["...", "...", "...", "..."], "answer": "A", "explanation": "..."}}]}}',
        ),
        (
            "human",
            "Create a {difficulty} quiz with {num_questions} questions on the topic: {topic}\n\n"
            "Use these class notes as the main source (may be empty):\n{notes}",
        ),
    ]
)


def generate_quiz(topic, num_questions=5, difficulty="medium", grade="Grade 8", use_notes=False):
    """Returns a Quiz object: quiz.title, quiz.questions[0].options, ..."""
    notes = chunks_to_text(search_notes(topic)) if use_notes else ""

    # method="json_mode" works reliably across all Groq models when JSON is specified in the prompt
    chain = QUIZ_PROMPT | get_llm().with_structured_output(Quiz, method="json_mode")
    return chain.invoke(
        {
            "topic": topic,
            "num_questions": num_questions,
            "difficulty": difficulty,
            "grade": grade,
            "notes": notes or "(no notes)",
        }
    )


def correct_option(question):
    """Turn the answer letter ("B") into the option text."""
    letter = question.answer.strip().rstrip(")").upper()  # "b)" -> "B"
    if letter in LETTERS and LETTERS.index(letter) < len(question.options):
        return question.options[LETTERS.index(letter)]
    return question.answer  # the AI wrote the answer text instead of a letter


def quiz_to_text(quiz, with_answers=True):
    """Turn the quiz into plain text for downloading and printing."""
    lines = [quiz.title, "=" * len(quiz.title), ""]
    for number, q in enumerate(quiz.questions, start=1):
        lines.append(f"Q{number}. {q.question}")
        for letter, option in zip(LETTERS, q.options):
            lines.append(f"   {letter}) {option}")
        if with_answers:
            lines.append(f"   Answer: {q.answer} — {q.explanation}")
        lines.append("")
    return "\n".join(lines)
