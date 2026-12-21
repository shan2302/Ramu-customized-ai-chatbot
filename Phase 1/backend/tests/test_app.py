import asyncio
import io
import httpx
import pytest
from zipfile import ZipFile
from types import SimpleNamespace

from app import database
from app.main import app
from app.services import knowledge_service, ai_service
from app.services.document_service import DocumentExtractionError, extract_text
from app.services.prompt_service import assemble_prompt, function_instruction

@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "test.sqlite")
    # Keep the suite independent of whichever provider credentials are in .env.
    monkeypatch.setattr("app.main.config.AI_PROVIDER", "huggingface")
    monkeypatch.setattr("app.main.config.GEMINI_API_KEY", "")
    monkeypatch.setattr("app.main.config.HF_TOKEN", "test-only-not-a-real-token")
    database.initialize_database()
    class ASGITestClient:
        def _call(self, method, path, **kwargs):
            async def execute():
                transport = httpx.ASGITransport(app=app)
                async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
                    return await getattr(client, method)(path, **kwargs)
            return asyncio.run(execute())
        def get(self, path, **kwargs): return self._call("get", path, **kwargs)
        def post(self, path, **kwargs): return self._call("post", path, **kwargs)
        def delete(self, path, **kwargs): return self._call("delete", path, **kwargs)
        def patch(self, path, **kwargs): return self._call("patch", path, **kwargs)
    yield ASGITestClient()

def mock_generation(monkeypatch, text="A short lesson."):
    monkeypatch.setattr("app.main.generate", lambda *a, **k: (text, 23))

def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_empty_input_is_rejected_without_ai(client, monkeypatch):
    def fail(*a, **k):
        raise AssertionError("AI must not be called")
    monkeypatch.setattr("app.main.generate", fail)
    assert client.post("/api/chat", json={"message": "   "}).status_code == 422

def test_invalid_difficulty_and_session_uuid(client):
    assert client.post("/api/chat", json={"message": "Explain AI", "difficulty": "expert"}).status_code == 422
    assert client.get("/api/history/nope").status_code == 422

def test_chat_persists_and_history_is_ordered(client, monkeypatch):
    mock_generation(monkeypatch)
    response = client.post("/api/chat", json={"message": "Explain artificial intelligence", "difficulty": "BEGINNER"})
    assert response.status_code == 200
    data = response.json()
    assert data["usage"]["total_tokens"] == 23
    messages = client.get(f"/api/history/{data['session_id']}").json()["messages"]
    assert [m["role"] for m in messages] == ["user", "assistant"]
    assert messages[1]["latency_ms"] is not None

def test_shared_study_file_upload_is_searchable_and_removable(client, monkeypatch):
    monkeypatch.setattr("app.main.extract_text", lambda name, media_type, data: "Study notes on exclusive locking and semaphore synchronization.")
    uploaded = client.post("/api/knowledge?filename=OS-notes.pdf", content=b"test pdf", headers={"content-type": "application/pdf"})
    assert uploaded.status_code == 200
    assert uploaded.json()["filename"] == "OS-notes.pdf"
    prompt, selected = assemble_prompt("Explain semaphore synchronization", "BEGINNER")
    assert any("OS-notes.pdf" in item for item in selected)
    assert "exclusive locking" in prompt
    assert knowledge_service.is_in_scope("How does exclusive locking work?")
    documents = client.get("/api/knowledge").json()["documents"]
    assert len(documents) == 1
    assert client.delete(f"/api/knowledge/{documents[0]['document_id']}").status_code == 200
    assert client.get("/api/knowledge").json()["documents"] == []

def test_document_text_extraction_validates_types_and_reads_text():
    assert extract_text("lecture.txt", "text/plain", b"Computer networks notes") == "Computer networks notes"
    with pytest.raises(DocumentExtractionError, match="Upload a PDF"):
        extract_text("unsafe.exe", "application/octet-stream", b"not a supported file")

def test_docx_text_extraction():
    buffer = io.BytesIO()
    document_xml = '<w:document xmlns:w="urn:word"><w:body><w:p><w:r><w:t>Database normalization</w:t></w:r></w:p></w:body></w:document>'
    with ZipFile(buffer, "w") as archive:
        archive.writestr("word/document.xml", document_xml)
    text = extract_text("notes.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", buffer.getvalue())
    assert text == "Database normalization"

