"""Focused unit and API tests for Phase 2 inference, intents, and 5th/6th semester syllabus QA."""

import unittest

from fastapi.testclient import TestClient

from app.inference import backward_chain, forward_chain, unify
from app.intents import recognize_intent
from app.knowledge_base import CONCEPTS, COURSES_BY_CODE, FACTS, RULES
from app.main import app


class Phase2InferenceTests(unittest.TestCase):
    def test_unify_bindings_and_occurs_check(self):
        subs = unify(("course", "?code", "?title", 5, "Theory"), ("course", "BCS501", "Software Engineering & Project Management", 5, "Theory"))
        self.assertEqual(subs, {"?code": "BCS501", "?title": "Software Engineering & Project Management"})
        self.assertIsNone(unify(("a", "?x"), ("a", ("f", "?x"))))
        self.assertIsNotNone(unify(("prepared", "shantanu", "ai"), ("prepared", "Shantanu", "AI")))

    def test_symbolic_forward_and_backward_chaining_yes_and_no(self):
        for strategy_fn in (
            lambda q: forward_chain(FACTS, RULES, query=q),
            lambda q: backward_chain(q, FACTS, RULES),
        ):
            yes_res = strategy_fn("prepared(Shantanu, AI)")
            self.assertEqual(yes_res["status"], "proved")
            self.assertTrue(yes_res["answer"].startswith("YES"))
            self.assertTrue(yes_res["explanation"])

            rule_res = strategy_fn("next_semester_course(BCS515B, ?next)")
            self.assertEqual(rule_res["status"], "proved")
            self.assertIn("BCS602", rule_res["answer"])
            self.assertIn("BAI654D", rule_res["answer"])

            no_res = strategy_fn("prepared(UnknownStudent, QuantumTeleportation)")
            self.assertEqual(no_res["status"], "not_proved")
            self.assertIn("Absence of proof", no_res["answer"])

    def test_intent_recognition_covers_syllabus_and_rules(self):
        self.assertEqual(recognize_intent("What subjects are in 5th semester?"), "syllabus_list")
        self.assertEqual(recognize_intent("What are the modules in BCS501?"), "module_query")
        self.assertEqual(recognize_intent("Tell me about BCS502 experiments"), "experiment_query")
        self.assertEqual(recognize_intent("Compare 5th and 6th semester"), "comparison")
        self.assertEqual(recognize_intent("Why?"), "why")
        self.assertEqual(recognize_intent("Is Shantanu eligible for BCS501?"), "rule_question")

    def test_api_health_and_all_23_courses_present(self):
        client = TestClient(app)
        health = client.get("/api/health").json()
        self.assertEqual(health["status"], "ok")
        self.assertGreaterEqual(health["rules"], 15)
        self.assertEqual(len(COURSES_BY_CODE), 23)

        for code in COURSES_BY_CODE:
            res = client.post("/api/chat", json={"message": f"What is {code}?", "strategy": "backward"})
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertEqual(data["status"], "proved")
            self.assertIn(code, data["answer"])

    def test_all_concept_definitions_are_retrievable(self):
        client = TestClient(app)
        for concept in CONCEPTS:
            topic = concept["topic"].replace(r"\*", "*").rsplit(" (", 1)[0]
            response = client.post(
                "/api/chat",
                json={"message": f"What is {topic}?", "strategy": "backward"},
            )
            self.assertEqual(response.status_code, 200)
            result = response.json()
            self.assertEqual(result["status"], "proved", topic)
            self.assertIn(concept["definition"], result["answer"], topic)

    def test_every_syllabus_module_and_experiment_is_retrievable(self):
        client = TestClient(app)
        for code, course in COURSES_BY_CODE.items():
            sections = [
                ("Module", number)
                for number, _, _ in course["modules"]
            ] + [
                ("Experiment", number)
                for number, _, _ in course["experiments"]
            ]
            for section, number in sections:
                question = f"What is {section} {number} of {code}?"
                response = client.post(
                    "/api/chat",
                    json={"message": question, "strategy": "backward"},
                )
                self.assertEqual(response.status_code, 200)
                result = response.json()
                self.assertEqual(result["status"], "proved", question)
                self.assertIn(code, result["answer"], question)

    def test_api_semester_questions_forward_and_backward_and_why(self):
        client = TestClient(app)
        questions = [
            ("What subjects are in 5th semester?", ["BCS501", "BCS502", "BCS503", "BCSL504", "BCS515B", "BCS508"]),
            ("What subjects are in 6th semester?", ["BCS601", "BCS602", "BCS613C", "BCS654A", "BAIL657C", "BCSL657D"]),
            ("What is in Module 3 of BCS502?", ["Network Layer", "IPv4", "OSPF", "BGP"]),
            ("What is Experiment 4 in BCS502?", ["CRC-CCITT"]),
            ("What are the practical experiments in DevOps BCSL657D?", ["Experiment 1", "Experiment 12"]),
            ("Compare 5th semester AI (BCS515B) and 6th semester Introduction to AI (BAI654D)", ["BCS515B", "BAI654D"]),
            ("What is A* search?", ["f(n) = g(n) + h(n)"]),
        ]
        for strat in ("backward", "forward"):
            for question, expected_terms in questions:
                resp = client.post("/api/chat", json={"message": question, "strategy": strat})
                self.assertEqual(resp.status_code, 200)
                body = resp.json()
                self.assertEqual(body["status"], "proved", f"{strat} failed on {question}: {body}")
                for term in expected_terms:
                    self.assertIn(term, body["answer"])

        # Stateful "Why?" explanation + follow-up dialogue
        r1 = client.post("/api/chat", json={"message": "prepared(Shantanu, AI)", "strategy": "backward"})
        sid = r1.json()["session_id"]
        why_resp = client.post("/api/chat", json={"session_id": sid, "message": "Why?", "strategy": "backward"})
        self.assertEqual(why_resp.status_code, 200)
        self.assertIn("Proof explanation", why_resp.json()["answer"])

        follow = client.post("/api/chat", json={"message": "Am I eligible for the exam?", "strategy": "backward"})
        self.assertEqual(follow.json()["status"], "follow_up")
        follow2 = client.post(
            "/api/chat",
            json={"session_id": follow.json()["session_id"], "message": "Shantanu BCS501", "strategy": "backward"},
        )
        self.assertEqual(follow2.json()["status"], "proved")
        self.assertIn("YES", follow2.json()["answer"])

        oos = client.post("/api/chat", json={"message": "What is the best pizza recipe?", "strategy": "backward"})
        self.assertEqual(oos.json()["status"], "not_proved")

    def test_verified_syllabus_edge_cases_and_categories(self):
        client = TestClient(app)

        # Programming assignments, complex experiments, activity-based learning, course note, empty resources
        a1 = client.post("/api/chat", json={"message": "What are the programming assignments in BCSL504?", "strategy": "backward"}).json()
        self.assertEqual(a1["status"], "proved")
        self.assertIn("Programming Assignment 1", a1["answer"])
        self.assertIn("Programming Assignment 2", a1["answer"])

        ce = client.post("/api/chat", json={"message": "What are the complex experiments in BCS601?", "strategy": "backward"}).json()
        self.assertEqual(ce["status"], "proved")
        self.assertIn("Challenge Lab", ce["answer"])

        act = client.post("/api/chat", json={"message": "What is the activity based learning in BCS501?", "strategy": "backward"}).json()
        self.assertEqual(act["status"], "proved")
        self.assertIn("Agile tool", act["answer"])

        note = client.post("/api/chat", json={"message": "What is the bridge course note in BCS613D?", "strategy": "backward"}).json()
        self.assertEqual(note["status"], "proved")
        self.assertIn("bridge course", note["answer"])

        no_res = client.post("/api/chat", json={"message": "What is the textbook for BIS657A?", "strategy": "backward"}).json()
        self.assertEqual(no_res["status"], "proved")
        self.assertIn("No textbooks or learning resources are listed", no_res["answer"])

        # Course category filters & disambiguation
        ipcc = client.post("/api/chat", json={"message": "What are the IPCC courses?", "strategy": "backward"}).json()
        self.assertEqual(ipcc["status"], "proved")
        self.assertIn("BCS502", ipcc["answer"])
        self.assertIn("BCS601", ipcc["answer"])

        oe = client.post("/api/chat", json={"message": "What are the open electives in 6th semester?", "strategy": "backward"}).json()
        self.assertEqual(oe["status"], "proved")
        for code in ("BCS654A", "BCS654B", "BIS654C", "BAI654D"):
            self.assertIn(code, oe["answer"])

        ml_lab = client.post("/api/chat", json={"message": "What is Machine Learning Lab?", "strategy": "backward"}).json()
        self.assertEqual(ml_lab["status"], "proved")
        self.assertIn("BCSL606", ml_lab["answer"])
        self.assertNotIn("BCS602", ml_lab["answer"])

        # Multi-topic & syllabus-location queries never return empty answers
        for q, expected in [
            ("Which course teaches Turing machine?", "BCS503"),
            ("Which course teaches Docker and Kubernetes?", "BCS601"),
            ("Which course teaches OpenGL and Bresenham?", "BCS515A"),
            ("Which course teaches Java Servlets and JSP?", "BCS613D"),
            ("What are the prerequisites for BCS602?", "BCS515B"),
            ("What are the prerequisites for BCS501?", "BCSL657D"),
            ("What is the course code of Computer Networks?", "BCS502"),
        ]:
            resp = client.post("/api/chat", json={"message": q, "strategy": "backward"}).json()
            self.assertEqual(resp["status"], "proved", q)
            self.assertIn(expected, resp["answer"], q)

        # Uncovered topics must remain not_proved and never return empty string
        for oos_q in [
            "Which course teaches PageRank?",
            "Which course teaches MapReduce?",
            "Which course teaches RAG and LangChain?",
            "Which course teaches AVL Trees and Graphs?",
        ]:
            resp = client.post("/api/chat", json={"message": oos_q, "strategy": "backward"}).json()
            self.assertEqual(resp["status"], "not_proved", oos_q)
            self.assertTrue(resp["answer"])

        # Forward chaining stateful follow-up works end-to-end
        f1 = client.post("/api/chat", json={"message": "Am I eligible for the exam?", "strategy": "forward"}).json()
        self.assertEqual(f1["status"], "follow_up")
        f2 = client.post("/api/chat", json={"session_id": f1["session_id"], "message": "Shantanu BCS501", "strategy": "forward"}).json()
        self.assertEqual(f2["status"], "proved")
        self.assertIn("YES", f2["answer"])

        # "What is X" / "How does X work" concept & syllabus QA
        how_checks = [
            ("what is A* algorithm", "definition", "f(n) = g(n) + h(n)"),
            ("how does A* algorithm work", "definition", "BCS515B"),
            ("how do Android Activities and Intents work", "definition", "BIS654C"),
            ("what is SQLite in Android", "definition", "SQLite"),
            ("how does fork() work in UNIX", "definition", "BCS515C"),
            ("how does backward chaining work", "definition", "BCS515B"),
            ("what is leaky bucket algorithm", "definition", "BCS502"),
        ]
        for q, expected_intent, expected_text in how_checks:
            r = client.post("/api/chat", json={"message": q, "strategy": "backward"}).json()
            self.assertEqual(r["status"], "proved", q)
            self.assertEqual(r["intent"], expected_intent, q)
            self.assertIn(expected_text, r["answer"], q)


if __name__ == "__main__":
    unittest.main()
