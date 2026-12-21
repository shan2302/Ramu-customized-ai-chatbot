# Ramu — AI Study Partner

Ramu is the existing AI study assistant upgraded with a responsive study workspace, exam and learning tools, persistent saved material, server-backed chat management, and topic practice. The project stays on React/Vite, FastAPI, SQLite, Markdown knowledge retrieval, and the configured server-side AI provider/model.

## Features

- AI chat with recent conversation memory, feedback, safe Markdown, copy, save, simplify, and regenerate actions.
- Existing short notes, MCQs, viva practice, and faithful text summarization.
- Exam preparation: choose a topic, select how many questions to generate, and get a matching answer for each in 2-mark, 5-mark, 10-mark, long-form, or quick-revision format.
- Diagram maker: choose a flowchart, concept map, mind map, system architecture, or weighted graph, then preview or download it as SVG or PNG. Chat diagram requests can render weighted graphs with edge costs and heuristic values.
- Learning videos: search YouTube by topic and language and show up to 10 video links ranked by available like counts (or view counts when like counts are unavailable). This uses yt-dlp and does not require a YouTube Data API key.
- Step-by-step concept explanations adapted to the chosen learning level.
- Generated flashcards with reveal, previous/next, shuffle, and SQLite-backed saved sets.
- Topic-based MCQ quizzes; answers are held on the backend until submission. Results and accuracy are recorded.
- Code explanations for Java, Python, C, C++, and JavaScript. Supplied code is reviewed as text and never executed on the server.
- Answer simplification at four levels, structured topic comparisons, bookmarks, searchable saved items, and searchable/renamable/deletable chat history.
- Shared study library: add files directly from the chat composer or library page. Extracted text from PDF, image, DOCX, PPTX, ODT, HTML, RTF, TXT, Markdown, CSV, JSON, XML, YAML, and common code/data files is saved in SQLite and retrieved for relevant answers across all visitors to the same app instance. Scanned PDFs and images use OCR. Other binary formats may not be readable; files are limited to 8 MB.
- Light and dark themes, responsive navigation, keyboard support, and reduced-motion styling.
- Fifth- and sixth-semester syllabus knowledge plus the additional Computer Science knowledge base.

## Data and migrations

The backend initializes SQLite tables on startup. Existing `sessions` and quiz tables receive missing columns through non-destructive migrations. New tables store bookmarks, flashcard sets/cards, practice quizzes/answers, and extracted shared study-file text. Existing session, message, feedback, and test-result records are preserved. Original uploaded binaries are processed temporarily and are not retained. Back up `backend/data/study_assistant.db` before upgrades as a general database practice.

The app currently has no user authentication. All visitors to the same running instance share its SQLite records and uploaded study-file library; do not upload private or sensitive material. Chat history and bookmarks are also shared by that installation.

## Configuration

Keep the provider and model settings already configured in `backend/.env`. The server reads secrets from that file; frontend code uses only `VITE_API_BASE_URL` and never receives provider credentials. See `backend/.env.example` for variable names with placeholders. Do not copy real keys into source files or commit them.

Optional frontend setting in `frontend/.env`:

```dotenv
VITE_API_BASE_URL=http://localhost:8000
```

## Run locally

From the project root on Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements.txt
# Required for PDF text extraction and OCR on Ubuntu/Debian:
sudo apt install poppler-utils tesseract-ocr
cd backend
uvicorn app.main:app --reload
```

In a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal (normally `http://localhost:5173`). API docs are at `http://localhost:8000/docs`.

## Verification

Backend tests:

```bash
cd backend
python -m pytest -q
```

Frontend production build:

```bash
cd frontend
npm run build
```

Automated tests mock the AI provider; they do not validate live provider credentials or model availability.