def test_common_code_markup_and_html_files_extract_text():
    assert extract_text("example.py", "text/x-python", b"def add(a, b): return a + b") == "def add(a, b): return a + b"
    html = b"<h1>Networks</h1><p>TCP reliability</p><script>ignore this</script>"
    assert "TCP reliability" in extract_text("notes.html", "text/html", html)
    assert "ignore this" not in extract_text("notes.html", "text/html", html)

def test_unknown_history_reset_and_feedback(client, monkeypatch):
    mock_generation(monkeypatch)
    assert client.get("/api/history/00000000-0000-0000-0000-000000000001").status_code == 404
    chat = client.post("/api/chat", json={"message": "Explain tokens"}).json()
    assert client.post("/api/feedback", json={"message_id": chat["message_id"], "rating": 0}).status_code == 422
    assert client.post("/api/feedback", json={"message_id": chat["message_id"], "rating": 1}).status_code == 200
    reset = client.post(f"/api/reset/{chat['session_id']}")
    assert reset.status_code == 200
    assert reset.json()["session_id"] != chat["session_id"]

def test_scope_and_knowledge_retrieval():
    assert not knowledge_service.is_in_scope("What is the best pizza recipe?")
    assert knowledge_service.is_in_scope("Explain AI")
    assert knowledge_service.is_in_scope("What is Java?")
    assert knowledge_service.is_in_scope("Heuristic Funcitons")
    sections = knowledge_service.load_sections()
    assert knowledge_service.retrieve("tokens context window", sections)
    assert any("Java programming language" in section for section in knowledge_service.retrieve("Explain Java", sections))
    assert not knowledge_service.retrieve("volcano recipe", sections)


def test_semester_overview_and_course_retrieval():
    sections = knowledge_service.load_sections()
    fifth = knowledge_service.retrieve("What subjects are in 5th semester?", sections)
    assert fifth and "Fifth semester syllabus course index" in fifth[0]
    sixth = knowledge_service.retrieve("What subjects are in 6th semester?", sections)
    assert sixth and "Sixth semester syllabus course index" in sixth[0]
    assert not any("Fifth semester" in s.splitlines()[0] for s in sixth)
    both = knowledge_service.retrieve("Compare 5th and 6th semester subjects", sections)
    assert any("Fifth semester syllabus course index" in s for s in both)
    assert any("Sixth semester syllabus course index" in s for s in both)
    experiments = knowledge_service.retrieve("Tell me about Computer Networks BCS502 experiments", sections)
    assert experiments and "Practical Experiments" in experiments[0]

def test_astar_symbol_is_in_scope_and_retrieves_its_explanation(client):
    assert knowledge_service.is_in_scope("explain me a*")
    selected = knowledge_service.retrieve("explain me a*", knowledge_service.load_sections())
    assert selected and "A* search algorithm" in selected[0]

def test_chat_instruction_requests_diagram_and_avoids_guessing_acronyms():
    instruction = function_instruction("chat", "explain MW with a diagram")
    assert "ramu-graph" in instruction
    assert "do not invent an expansion" in instruction

def test_missing_knowledge_file_and_malformed_mcq(tmp_path):
    with pytest.raises(knowledge_service.KnowledgeUnavailable):
        knowledge_service.load_sections(tmp_path / "missing.md")
    with pytest.raises(ai_service.AIServiceError, match="malformed MCQ"):
        ai_service.parse_mcqs("not json", 1)

def test_prompt_has_four_layers_and_runtime_context():
    prompt, selected = assemble_prompt("Explain neural networks", "ADVANCED", "explain")
    for layer in ("Layer 1", "Layer 2", "Layer 3", "Layer 4"):
        assert layer in prompt
    assert "Selected difficulty: ADVANCED" in prompt
    assert selected

def test_general_computer_science_question_and_study_validation(client, monkeypatch):
    mock_generation(monkeypatch, "Quantum computing is a computer science field that uses quantum states to process information.")
    result = client.post("/api/chat", json={"message": "Explain quantum computing in computer science"})
    assert result.status_code == 200
    assert "quantum computing" in result.json()["reply"].lower()
    assert client.post("/api/study/mcqs", json={"topic": "AI", "count": 30}).status_code == 422

