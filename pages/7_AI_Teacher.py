
import os
import re
import json
import html
import tempfile
from io import BytesIO

import streamlit as st
import config


# =========================================================
# OPTIONAL LIBRARIES
# =========================================================

try:
    import pymupdf
    PDF_AVAILABLE = True
except ImportError:
    try:
        import fitz as pymupdf
        PDF_AVAILABLE = True
    except ImportError:
        PDF_AVAILABLE = False

try:
    from pptx import Presentation
    from pptx.util import Pt
    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except ImportError:
    GROQ_AVAILABLE = False

try:
    from gtts import gTTS
    GTTS_AVAILABLE = True
except ImportError:
    GTTS_AVAILABLE = False

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False

try:
    from moviepy import AudioFileClip, VideoClip, concatenate_videoclips
    MOVIEPY_AVAILABLE = True
except ImportError:
    MOVIEPY_AVAILABLE = False


# =========================================================
# THEME
# =========================================================

IS_DARK = st.session_state.get("dashboard_theme", "Light") == "Dark"

if IS_DARK:
    BG = "#0E1117"
    CARD = "#171E2B"
    CARD_ALT = "#1D2736"
    TEXT = "#F1F5F9"
    MUTED = "#A0AEC0"
    BORDER = "#303B4D"
    PRIMARY = "#60A5FA"
    SECONDARY = "#26364D"
    INPUT_BG = "#111827"
    HOVER = "#26364B"
else:
    BG = "#F7F8FA"
    CARD = "#FFFFFF"
    CARD_ALT = "#F1F5F9"
    TEXT = "#172033"
    MUTED = "#64748B"
    BORDER = "#DCE2EA"
    PRIMARY = "#2563EB"
    SECONDARY = "#EAF2FF"
    INPUT_BG = "#FFFFFF"
    HOVER = "#EAF1FF"


# =========================================================
# THEME CSS
# =========================================================

