# AI-Powered Teacher Management System

An AI-powered educational management platform built with **Python, Streamlit, LangChain, RAG, Groq, and Pydantic**. The system helps teachers automate assessment creation, evaluate student assignments using rubric-based AI grading, manage attendance, and monitor student performance through interactive analytics.

## Key Features

- **AI Exam & Quiz Generation:** Generate syllabus-aligned exams and quizzes using uploaded course materials and RAG.
- **Automated Assignment Evaluation:** Evaluate student submissions against predefined grading rubrics and generate scores with detailed feedback.
- **Structured AI Outputs:** Validate generated questions, grading results, scores, and feedback using Pydantic.
- **Attendance Management:** Record, manage, and monitor student attendance.
- **Performance Analytics:** Track student results, assessment scores, and attendance through interactive dashboards.
- **Centralized Teacher Dashboard:** Manage assessments, grading, attendance, and student performance in one interface.

## Tech Stack

- **Python** · **Streamlit** · **LangChain** · **Groq API** · **RAG** · **Pydantic** · **Vector Database**

## How It Works

### 1. Syllabus Processing (RAG)

- Upload course syllabi and educational documents.
- Split documents into smaller text chunks.
- Generate embeddings and store them in a vector database.
- Retrieve relevant syllabus content during assessment generation.

### 2. AI-Based Generation and Evaluation

- LangChain manages prompts, retrieval, and communication with Groq models.
- Generate syllabus-grounded exams and quizzes.
- Evaluate assignments using predefined grading rubrics.
- Validate structured questions, marks, scores, and feedback using Pydantic.

### 3. Teacher Dashboard

- Generate and manage assessments.
- Review AI-evaluated assignments and feedback.
- Record and monitor student attendance.
- Analyze academic performance through interactive dashboards.

## Future Improvements

- **AI Virtual Teacher:** Develop an interactive AI teacher interface that delivers lessons, explains concepts, and answers student questions.
- **AI-Generated Teaching Slides:** Automatically create educational presentation slides from course syllabi and uploaded learning materials.
- **AI Video Lectures:** Generate video-style lectures with AI voice narration, synchronized slides, and topic-based explanations for self-paced learning.
- **Interactive Practical Labs:** Introduce AI-guided virtual labs where students can perform practical exercises, complete experiments, and receive step-by-step assistance.
- **AI Teaching Assistant:** Provide a conversational learning assistant to help students understand difficult concepts, revise lessons, and practice independently.
- **Adaptive Learning:** Personalize lesson content, explanations, and question difficulty according to individual student performance.
- **Plagiarism Detection:** Identify potentially duplicated student submissions and support academic integrity.
- **Student Progress Reports:** Generate detailed academic performance and attendance reports.
- **Advanced Learning Analytics:** Provide deeper insights into student engagement, learning progress, and assessment outcomes.

## Getting Started

### Prerequisites

- Python 3.10+
- Groq API Key
- Git

### Installation

Clone the repository and navigate to the project directory:

```bash
git clone <your-repository-url>
cd <your-project-folder>
```

Create a virtual environment:

```bash
python -m venv venv
```

**Activate the virtual environment:**

Windows:

```bash
venv\Scripts\activate
```

Linux / macOS:

```bash
source venv/bin/activate
```

**Install dependencies:**

```bash
pip install -r requirements.txt
```

### Environment Variables

Create a `.env` file in the project root and add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

### Run the Application

```bash
streamlit run home.py
```

## Contributing

Contributions, bug reports, suggestions, and feature requests are welcome. Feel free to open an issue or submit a pull request.