def test_ai_error_status_mapping(client, monkeypatch):
    from app.services.ai_service import AIServiceError
    monkeypatch.setattr("app.main.generate", lambda *a, **k: (_ for _ in ()).throw(AIServiceError("Please wait", 429)))
    response = client.post("/api/chat", json={"message": "Explain artificial intelligence"})
    assert response.status_code == 429
    assert response.json()["detail"] == "Please wait"

def test_missing_api_key_setup_error(monkeypatch):
    monkeypatch.setattr("app.services.ai_service.config.AI_PROVIDER", "huggingface")
    monkeypatch.setattr("app.services.ai_service.config.GEMINI_API_KEY", "")
    monkeypatch.setattr("app.services.ai_service.config.HF_TOKEN", "")
    with pytest.raises(ai_service.AIServiceError, match="HF_TOKEN") as error:
        ai_service.generate("system", "question")
    assert error.value.status == 503

def test_huggingface_router_model_call(monkeypatch):
    calls = {}
    monkeypatch.setattr(ai_service.config, "AI_PROVIDER", "huggingface")
    monkeypatch.setattr(ai_service.config, "GEMINI_API_KEY", "")
    monkeypatch.setattr(ai_service.config, "HF_TOKEN", "test-only-not-a-real-token")
    monkeypatch.setattr(ai_service.config, "HF_MODEL", "Qwen/Qwen3.8-27B:preferred")
    message = SimpleNamespace(content="A grounded answer.")
    response = SimpleNamespace(choices=[SimpleNamespace(message=message)], usage=SimpleNamespace(total_tokens=14))
    class FakeCompletions:
        def create(self, **kwargs):
            calls.update(kwargs)
            return response
    class FakeClient:
        def __init__(self, **kwargs):
            calls["client"] = kwargs
            self.chat = SimpleNamespace(completions=FakeCompletions())
    monkeypatch.setattr(ai_service, "OpenAI", FakeClient)
    answer, tokens = ai_service.generate("Tutor prompt", "Explain tokens", structured=True)
    assert answer == "A grounded answer."
    assert tokens == 14
    assert calls["client"]["base_url"] == "https://router.huggingface.co/v1"
    assert calls["model"] == "Qwen/Qwen3.8-27B:preferred"
    assert "max_tokens" not in calls
    assert "response_format" not in calls

def test_gemini_authentication_failure_uses_configured_provider_fallback(monkeypatch):
    import httpx
    from openai import AuthenticationError
    monkeypatch.setattr(ai_service.config, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(ai_service.config, "GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setattr(ai_service.config, "HF_TOKEN", "test-hf-token")
    monkeypatch.setattr(ai_service.config, "HF_MODEL", "test-model")
    calls = []
    class FakeCompletions:
        def create(self, **kwargs):
            calls.append(kwargs["model"])
            if kwargs["model"] != "test-model":
                raise AuthenticationError("invalid credentials", response=httpx.Response(401, request=httpx.Request("POST", "https://example.test")), body={})
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Fallback answer."))], usage=None)
    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())
    monkeypatch.setattr(ai_service, "OpenAI", FakeClient)
    answer, _ = ai_service.generate("system", "question")
    assert answer == "Fallback answer."
    assert calls == [ai_service.config.GEMINI_MODEL, "test-model"]

def test_gemini_authentication_error_gives_key_recovery_steps_when_no_fallback(monkeypatch):
    import httpx
    from openai import AuthenticationError
    monkeypatch.setattr(ai_service.config, "AI_PROVIDER", "gemini")
    monkeypatch.setattr(ai_service.config, "GEMINI_API_KEY", "test-gemini-key")
    monkeypatch.setattr(ai_service.config, "HF_TOKEN", "")
    class FakeCompletions:
        def create(self, **kwargs):
            raise AuthenticationError("invalid credentials", response=httpx.Response(401, request=httpx.Request("POST", "https://example.test")), body={})
    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions())
    monkeypatch.setattr(ai_service, "OpenAI", FakeClient)
    with pytest.raises(ai_service.AIServiceError, match="Create a fresh Gemini API key"):
        ai_service.generate("system", "question")