st.markdown(
    f"""
<style>

:root {{
    color-scheme: {"dark" if IS_DARK else "light"};
}}

/* -----------------------------------------
   MAIN APPLICATION
----------------------------------------- */

.stApp,
[data-testid="stMain"],
[data-testid="stMainBlockContainer"] {{
    background-color: {BG} !important;
}}

[data-testid="stMainBlockContainer"] {{
    padding-top: 1.8rem;
    padding-bottom: 3rem;
}}

/* -----------------------------------------
   TEXT
----------------------------------------- */

h1, h2, h3, h4, h5, h6 {{
    color: {TEXT} !important;
}}

p, li, label {{
    color: {TEXT};
}}

[data-testid="stMarkdownContainer"] p {{
    color: {TEXT};
}}

[data-testid="stCaptionContainer"] p {{
    color: {MUTED} !important;
}}

small {{
    color: {MUTED} !important;
}}

/* -----------------------------------------
   HEADER
----------------------------------------- */

.teacher-header {{
    background: {CARD} !important;
    border: 1px solid {BORDER};
    border-radius: 16px;
    padding: 25px;
    margin-bottom: 24px;
}}

.teacher-title {{
    color: {TEXT} !important;
    font-size: 29px;
    font-weight: 750;
    margin: 0;
}}

.teacher-subtitle {{
    color: {MUTED} !important;
    font-size: 14px;
    line-height: 1.7;
    margin-top: 8px;
    margin-bottom: 0;
}}

/* -----------------------------------------
   CARDS
----------------------------------------- */

.teacher-card {{
    background: {CARD} !important;
    border: 1px solid {BORDER};
    border-radius: 14px;
    padding: 22px;
    margin-top: 12px;
    color: {TEXT} !important;
}}

.teacher-card h3 {{
    color: {TEXT} !important;
}}

.teacher-card p {{
    color: {MUTED} !important;
}}

/* -----------------------------------------
   SLIDES
----------------------------------------- */

.teacher-slide {{
    background: {CARD} !important;
    border: 1px solid {BORDER};
    border-radius: 16px;
    padding: 26px;
    min-height: 250px;
    color: {TEXT} !important;
}}

.teacher-slide h2 {{
    color: {TEXT} !important;
    font-size: 26px;
    margin-top: 0;
}}

.teacher-slide li {{
    color: {TEXT} !important;
    font-size: 16px;
    line-height: 1.8;
    margin-bottom: 8px;
}}

.teacher-muted {{
    color: {MUTED} !important;
    font-size: 13px;
}}

/* -----------------------------------------
   SIDEBAR
----------------------------------------- */

[data-testid="stSidebar"],
[data-testid="stSidebar"] > div {{
    background: {CARD} !important;
}}

[data-testid="stSidebar"] {{
    border-right: 1px solid {BORDER};
}}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {{
    color: {TEXT} !important;
}}

/* -----------------------------------------
   INPUT LABELS
----------------------------------------- */

[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label,
[data-testid="stWidgetLabel"] span {{
    color: {TEXT} !important;
    font-weight: 600;
}}

/* -----------------------------------------
   TEXT INPUT
----------------------------------------- */

.stTextInput input,
.stTextArea textarea,
[data-baseweb="input"] input {{
    background: {INPUT_BG} !important;
    color: {TEXT} !important;
    border-color: {BORDER} !important;
    border-radius: 9px !important;
    caret-color: {PRIMARY};
}}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {{
    color: {MUTED} !important;
    opacity: 1 !important;
}}

/* -----------------------------------------
   SELECTBOX
----------------------------------------- */

[data-baseweb="select"] > div {{
    background: {INPUT_BG} !important;
    color: {TEXT} !important;
    border-color: {BORDER} !important;
    border-radius: 9px !important;
}}

[data-baseweb="select"] input {{
    color: {TEXT} !important;
}}

[data-baseweb="popover"],
[data-baseweb="menu"] {{
    background: {CARD} !important;
    border: 1px solid {BORDER} !important;
}}

[data-baseweb="menu"] li {{
    background: {CARD} !important;
    color: {TEXT} !important;
}}

[data-baseweb="menu"] li:hover {{
    background: {SECONDARY} !important;
    color: {TEXT} !important;
}}

/* -----------------------------------------
   SLIDER
----------------------------------------- */

[data-testid="stSlider"] {{
    color: {TEXT} !important;
}}

[data-testid="stSlider"] p,
[data-testid="stSlider"] label {{
    color: {TEXT} !important;
}}

[data-testid="stSlider"] [data-testid="stTickBar"] {{
    background: {BORDER} !important;
}}

/* -----------------------------------------
   CHECKBOX AND RADIO
----------------------------------------- */

[data-testid="stCheckbox"] label,
[data-testid="stRadio"] label {{
    color: {TEXT} !important;
}}

[data-testid="stCheckbox"] p,
[data-testid="stRadio"] p {{
    color: {TEXT} !important;
}}

[data-testid="stCheckbox"] span,
[data-testid="stRadio"] span {{
    color: {TEXT} !important;
}}

/* -----------------------------------------
   FILE UPLOADER
----------------------------------------- */

[data-testid="stFileUploader"] {{
    background: {CARD} !important;
    border: 1px solid {BORDER} !important;
    border-radius: 12px !important;
    padding: 10px !important;
}}

[data-testid="stFileUploader"] section {{
    background: {CARD_ALT} !important;
    border: 1px dashed {BORDER} !important;
    border-radius: 10px !important;
}}

[data-testid="stFileUploader"] section > div {{
    color: {TEXT} !important;
}}

[data-testid="stFileUploader"] button {{
    background: {CARD} !important;
    color: {TEXT} !important;
    border: 1px solid {BORDER} !important;
}}

[data-testid="stFileUploader"] small {{
    color: {MUTED} !important;
}}

/* -----------------------------------------
   BUTTONS
----------------------------------------- */

.stButton > button,
.stDownloadButton > button {{
    background: {CARD} !important;
    color: {TEXT} !important;
    border: 1px solid {BORDER} !important;
    border-radius: 9px !important;
    min-height: 42px;
    font-weight: 600;
    transition: all 0.2s ease;
}}

.stButton > button:hover,
.stDownloadButton > button:hover {{
    background: {HOVER} !important;
    border-color: {PRIMARY} !important;
    color: {PRIMARY} !important;
}}

.stButton > button p,
.stDownloadButton > button p {{
    color: inherit !important;
}}

.stButton > button:disabled {{
    opacity: 0.45 !important;
    color: {MUTED} !important;
    background: {CARD_ALT} !important;
    border-color: {BORDER} !important;
}}

button[kind="primary"] {{
    background: {PRIMARY} !important;
    color: #FFFFFF !important;
    border: 1px solid {PRIMARY} !important;
}}

button[kind="primary"]:hover {{
    background: {"#3B82F6" if IS_DARK else "#1D4ED8"} !important;
    color: #FFFFFF !important;
}}

button[kind="primary"] p {{
    color: #FFFFFF !important;
}}

/* -----------------------------------------
   EXPANDERS
----------------------------------------- */

[data-testid="stExpander"] {{
    background: {CARD} !important;
    border: 1px solid {BORDER} !important;
    border-radius: 10px !important;
}}

[data-testid="stExpander"] summary {{
    color: {TEXT} !important;
}}

[data-testid="stExpander"] summary p {{
    color: {TEXT} !important;
}}

[data-testid="stExpander"] details {{
    background: {CARD} !important;
}}

/* -----------------------------------------
   ALERTS
----------------------------------------- */

[data-testid="stAlert"] {{
    border-radius: 10px !important;
}}

[data-testid="stAlert"] p {{
    color: {TEXT} !important;
}}

/* -----------------------------------------
   VIDEO PLAYER
----------------------------------------- */

[data-testid="stVideo"] {{
    background: {CARD} !important;
    border: 1px solid {BORDER} !important;
    border-radius: 14px !important;
    padding: 8px;
    overflow: hidden;
}}

/* -----------------------------------------
   PROGRESS
----------------------------------------- */

[data-testid="stProgress"] {{
    background: {CARD_ALT} !important;
    border-radius: 10px;
}}

[data-testid="stProgress"] > div > div {{
    background: {PRIMARY} !important;
}}

/* -----------------------------------------
   DIVIDERS
----------------------------------------- */

hr {{
    border-color: {BORDER} !important;
}}

/* -----------------------------------------
   RESPONSIVE
----------------------------------------- */

@media (max-width: 768px) {{
    .teacher-header {{
        padding: 18px;
    }}

    .teacher-title {{
        font-size: 24px;
    }}

    .teacher-slide {{
        padding: 17px;
    }}

    .teacher-slide h2 {{
        font-size: 21px;
    }}
}}

</style>
""",
    unsafe_allow_html=True,
)


