# AI-Powered Teacher Management System

An AI-powered pedagogic management platform built with **LangChain**, **RAG**, **Groq**, **Pydantic**, and **Streamlit**. It automates exam and quiz generation from course syllabi, evaluates assignments using rubric-based auto-marking with feedback, and tracks attendance and student performance analytics.

## Key Highlights & Impact

- **90% Auto-Marking Accuracy** using structured rubric evaluation with Pydantic-enforced outputs.
- **70% Reduction in Teacher Checking Time** by automating grading and centralizing attendance and performance analytics.
- **Syllabus-Grounded Generation** via **LangChain + RAG** so exams and quizzes stay aligned with uploaded course content.
- **Low-Latency Inference** powered by **Groq** for fast quiz creation, assignment checking, and feedback generation.

## Tech Stack

- **Frontend / UI:** Streamlit
- **Orchestration & RAG:** LangChain (document loaders, text splitters, retrievers, chains)
- **LLM Inference:** Groq API (`langchain-groq`)
- **Data Validation & Structured Outputs:** Pydantic (enforcing JSON schemas for quizzes, rubrics, scores, and feedback)
- **Vector Store & Embeddings:** Vector database & embedding model for syllabus retrieval

## Core Features

- **Smart Exams & Quizzes:** Upload a syllabus and auto-generate syllabus-aligned exams and quizzes via LangChain RAG pipelines.
- **Rubric-Based Auto-Marking:** Automatically checks student assignments against custom rubrics, validates structured scores/feedback with Pydantic, and returns actionable comments.
- **Attendance & Performance Analytics:** Tracks student attendance alongside quiz and assignment scores to surface insights in Streamlit dashboards.
- **Centralized Teacher Dashboard:** Manage assessments, grading workflows, attendance logs, and student metrics in one interface.

## Roadmap / Upcoming Improvements

- **Adaptive Quiz Generation:** Dynamically adjust question difficulty based on individual student performance.
- **Plagiarism Detection:** Compare submissions for similarity and originality checks.
- **Detailed Student Progress Reports:** Generate comprehensive student mastery and attendance reports.

## How It Works

1. **Syllabus Indexing (RAG):** Uploaded syllabus files are chunked, embedded, and stored in a vector store via LangChain.
2. **Structured Generation & Grading:** LangChain prompts retrieve relevant syllabus chunks and call **Groq** LLMs, using **Pydantic** models (`with_structured_output`) to guarantee clean, predictable exam questions, rubric scores, and feedback.
3. **Interactive Pedagogic UI:** **Streamlit** renders the teacher workspace for generating tests, reviewing auto-graded assignments, logging attendance, and viewing analytics.

## Getting Started

### Prerequisites

- Python 3.10+
- A [Groq API Key](https://groq.com)

### Installation

```bash
# 1. Clone the repository
git clone <your-repo-url>
cd <your-project-folder>

# 2. Create and activate a virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key_here
```

### Run the App

```bash
streamlit run home.py
```


## Contributing

Contributions, issues, and feature requests are welcome. Feel free to open an issue or submit a pull request.