def test_huggingface_credit_exhaustion_uses_configured_groq_provider(monkeypatch):
    import httpx
    from openai import APIStatusError
    monkeypatch.setattr(ai_service.config, "AI_PROVIDER", "huggingface")
    monkeypatch.setattr(ai_service.config, "HF_TOKEN", "test-hf-token")
    monkeypatch.setattr(ai_service.config, "GROQ_API_KEY", "test-groq-key")
    monkeypatch.setattr(ai_service.config, "GROQ_MODEL", "test-groq-model")
    calls = []
    class FakeCompletions:
        def __init__(self, provider): self.provider = provider
        def create(self, **kwargs):
            calls.append(self.provider)
            if self.provider == "huggingface":
                raise APIStatusError("credits exhausted", response=httpx.Response(402, request=httpx.Request("POST", "https://example.test")), body={})
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content="Groq fallback answer."))], usage=None)
    class FakeClient:
        def __init__(self, **kwargs):
            self.chat = SimpleNamespace(completions=FakeCompletions("groq" if "groq.com" in str(kwargs["base_url"]) else "huggingface"))
    monkeypatch.setattr(ai_service, "OpenAI", FakeClient)
    answer, _ = ai_service.generate("system", "question")
    assert answer == "Groq fallback answer."
    assert calls == ["huggingface", "groq"]

def test_study_features_and_mcq_validation(client, monkeypatch):
    mock_generation(monkeypatch)
    for path in ("explain", "notes", "viva", "summarize"):
        payload = {"text": "A small paragraph about machine learning."} if path == "summarize" else {"topic": "machine learning", "difficulty": "ADVANCED"}
        assert client.post(f"/api/study/{path}", json=payload).status_code == 200
    monkeypatch.setattr("app.main.generate", lambda *a, **k: ('{"questions":[{"question":"Q?","options":["A","B","C","D"],"answer":"A","explanation":"Reason"}]}', 7))
    mcq = client.post("/api/study/mcqs", json={"topic": "machine learning", "count": 1})
    assert mcq.status_code == 200
    assert mcq.json()["reply"][0]["answer"] == "A"

def test_java_is_treated_as_in_domain(client, monkeypatch):
    mock_generation(monkeypatch, "Java is a programming language that runs on the JVM.")
    response = client.post("/api/chat", json={"message": "What is Java?"})
    assert response.status_code == 200
    assert "designed to help" not in response.json()["reply"]

def test_astar_chat_reaches_ai_instead_of_scope_refusal(client, monkeypatch):
    mock_generation(monkeypatch, "A* is an informed graph-search algorithm.")
    response = client.post("/api/chat", json={"message": "explain me a*"})
    assert response.status_code == 200
    assert "A*" in response.json()["reply"]

def test_conversation_history_and_followup_doubt(client, monkeypatch):
    passed_history = []
    def recording_generate(prompt, instruction, history=None, structured=False, _provider_override=None):
        passed_history.append(list(history or []))
        return f"Response to: {instruction}", 10

    monkeypatch.setattr("app.main.generate", recording_generate)
    # First turn
    r1 = client.post("/api/chat", json={"message": "What is Dijkstra algorithm?"})
    assert r1.status_code == 200
    sid = r1.json()["session_id"]
    assert len(passed_history[0]) == 0  # No prior history on turn 1

    # Second turn (follow-up question using the session_id)
    r2 = client.post("/api/chat", json={"session_id": sid, "message": "Can you give an example of it?"})
    assert r2.status_code == 200
    assert len(passed_history[1]) == 2  # Has turn 1 user query and assistant reply
    assert passed_history[1][0]["content"] == "What is Dijkstra algorithm?"
    assert "Response to: " in passed_history[1][1]["content"]
    assert "designed to help" not in r2.json()["reply"]

def test_server_backed_sessions_search_rename_and_delete(client, monkeypatch):
    mock_generation(monkeypatch)
    first = client.post("/api/chat", json={"message": "Explain binary search"}).json()
    session_id = first["session_id"]
    listing = client.get("/api/sessions?search=binary").json()["sessions"]
    assert listing[0]["id"] == session_id
    assert client._call("patch", f"/api/sessions/{session_id}", json={"title": "Searching notes"}).json()["title"] == "Searching notes"
    assert client.get("/api/sessions?search=Searching").json()["sessions"]
    assert client._call("delete", f"/api/sessions/{session_id}").json()["deleted"] is True
    assert client.get(f"/api/history/{session_id}").status_code == 404