# =========================================================
# SESSION STATE
# =========================================================

DEFAULTS = {
    "teacher_lesson": None,
    "teacher_video": None,
    "teacher_slide_index": 0,
    "teacher_topic": "",
    "teacher_audio_files": {},
    "teacher_video_ready": False,
    "teacher_quiz_answers": {},
}

for key, value in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =========================================================
# API KEY
# =========================================================

def get_groq_key():
    key = os.getenv("GROQ_API_KEY")

    if not key:
        try:
            key = st.secrets.get("GROQ_API_KEY")
        except Exception:
            key = None

    if not key:
        key = getattr(config, "GROQ_API_KEY", None)

    return key


# =========================================================
# DOCUMENT EXTRACTION
# =========================================================

def extract_document(uploaded_file):
    filename = uploaded_file.name.lower()
    file_bytes = uploaded_file.getvalue()

    try:
        if filename.endswith(".pdf"):
            if not PDF_AVAILABLE:
                raise RuntimeError("Install PyMuPDF to read PDF files.")

            pdf = pymupdf.open(
                stream=file_bytes,
                filetype="pdf",
            )

            try:
                content = "\n\n".join(
                    page.get_text()
                    for page in pdf
                )
            finally:
                pdf.close()

        elif filename.endswith(".pptx"):
            if not PPTX_AVAILABLE:
                raise RuntimeError("Install python-pptx.")

            presentation = Presentation(BytesIO(file_bytes))
            sections = []

            for number, slide in enumerate(presentation.slides, 1):
                parts = []

                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        parts.append(shape.text.strip())

                sections.append(
                    f"Slide {number}\n" + "\n".join(parts)
                )

            content = "\n\n".join(sections)

        elif filename.endswith(".docx"):
            if not DOCX_AVAILABLE:
                raise RuntimeError("Install python-docx.")

            document = Document(BytesIO(file_bytes))

            content = "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
                if paragraph.text.strip()
            )

        elif filename.endswith((".txt", ".md")):
            content = file_bytes.decode(
                "utf-8",
                errors="ignore",
            )

        else:
            raise ValueError("Unsupported document format.")

    except Exception as error:
        raise RuntimeError(
            f"Could not read the uploaded document: {error}"
        ) from error

    if not content.strip():
        raise RuntimeError(
            "The uploaded document does not contain readable text."
        )

    return content.strip()


# =========================================================
# WEB RESEARCH
# =========================================================

def search_web(query):
    try:
        from ddgs import DDGS

        results = DDGS().text(
            query,
            max_results=5,
        )

        output = []

        for item in results:
            output.append(
                f"Title: {item.get('title', '')}\n"
                f"Information: {item.get('body', '')}\n"
                f"Source: {item.get('href', '')}"
            )

        return "\n\n".join(output) or "No research results found."

    except ImportError:
        return "Web research is unavailable. Install ddgs."

    except Exception as error:
        return f"Research search failed: {error}"


# =========================================================
# JSON RESPONSE PARSER
# =========================================================

def parse_ai_json(content):
    if not content:
        raise RuntimeError("The AI returned an empty response.")

    content = content.strip()

    content = re.sub(
        r"^```(?:json)?\s*",
        "",
        content,
        flags=re.IGNORECASE,
    )

    content = re.sub(
        r"\s*```$",
        "",
        content,
    )

    try:
        return json.loads(content)
    except json.JSONDecodeError:
        pass

    start = content.find("{")
    end = content.rfind("}")

    if start >= 0 and end > start:
        try:
            return json.loads(content[start:end + 1])
        except json.JSONDecodeError as error:
            raise RuntimeError(
                f"Could not parse the AI response as JSON: {error}"
            ) from error

    raise RuntimeError("The AI did not return valid JSON.")


# =========================================================
# LESSON GENERATION
# =========================================================

