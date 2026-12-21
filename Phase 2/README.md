# Ramu Phase 2: Offline Study Chatbot

This is the Phase 2 version of the Phase 1 Ramu study chatbot. It keeps the same React/Vite frontend and FastAPI backend project layout, but its chat path is designed for local facts and rules instead of a hosted AI provider. The original Phase 1 study knowledge files are retained in `backend/app/knowledge/` as source material.

## Current state

- A local chat interface lets users choose forward or backward chaining and displays intent labels and proof explanations returned by the team's engine.
- Chat transcripts and saved answers persist in the browser; conversations can be reopened, deleted, or exported.
- Proof traces can be exported as SVG or PNG diagrams without an AI service, and the interface supports a local dark theme.
- Text, Markdown, CSV, and JSON files can be stored and keyword-searched locally; these files are not used to generate chatbot answers.
- Students can author and review their own flashcards offline, and mark answers helpful or not helpful locally.
- Intent recognition uses editable regular-expression patterns in `backend/app/intents.py`.
- `backend/app/knowledge_base.py` has empty fact and rule lists for the team to author and verify.
- `backend/app/inference.py` intentionally contains student TODOs. The team must personally implement `unify()`, `forward_chain()`, and `backward_chain()` as the assignment requires.
- Symbolic queries use the form `predicate(argument, ...)`; ordinary-language questions need a domain-specific parser, which the team must complete.
- No AI API client or language model is part of this Phase 2 chat implementation.

The knowledge base is empty until the team authors and verifies domain facts and at least 15 first-order rules. Before the inference functions are implemented, the chat reports that the engine is a starter. Once implemented, absence of proof must not be presented as proof of falsehood.

This is a partial offline port, not full Phase 1 feature parity. Phase 1's “image generation” is a provider-generated diagram structure rendered as SVG/PNG, not arbitrary picture generation. Phase 2 exports proof-trace diagrams when the team's engine returns an explanation; it does not generate the other diagram types.

Phase 2 also does not include provider-generated notes, exam answers, MCQs, viva questions, summaries, step-by-step explanations, flashcard generation, code explanations, answer simplification, or topic comparisons. Flashcards are manually authored by users. Online video search, server-side shared file extraction/OCR, and server-backed feedback are not included. The local text-file library supports keyword search only and is deliberately separate from inference, so uploaded text cannot become an unverified chatbot answer.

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

## Assignment work remaining for the team

1. Agree on the Phase 1 domain and list the intents the chatbot must recognize; adjust the patterns to your query set.
2. Convert the existing domain knowledge into checked facts and at least 15 first-order rules in `knowledge_base.py`.
3. Add a domain-specific natural-language parser, missing-information follow-ups, and conversation-aware `Why?` explanations.
4. Prepare three proof-tree examples (including YES and NO) for forward chaining, backward chaining, and resolution.
5. Run the same 10 queries through both chatbots and complete the comparison and report, including the team’s AI-use declaration.

## Assignment requirements to complete

1. Keep the same domain as Phase 1 and complete/tune intent recognition.
2. Convert verified Phase 1 domain knowledge into facts and at least 15 first-order rules.
3. Personally implement and explain unification, forward chaining, backward chaining, dialogue follow-ups, and "Why?" proof traces.
4. Prepare three queries, including YES and NO cases, with forward/backward proof trees and resolution-by-contradiction trees.
5. Run the same 10 varied queries through both phases, record correctness, paraphrase handling, hallucinations, response time, cost, and offline behavior, then prepare the report.
6. Disclose all AI assistance accurately. The assignment requires students to write the inference engine, domain rules, and comparison themselves.

Write focused tests for the team's inference implementation and run them from `backend` before submission.