def test_bookmarks_deduplicate_and_flashcards_persist(client):
    saved = client.post("/api/bookmarks", json={"title": "Binary search", "content": "A saved explanation.", "source": "test"})
    duplicate = client.post("/api/bookmarks", json={"title": "Another title", "content": "A saved explanation.", "source": "test"})
    assert saved.status_code == duplicate.status_code == 200
    assert saved.json()["bookmark_id"] == duplicate.json()["bookmark_id"]
    assert len(client.get("/api/bookmarks?search=explanation").json()["items"]) == 1
    created = client.post("/api/flashcards", json={"title": "Search cards", "topic": "Binary search", "cards": [
        {"question": "What does binary search require?", "answer": "Sorted data."},
        {"question": "What is its time complexity?", "answer": "O(log n)."},
    ]})
    assert created.status_code == 200
    set_id = created.json()["set_id"]
    assert len(client.get(f"/api/flashcards/{set_id}").json()["cards"]) == 2
    assert client.delete(f"/api/flashcards/{set_id}").json()["deleted"] is True

def test_practice_hides_answers_until_submission_and_records_progress(client, monkeypatch):
    generated = '{"questions":[{"question":"Which is sorted?","options":["Array A","Array B","Array C","Array D"],"answer":"Array A","explanation":"A is sorted."},{"question":"Select two.","options":["A","B","C","D"],"answer":"B","explanation":"B is right."}]}'
    mock_generation(monkeypatch, generated)
    created = client.post("/api/study/practice", json={"subject": "Data Structures", "topics": ["sorting algorithms"], "count": 2})
    assert created.status_code == 200
    quiz = created.json()
    assert quiz["subject"] == "Data Structures"
    assert "answer" not in quiz["questions"][0]
    question = quiz["questions"][0]
    before = client.get(f"/api/study/practice/{quiz['quiz_id']}").json()["questions"][0]
    assert before["correct_answer"] is None
    checked = client.post(f"/api/study/practice/{quiz['quiz_id']}/questions/{question['question_id']}/answer",
                          json={"choice": "Array A"})
    assert checked.status_code == 200 and checked.json()["is_correct"] is True
    after = client.get(f"/api/study/practice/{quiz['quiz_id']}").json()["questions"][0]
    assert after["correct_answer"] == "Array A" and after["is_correct"] is True
    assert client.get("/api/progress").json() == {"attempted": 1, "correct": 1, "incorrect": 0, "accuracy": 100}

def test_study_tool_validation_and_flashcard_generation(client, monkeypatch):
    payload = '{"cards":[{"question":"What is a stack?","answer":"A LIFO structure."},{"question":"What does LIFO mean?","answer":"Last in, first out."}]}'
    mock_generation(monkeypatch, payload)
    response = client.post("/api/study/tools", json={"tool": "flashcards", "topic": "stack data structure", "count": 2})
    assert response.status_code == 200
    assert len(response.json()["cards"]) == 2
    assert client.post("/api/study/tools", json={"tool": "exam", "answer_format": "invalid"}).status_code == 422

def test_exam_tool_generates_the_user_selected_number_of_question_answer_pairs(client, monkeypatch):
    captured = []
    def record_generation(prompt, instruction, *args, **kwargs):
        captured.append((instruction, kwargs))
        if "Create exactly" in instruction:
            return ('{"questions":[{"question":"What is a deadlock?"},{"question":"Name one deadlock condition."}]}', 12)
        return ('{"answers":[{"answer":"A state where processes wait indefinitely for resources."},{"answer":"Circular wait is one necessary condition."}]}', 12)
    monkeypatch.setattr("app.main.generate", record_generation)
    response = client.post("/api/study/tools", json={
        "tool": "exam",
        "subject": "Operating Systems",
        "topic": "deadlocks",
        "count": 2,
        "answer_format": "5-mark",
    })
    assert response.status_code == 200
    assert "### Question 1. What is a deadlock?" in response.json()["reply"]
    assert "### Question 2. Name one deadlock condition." in response.json()["reply"]
    assert "Create exactly 2 distinct practice questions" in captured[0][0]
    assert "Answer each of these 2" in captured[1][0]
    assert all(kwargs.get("structured") is True for _, kwargs in captured)