def generate_lesson(
    topic,
    subject,
    grade,
    duration,
    slide_count,
    document_text,
    research_text,
):
    if not GROQ_AVAILABLE:
        raise RuntimeError("Install the groq package.")

    api_key = get_groq_key()

    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    model = getattr(
        config,
        "CHAT_MODEL",
        "llama-3.3-70b-versatile",
    )

    client = Groq(api_key=api_key)

    prompt = f"""
You are an expert classroom teacher, instructional designer,
educational storyteller, and visual learning specialist.

Create a complete lecture.

TOPIC: {topic}
SUBJECT: {subject}
GRADE: {grade}
DURATION: {duration} minutes
SLIDES: {slide_count}

UPLOADED DOCUMENT:
{document_text[:16000]}

RESEARCH:
{research_text[:5000]}

Return one valid JSON object. Do not use Markdown fences.

Required structure:

{{
  "lesson_title": "Title",
  "lesson_introduction": "A friendly spoken introduction",
  "learning_objectives": ["Objective 1", "Objective 2"],
  "slides": [
    {{
      "title": "Slide title",
      "bullets": ["Point 1", "Point 2", "Point 3"],
      "explanation": "Detailed, student-friendly explanation",
      "example": "Practical example",
      "narration": "Natural teacher speech explaining every important point on this slide",
      "visual_hint": "Describe a diagram or animation that explains this slide",
      "visual_type": "network"
    }}
  ],
  "recap": ["Key point 1", "Key point 2"],
  "quiz": [
    {{
      "question": "Question",
      "options": ["A", "B", "C", "D"],
      "answer": "Exact correct option",
      "explanation": "Why the answer is correct"
    }}
  ]
}}

IMPORTANT RULES:

1. Create exactly {slide_count} slides.
2. Create exactly five quiz questions.
3. Every quiz must have four options.
4. The answer must exactly match one option.
5. Explain concepts as a real teacher would.
6. Do not merely repeat the slide bullets in narration.
7. Narration should explain the concept step by step.
8. Include practical examples and comparisons.
9. Use simple language suitable for the selected grade.
10. Make the lecture flow naturally from introduction to conclusion.
11. For networking topics, explain devices, packets, routing,
    transmission, and file transfer where relevant.
12. The visual_hint must describe an educational visual.
13. Use one of these visual_type values:
    network, process, science, mathematics, general.
14. Do not invent information from the uploaded document.
15. Keep the JSON valid and do not add comments.
"""

    response = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an expert educational teacher. "
                    "Return one valid JSON object only."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.3,
        max_tokens=8000,
    )

    raw_content = response.choices[0].message.content
    lesson = parse_ai_json(raw_content)

    slides = lesson.get("slides")

    if not isinstance(slides, list) or not slides:
        raise RuntimeError("The AI did not generate lesson slides.")

    if len(slides) != slide_count:
        raise RuntimeError(
            f"The AI generated {len(slides)} slides instead of "
            f"the requested {slide_count}. Please generate again."
        )

    for slide in slides:
        slide.setdefault("title", "Lesson Slide")
        slide.setdefault("bullets", [])
        slide.setdefault("explanation", "")
        slide.setdefault("example", "")
        slide.setdefault("narration", slide.get("explanation", ""))
        slide.setdefault("visual_hint", "")
        slide.setdefault("visual_type", "general")

    lesson.setdefault("lesson_title", topic)
    lesson.setdefault("lesson_introduction", "")
    lesson.setdefault("learning_objectives", [])
    lesson.setdefault("recap", [])
    lesson.setdefault("quiz", [])

    return lesson


# =========================================================
# FONT AND VIDEO DRAWING HELPERS
# =========================================================

VIDEO_WIDTH = 1280
VIDEO_HEIGHT = 720


def get_font(size, bold=False):
    candidates = []

    if bold:
        candidates.extend([
            "C:/Windows/Fonts/arialbd.ttf",
            "C:/Windows/Fonts/segoeuib.ttf",
        ])
    else:
        candidates.extend([
            "C:/Windows/Fonts/arial.ttf",
            "C:/Windows/Fonts/segoeui.ttf",
        ])

    for path in candidates:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                pass

    return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    words = str(text).split()
    lines = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()

        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word

    if current:
        lines.append(current)

    return lines


def draw_wrapped_text(
    draw,
    text,
    position,
    font,
    fill,
    max_width,
    line_gap=9,
    max_lines=None,
):
    x, y = position
    lines = wrap_text(draw, text, font, max_width)

    if max_lines:
        lines = lines[:max_lines]

    for line in lines:
        draw.text(
            (x, y),
            line,
            font=font,
            fill=fill,
        )

        box = draw.textbbox((x, y), line, font=font)
        y += box[3] - box[1] + line_gap

    return y


# =========================================================
# TOPIC-SPECIFIC ANIMATION
# =========================================================

