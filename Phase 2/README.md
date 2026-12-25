# Ramu Phase 2: Offline Study Chatbot

This is the Phase 2 version of the Phase 1 Ramu study chatbot. It keeps the same React/Vite frontend and FastAPI backend project layout, but its chat path is designed for local facts and rules instead of a hosted AI provider. The original Phase 1 study knowledge files are retained in `backend/app/knowledge/` as source material.

## Current state

- Phase 2 is an offline, rule-based study assistant. Its current knowledge base contains 450 facts, 22 rules, 23 courses, and 82 searchable concept entries sourced from the local project knowledge files.
- Natural-language questions cover every course, module, and practical experiment listed in the local 5th/6th-semester syllabus. Definition-style questions search concept entries before falling back to a course summary.
- The chat UI renders Markdown lists, headings, code, and scrollable tables; users can choose backward chaining, forward chaining, or resolution. Proof explanations and answer actions are shown with each applicable response.
- Browser-local features include chat history, saved answers, chat export, feedback, dark theme, proof SVG/PNG export, user-authored flashcards, and keyword search over local text/Markdown/CSV/JSON files. Uploaded files do not become chatbot knowledge.
- Intent recognition uses editable patterns in `backend/app/intents.py`. The chat API does not use a language model or external AI provider.
- Automated Phase 2 tests exercise all 23 courses, every listed module and experiment, all concept definitions, and selected forward/backward inference cases.

### Known limitations

- Resolution remains available as a strategy, but the symbolic query `prepared(Shantanu, AI)` currently returns `not_proved` with that strategy. This does not mean the claim is false; the team must verify and complete resolution proof coverage before presenting it as fully validated.
- Answers are limited to verified local content. An unrecognized question or a missing proof cannot be answered like an open-ended generative model.
- This is not full Phase 1 feature parity. Phase 1's “image generation” renders provider-generated diagram structures; Phase 2 exports proof traces as SVG/PNG only. Phase 2 does not generate notes, MCQs, viva questions, summaries, code explanations, or flashcards. Flashcards are authored by users. Online video search, server-side OCR/file extraction, and server-backed feedback are not included.

## Run locally

Backend, from the `backend` directory:

```bash
python -m venv .venv
# Activate the environment for your shell, then:
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend, in another terminal from `frontend`:

```bash
npm install
npm run dev
```

Open the local Vite URL, normally `http://localhost:5173`. The frontend talks only to the local FastAPI server at `http://localhost:8000`.

## Team checks before submission

1. Review and verify the local facts, rules, and retrieved syllabus content against the official course material.
2. Personally understand and explain the inference implementation and prepare the required forward-, backward-, and resolution-proof examples, including YES and NO cases. The current resolution limitation must be addressed by the team.
3. Confirm the remaining assignment-specific comparison and report claims using the team's own measurements, and disclose AI assistance accurately.
4. Re-run the backend tests from `backend` and the production build from `frontend` after any changes.