def test_exam_tool_accepts_json_with_provider_preface_and_enforces_sensible_answer_size(client, monkeypatch):
    outputs = iter([
        'Here are your questions:\n```json\n{"questions":[{"question":"How does a packet move?"}]}\n```\nHope this helps!',
        '{"answers":[{"answer":"The router checks its destination.\\n\\nExample: A packet is forwarded to the next router.\\n```text\\nHost -> Router -> Network\\n```"}]}',
    ])
    monkeypatch.setattr("app.main.generate", lambda *a, **k: (next(outputs), 1))
    response = client.post("/api/study/tools", json={
        "tool": "exam", "topic": "packet routing", "count": 1, "answer_format": "5-mark",
    })
    assert response.status_code == 200
    assert "Host -> Router -> Network" in response.json()["reply"]

def test_exam_prompt_sets_length_and_relevant_example_diagram_rules(client, monkeypatch):
    captured = []
    def record_generation(prompt, instruction, *args, **kwargs):
        captured.append(instruction)
        return ('{"questions":[{"question":"What is a stack?"}]}', 1) if "Create exactly" in instruction else ('{"answers":[{"answer":"A stack is LIFO."}]}', 1)
    monkeypatch.setattr("app.main.generate", record_generation)
    response = client.post("/api/study/tools", json={
        "tool": "exam", "topic": "stack", "count": 1, "answer_format": "2-mark",
    })
    assert response.status_code == 200
    assert "30–50 words" in captured[1]
    assert "diagram" in captured[1]

def test_exam_tool_recovers_markdown_question_answer_output(client, monkeypatch):
    outputs = iter([
        "### Question 1. What is a queue?\n\n### Question 2. Give an example.",
        '{"answers":[{"answer":"A queue is a FIFO data structure."},{"answer":"A printer queue processes jobs in arrival order."}]}',
    ])
    monkeypatch.setattr("app.main.generate", lambda *a, **k: (next(outputs), 1))
    response = client.post("/api/study/tools", json={"tool": "exam", "topic": "queues", "count": 2})
    assert response.status_code == 200
    assert "### Question 1. What is a queue?" in response.json()["reply"]
    assert "A printer queue processes jobs" in response.json()["reply"]

def test_exam_tool_retries_once_when_output_cannot_be_parsed(client, monkeypatch):
    results = iter(["Here are the questions you requested.", '{"questions":[{"question":"What is a queue?"}]}', '{"answers":[{"answer":"A FIFO data structure."}]}'])
    calls = []
    def generate(prompt, instruction, *args, **kwargs):
        calls.append(instruction)
        return next(results), 5
    monkeypatch.setattr("app.main.generate", generate)
    response = client.post("/api/study/tools", json={"tool": "exam", "topic": "queues", "count": 1})
    assert response.status_code == 200
    assert len(calls) == 3 and "FORMAT CORRECTION" in calls[1]
    assert "A FIFO data structure." in response.json()["reply"]

def test_exam_tool_splits_large_question_sets_into_batches(client, monkeypatch):
    calls = []
    monkeypatch.setattr("app.main.config.AI_PROVIDER", "groq")
    monkeypatch.setattr("app.main.config.GROQ_API_KEY", "test-groq-key")
    monkeypatch.setattr("app.main.config.HF_TOKEN", "test-hf-token")
    def generate(prompt, instruction, *args, **kwargs):
        calls.append((instruction, kwargs.get("_provider_override")))
        if "Create exactly" in instruction:
            count = 5 if "Create exactly 5 distinct" in instruction else 2
            offset = 0 if sum("Create exactly" in item[0] for item in calls) == 1 else 5
            items = ",".join(f'{{"question":"Question {offset + i + 1}?"}}' for i in range(count))
            return '{"questions":[' + items + ']}', 5
        count = 5 if "Answer each of these 5" in instruction else 2
        items = ",".join(f'{{"answer":"Answer {i + 1}."}}' for i in range(count))
        return '{"answers":[' + items + ']}', 5
    monkeypatch.setattr("app.main.generate", generate)
    response = client.post("/api/study/tools", json={"tool": "exam", "topic": "data structures", "count": 7})
    assert response.status_code == 200
    answer_models = [provider for text, provider in calls if "Answer each of" in text]
    assert len(answer_models) == 2 and answer_models[0] != answer_models[1]
    assert response.json()["reply"].count("### Question") == 7