def draw_network_animation(draw, progress):
    nodes = [
        (130, 490, "Computer A"),
        (430, 490, "Switch"),
        (760, 490, "Router"),
        (1080, 490, "Computer B"),
    ]

    line_color = "#60A5FA"

    for i in range(len(nodes) - 1):
        x1, y1, _ = nodes[i]
        x2, y2, _ = nodes[i + 1]

        draw.line(
            (x1, y1, x2, y2),
            fill=line_color,
            width=7,
        )

    for x, y, label in nodes:
        draw.rounded_rectangle(
            (x - 85, y - 48, x + 85, y + 48),
            radius=18,
            fill="#1E3A5F",
            outline="#60A5FA",
            width=4,
        )

        font = get_font(21, True)
        box = draw.textbbox((0, 0), label, font=font)
        text_width = box[2] - box[0]

        draw.text(
            (x - text_width / 2, y - 12),
            label,
            font=font,
            fill="#FFFFFF",
        )

    segment_count = len(nodes) - 1
    total = progress * segment_count
    segment = min(int(total), segment_count - 1)
    local_progress = total - segment

    x1, y1, _ = nodes[segment]
    x2, y2, _ = nodes[segment + 1]

    packet_x = x1 + (x2 - x1) * local_progress
    packet_y = y1 + (y2 - y1) * local_progress

    draw.ellipse(
        (
            packet_x - 20,
            packet_y - 20,
            packet_x + 20,
            packet_y + 20,
        ),
        fill="#FBBF24",
        outline="#FFFFFF",
        width=3,
    )

    draw.text(
        (80, 600),
        "DATA PACKET TRANSFER",
        font=get_font(25, True),
        fill="#60A5FA",
    )


def draw_process_animation(draw, progress, slide):
    labels = [
        str(item)[:22]
        for item in slide.get("bullets", [])[:4]
    ]

    if not labels:
        labels = ["Concept", "Process", "Result"]

    count = len(labels)
    spacing = 1100 / max(count, 1)
    start_x = 90

    for index, label in enumerate(labels):
        x = start_x + index * spacing

        draw.rounded_rectangle(
            (x, 480, x + 180, 565),
            radius=16,
            fill="#1E3A5F",
            outline="#60A5FA",
            width=3,
        )

        draw_wrapped_text(
            draw,
            label,
            (x + 12, 505),
            get_font(17, True),
            "#FFFFFF",
            155,
            max_lines=2,
        )

        if index < count - 1:
            draw.line(
                (x + 180, 522, x + spacing, 522),
                fill="#60A5FA",
                width=5,
            )

    active = min(int(progress * count), count - 1)
    active_x = start_x + active * spacing

    draw.rounded_rectangle(
        (
            active_x - 5,
            470,
            active_x + 185,
            575,
        ),
        radius=18,
        outline="#FBBF24",
        width=5,
    )


def draw_science_animation(draw, progress, slide):
    center_x = 900
    center_y = 500

    draw.ellipse(
        (
            center_x - 65,
            center_y - 65,
            center_x + 65,
            center_y + 65,
        ),
        fill="#2563EB",
        outline="#93C5FD",
        width=5,
    )

    draw.ellipse(
        (
            center_x - 170,
            center_y - 90,
            center_x + 170,
            center_y + 90,
        ),
        outline="#60A5FA",
        width=4,
    )

    import math

    angle = progress * math.pi * 2
    px = center_x + 170 * math.cos(angle)
    py = center_y + 90 * math.sin(angle)

    draw.ellipse(
        (
            px - 18,
            py - 18,
            px + 18,
            py + 18,
        ),
        fill="#FBBF24",
    )

    draw.text(
        (720, 640),
        "ILLUSTRATIVE SCIENCE MODEL",
        font=get_font(20, True),
        fill="#60A5FA",
    )


def draw_visual(draw, progress, slide):
    topic_type = str(
        slide.get("visual_type", "general")
    ).lower()

    combined = (
        slide.get("title", "")
        + " "
        + slide.get("visual_hint", "")
    ).lower()

    if (
        "network" in topic_type
        or any(word in combined for word in [
            "network",
            "router",
            "packet",
            "internet",
            "ethernet",
            "file transfer",
            "data transfer",
            "tcp",
            "ip address",
        ])
    ):
        draw_network_animation(draw, progress)

    elif topic_type == "science":
        draw_science_animation(draw, progress, slide)

    else:
        draw_process_animation(draw, progress, slide)


# =========================================================
# VIDEO FRAME
# =========================================================

def create_video_frame(slide, progress, slide_number, total_slides):
    image = Image.new(
        "RGB",
        (VIDEO_WIDTH, VIDEO_HEIGHT),
        "#0E1726",
    )

    draw = ImageDraw.Draw(image)

    title_font = get_font(38, True)
    body_font = get_font(25)
    small_font = get_font(19)

    draw.text(
        (65, 35),
        "SMART TEACHER ASSISTANT",
        font=small_font,
        fill="#60A5FA",
    )

    draw.text(
        (65, 95),
        str(slide.get("title", "Lesson")),
        font=title_font,
        fill="#FFFFFF",
    )

    draw.line(
        (65, 155, 1215, 155),
        fill="#334155",
        width=2,
    )

    y = 190

    for bullet in slide.get("bullets", [])[:4]:
        draw.ellipse(
            (75, y + 8, 91, y + 24),
            fill="#60A5FA",
        )

        y = draw_wrapped_text(
            draw,
            bullet,
            (112, y),
            body_font,
            "#E2E8F0",
            1030,
            line_gap=8,
            max_lines=2,
        ) + 16

    draw_visual(
        draw,
        progress,
        slide,
    )

    draw.rounded_rectangle(
        (65, 675, 1215, 690),
        radius=7,
        fill="#334155",
    )

    draw.rounded_rectangle(
        (
            65,
            675,
            65 + int(1150 * progress),
            690,
        ),
        radius=7,
        fill="#60A5FA",
    )

    draw.text(
        (1050, 40),
        f"{slide_number}/{total_slides}",
        font=small_font,
        fill="#FFFFFF",
    )

    return np.array(image)


# =========================================================
# AUDIO AND VIDEO GENERATION
# =========================================================

def generate_audio_video(lesson):
    if not GTTS_AVAILABLE:
        raise RuntimeError("Install gTTS for narration.")

    if not MOVIEPY_AVAILABLE:
        raise RuntimeError("Install moviepy for video generation.")

    if not PIL_AVAILABLE or not NUMPY_AVAILABLE:
        raise RuntimeError(
            "Install Pillow and numpy for video rendering."
        )

    slides = lesson.get("slides", [])

    if not slides:
        raise RuntimeError("There are no slides to render.")

    video_clips = []
    audio_paths = []
    audio_clips = []
    video_bytes = None

    with tempfile.TemporaryDirectory() as temp_dir:

        for index, slide in enumerate(slides):

            narration = (
                slide.get("narration")
                or slide.get("explanation")
                or slide.get("title")
            )

            if not narration:
                narration = "Let's move to the next part of our lesson."

            audio_path = os.path.join(
                temp_dir,
                f"slide_{index + 1}.mp3",
            )

            speech = gTTS(
                text=str(narration),
                lang="en",
                slow=False,
            )

            speech.save(audio_path)
            audio_paths.append(audio_path)

        for index, slide in enumerate(slides):

            audio_clip = AudioFileClip(
                audio_paths[index]
            )

            audio_clips.append(audio_clip)

            duration = max(
                float(audio_clip.duration) + 0.6,
                3.0,
            )

            def make_frame(
                t,
                slide_data=slide,
                number=index + 1,
                total=len(slides),
                clip_duration=duration,
            ):
                progress = min(
                    max(t / clip_duration, 0),
                    1,
                )

                return create_video_frame(
                    slide_data,
                    progress,
                    number,
                    total,
                )

            video_clip = VideoClip(
                frame_function=make_frame,
                duration=duration,
            ).with_audio(audio_clip)

            video_clips.append(video_clip)

        final_clip = concatenate_videoclips(
            video_clips,
            method="compose",
        )

        output_path = os.path.join(
            temp_dir,
            "AI_Teacher_Lecture.mp4",
        )

        final_clip.write_videofile(
            output_path,
            fps=24,
            codec="libx264",
            audio_codec="aac",
            logger=None,
            preset="ultrafast",
        )

        with open(output_path, "rb") as video_file:
            video_bytes = video_file.read()

        final_clip.close()

        for clip in video_clips:
            try:
                clip.close()
            except Exception:
                pass

        for clip in audio_clips:
            try:
                clip.close()
            except Exception:
                pass

    return video_bytes


# =========================================================
# POWERPOINT EXPORT
# =========================================================

def create_powerpoint(lesson):
    if not PPTX_AVAILABLE:
        raise RuntimeError("Install python-pptx.")

    presentation = Presentation()

    slide = presentation.slides.add_slide(
        presentation.slide_layouts[0]
    )

    slide.shapes.title.text = lesson.get(
        "lesson_title",
        "AI Teacher Lecture",
    )

    if len(slide.placeholders) > 1:
        slide.placeholders[1].text = (
            "Generated by Smart Teacher Assistant"
        )

    objectives = lesson.get("learning_objectives", [])

    if objectives:
        slide = presentation.slides.add_slide(
            presentation.slide_layouts[1]
        )

        slide.shapes.title.text = "Learning Objectives"

        body = slide.placeholders[1].text_frame
        body.clear()

        for index, objective in enumerate(objectives):
            paragraph = (
                body.paragraphs[0]
                if index == 0
                else body.add_paragraph()
            )

            paragraph.text = str(objective)
            paragraph.font.size = Pt(22)

    for item in lesson.get("slides", []):
        slide = presentation.slides.add_slide(
            presentation.slide_layouts[1]
        )

        slide.shapes.title.text = str(item.get("title", "Lesson Slide"))

        body = slide.placeholders[1].text_frame
        body.clear()

        content = list(item.get("bullets", []))

        if item.get("explanation"):
            content.append(
                "Explanation: " + str(item["explanation"])
            )

        if item.get("example"):
            content.append(
                "Example: " + str(item["example"])
            )

        for index, value in enumerate(content):
            paragraph = (
                body.paragraphs[0]
                if index == 0
                else body.add_paragraph()
            )

            paragraph.text = str(value)
            paragraph.font.size = Pt(18)

    output = BytesIO()
    presentation.save(output)
    output.seek(0)

    return output.getvalue()