def test_exam_tool_requests_missing_questions_again_when_provider_underfills_batch(client, monkeypatch):
    calls = []
    payloads = [
        '{"questions":[{"question":"What is FIFO?"},{"question":"Name a FIFO structure."}]}',
        '{"questions":[{"question":"Why use a queue?"}]}',
        '{"answers":[{"answer":"First in, first out."},{"answer":"A queue."}]}',
        '{"answers":[{"answer":"To process items in arrival order."}]}',
    ]
    def generate(prompt, instruction, *args, **kwargs):
        calls.append(instruction)
        return payloads.pop(0), 5
    monkeypatch.setattr("app.main.generate", generate)
    response = client.post("/api/study/tools", json={"tool": "exam", "topic": "queues", "count": 3})
    assert response.status_code == 200
    assert len(calls) == 4 and "Create exactly 1 distinct" in calls[1]
    assert response.json()["reply"].count("### Question") == 3

def test_diagram_tool_returns_validated_graph_data(client, monkeypatch):
    graph = '{"title":"A* Search","nodes":[{"id":"start","label":"Start node"},{"id":"score","label":"Calculate f(n) = g(n) + h(n)"},{"id":"goal","label":"Return the path to the goal"}],"edges":[{"from":"start","to":"score"},{"from":"score","to":"goal","label":"lowest f(n)"}]}'
    mock_generation(monkeypatch, graph)
    response = client.post("/api/study/tools", json={"tool": "diagram", "topic": "A* search algorithm", "diagram_type": "mind-map"})
    assert response.status_code == 200
    assert response.json()["diagram"]["title"] == "A* Search"
    assert response.json()["diagram"]["type"] == "mind-map"
    assert len(response.json()["diagram"]["nodes"]) == 3
    assert response.json()["diagram"]["edges"][1]["label"] == "lowest f(n)"

def test_weighted_graph_tool_preserves_edge_costs_and_node_heuristics(client, monkeypatch):
    graph = '{"title":"A* Search Graph","nodes":[{"id":"A","label":"A","heuristic":10},{"id":"B","label":"B","heuristic":15}],"edges":[{"from":"A","to":"B","label":"10"}]}'
    mock_generation(monkeypatch, graph)
    response = client.post("/api/study/tools", json={"tool": "diagram", "topic": "A* search", "diagram_type": "weighted-graph"})
    assert response.status_code == 200
    assert response.json()["diagram"]["type"] == "weighted-graph"
    assert response.json()["diagram"]["nodes"][0]["heuristic"] == 10

def test_database_migration_keeps_existing_sessions(tmp_path, monkeypatch):
    path = tmp_path / "legacy.sqlite"
    import sqlite3
    with sqlite3.connect(path) as conn:
        conn.execute("CREATE TABLE sessions (session_id TEXT PRIMARY KEY, created_at TEXT NOT NULL DEFAULT 'now')")
        conn.execute("INSERT INTO sessions(session_id) VALUES ('existing-session')")
        conn.execute("CREATE TABLE practice_quizzes (quiz_id TEXT PRIMARY KEY, topics_json TEXT NOT NULL, difficulty TEXT NOT NULL, question_count INTEGER NOT NULL, created_at TEXT NOT NULL DEFAULT 'now')")
        conn.execute("INSERT INTO practice_quizzes(quiz_id,topics_json,difficulty,question_count) VALUES ('old-quiz','[]','BEGINNER',0)")
    monkeypatch.setattr(database, "DATABASE_PATH", path)
    database.initialize_database()
    with sqlite3.connect(path) as conn:
        columns = {row[1] for row in conn.execute("PRAGMA table_info(sessions)")}
        assert "title" in columns
        assert conn.execute("SELECT session_id FROM sessions").fetchone()[0] == "existing-session"
        quiz_columns = {row[1] for row in conn.execute("PRAGMA table_info(practice_quizzes)")}
        assert "subject" in quiz_columns
        assert conn.execute("SELECT quiz_id,topics_json FROM practice_quizzes").fetchone() == ("old-quiz", "[]")