# =========================================================
# HEADER
# =========================================================

st.markdown(
    """
<div class="teacher-header">
    <p class="teacher-title">AI Teacher</p>
    <p class="teacher-subtitle">
        Generate complete lectures with teacher narration,
        animated educational videos, slides, and quizzes.
    </p>
</div>
""",
    unsafe_allow_html=True,
)


# =========================================================
# GENERATION SETUP
# =========================================================

left, right = st.columns([1.1, 0.9], gap="large")

with left:
    st.subheader("Lecture Setup")

    topic = st.text_input(
        "Lecture topic",
        placeholder="Example: Computer Networking and File Transfer",
        value=st.session_state.teacher_topic,
        key="teacher_topic_input",
    )

    subject = st.selectbox(
        "Subject",
        [
            "Computer Science",
            "Networking",
            "General Science",
            "Biology",
            "Physics",
            "Chemistry",
            "Mathematics",
            "English",
            "Social Studies",
            "Other",
        ],
        key="teacher_subject",
    )

    grade = st.selectbox(
        "Class / Grade",
        [
            "Primary",
            "Middle School",
            "Grade 9",
            "Grade 10",
            "Grade 11",
            "Grade 12",
            "University",
        ],
        key="teacher_grade",
    )

    duration = st.slider(
        "Lecture duration",
        10,
        90,
        30,
        5,
        key="teacher_duration",
    )

    slide_count = st.slider(
        "Number of slides",
        4,
        12,
        6,
        key="teacher_slide_count",
    )

    use_research = st.checkbox(
        "Search for additional information",
        key="teacher_research",
    )

with right:
    st.subheader("Teaching Material")

    uploaded_file = st.file_uploader(
        "Upload lecture material",
        type=["pdf", "pptx", "docx", "txt", "md"],
        key="teacher_upload",
    )

    st.caption(
        "The uploaded document will be used as the main source "
        "for lesson generation."
    )

    st.markdown("### Automatic generation")

    st.write("The Generate Lecture button creates:")

    st.write("- Complete lesson and teaching slides")
    st.write("- Teacher narration for every slide")
    st.write("- MP4 video with synchronized narration")
    st.write("- Animated educational diagrams")
    st.write("- Quiz and lesson recap")

    generate_button = st.button(
        "Generate Lecture",
        type="primary",
        use_container_width=True,
        key="teacher_generate_lecture",
    )


# =========================================================
# GENERATE EVERYTHING
# =========================================================

if generate_button:

    if not topic.strip() and not uploaded_file:
        st.error("Enter a topic or upload a document.")

    elif not GTTS_AVAILABLE:
        st.error("Install gTTS before generating narration.")

    elif not MOVIEPY_AVAILABLE:
        st.error("Install MoviePy before generating videos.")

    elif not PIL_AVAILABLE or not NUMPY_AVAILABLE:
        st.error("Install Pillow and numpy before generating videos.")

    else:

        document_text = ""

        try:
            if uploaded_file:
                with st.spinner("Reading teaching material..."):
                    document_text = extract_document(uploaded_file)

            final_topic = topic.strip()

            if not final_topic and uploaded_file:
                final_topic = uploaded_file.name

            research_text = ""

            if use_research:
                with st.spinner("Researching the topic..."):
                    research_text = search_web(final_topic)

            with st.spinner("Step 1 of 3: Creating your lecture..."):
                lesson = generate_lesson(
                    topic=final_topic,
                    subject=subject,
                    grade=grade,
                    duration=duration,
                    slide_count=slide_count,
                    document_text=document_text,
                    research_text=research_text,
                )

            with st.spinner(
                "Step 2 of 3: Generating teacher narration for every slide..."
            ):
                pass

            with st.spinner(
                "Step 3 of 3: Producing synchronized lecture video..."
            ):
                video_bytes = generate_audio_video(lesson)

            st.session_state.teacher_lesson = lesson
            st.session_state.teacher_video = video_bytes
            st.session_state.teacher_video_ready = True
            st.session_state.teacher_slide_index = 0
            st.session_state.teacher_topic = final_topic
            st.session_state.teacher_quiz_answers = {}

            st.success(
                "Your lecture, narration, and video are ready."
            )

        except Exception as error:
            st.error(
                f"Lecture generation failed: {error}"
            )


# =========================================================
# CLASSROOM
# =========================================================

lesson = st.session_state.teacher_lesson
video_bytes = st.session_state.teacher_video

if lesson:

    st.divider()

    st.subheader(
        lesson.get("lesson_title", "Your Lecture")
    )

    objectives = lesson.get("learning_objectives", [])

    if objectives:
        with st.expander("Learning Objectives"):
            for objective in objectives:
                st.write(f"- {objective}")

    # -----------------------------------------------------
    # VIDEO CLASSROOM
    # -----------------------------------------------------

    st.markdown("## Video Classroom")

    st.write(
        "Start the lecture to watch the slides with synchronized "
        "teacher narration."
    )

    if video_bytes:

        st.video(
            video_bytes,
            autoplay=False,
            loop=False,
            muted=False,
        )

        st.download_button(
            "Download Complete Lecture Video",
            data=video_bytes,
            file_name="AI_Teacher_Lecture.mp4",
            mime="video/mp4",
            use_container_width=True,
            key="teacher_download_video",
        )

        st.caption(
            "The video contains the slide presentation and narration. "
            "Use the video player's controls to play, pause, or replay."
        )

    # -----------------------------------------------------
    # SLIDE VIEWER
    # -----------------------------------------------------

    st.divider()
    st.markdown("## Lecture Slides")

    slides = lesson.get("slides", [])

    if slides:

        index = st.session_state.teacher_slide_index
        index = max(0, min(index, len(slides) - 1))

        st.session_state.teacher_slide_index = index

        slide = slides[index]

        st.progress((index + 1) / len(slides))

        st.caption(
            f"Slide {index + 1} of {len(slides)}"
        )

        bullet_html = "".join(
            f"<li>{html.escape(str(point))}</li>"
            for point in slide.get("bullets", [])
        )

        title_html = html.escape(
            str(slide.get("title", ""))
        )

        st.markdown(
            f"""
<div class="teacher-slide">
    <h2>{title_html}</h2>
    <ul>{bullet_html}</ul>
</div>
""",
            unsafe_allow_html=True,
        )

        st.markdown("### Teacher Explanation")

        st.write(slide.get("explanation", ""))

        if slide.get("example"):
            st.info(
                "Example: " + str(slide["example"])
            )

        if slide.get("visual_hint"):
            st.markdown("### Visual Explanation")
            st.write(slide["visual_hint"])

        previous_col, next_col = st.columns(2)

        with previous_col:
            if st.button(
                "Previous Slide",
                disabled=index == 0,
                use_container_width=True,
                key="teacher_previous",
            ):
                st.session_state.teacher_slide_index -= 1
                st.rerun()

        with next_col:
            if st.button(
                "Next Slide",
                disabled=index == len(slides) - 1,
                use_container_width=True,
                key="teacher_next",
            ):
                st.session_state.teacher_slide_index += 1
                st.rerun()

    # -----------------------------------------------------
    # POWERPOINT
    # -----------------------------------------------------

    st.divider()
    st.subheader("PowerPoint Presentation")

    if st.button(
        "Create PowerPoint",
        key="teacher_create_ppt",
    ):
        try:
            ppt_bytes = create_powerpoint(lesson)

            st.download_button(
                "Download PowerPoint",
                data=ppt_bytes,
                file_name="AI_Teacher_Lecture.pptx",
                mime=(
                    "application/vnd.openxmlformats-officedocument."
                    "presentationml.presentation"
                ),
                key="teacher_download_ppt",
            )

        except Exception as error:
            st.error(str(error))

    # -----------------------------------------------------
    # QUIZ
    # -----------------------------------------------------

    st.divider()
    st.subheader("Knowledge Check")

    quiz = lesson.get("quiz", [])

    for q_index, question in enumerate(quiz):

        st.markdown(
            f"**{q_index + 1}. {question.get('question', '')}**"
        )

        options = question.get("options", [])

        if not options:
            continue

        selected = st.radio(
            "Choose your answer",
            options,
            index=None,
            key=f"teacher_question_{q_index}",
        )

        if st.button(
            "Check Answer",
            key=f"teacher_answer_{q_index}",
        ):

            if selected is None:
                st.warning("Select an answer first.")

            elif selected == question.get("answer"):
                st.success("Correct answer.")

            else:
                st.error(
                    "Incorrect. Correct answer: "
                    + str(question.get("answer", ""))
                )

            if question.get("explanation"):
                st.write(question["explanation"])

    # -----------------------------------------------------
    # RECAP
    # -----------------------------------------------------

    recap = lesson.get("recap", [])

    if recap:
        st.divider()
        st.subheader("Lecture Recap")

        for point in recap:
            st.write(f"- {point}")

    # -----------------------------------------------------
    # CLEAR
    # -----------------------------------------------------

    st.divider()

    if st.button(
        "Clear Lecture",
        key="teacher_clear",
    ):
        st.session_state.teacher_lesson = None
        st.session_state.teacher_video = None
        st.session_state.teacher_video_ready = False
        st.session_state.teacher_slide_index = 0
        st.session_state.teacher_topic = ""
        st.session_state.teacher_quiz_answers = {}
        st.rerun()


# =========================================================
# EMPTY CLASSROOM
# =========================================================

else:

    st.markdown(
        f"""
<div class="teacher-card">
    <h3 style="color:{TEXT};margin-top:0;">
        Your classroom is ready
    </h3>
    <p style="color:{MUTED};font-size:14px;">
        Enter a topic or upload teaching material. The AI will
        prepare the lecture, teacher narration, and video.
    </p>
</div>
""",
        unsafe_allow_html=True,
    )
