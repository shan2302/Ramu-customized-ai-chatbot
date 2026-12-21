import re
from pathlib import Path

from ..config import KNOWLEDGE_PATH

class KnowledgeUnavailable(Exception):
    pass

def load_sections(path: Path = KNOWLEDGE_PATH):
    sections = []
    sources = [path]
    syllabus_path = path.parent / "syllabus_knowledge.md"
    if path.resolve() == KNOWLEDGE_PATH.resolve() and syllabus_path.exists():
        sources.append(syllabus_path)
    for source in sources:
        try:
            content = source.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            raise KnowledgeUnavailable("The study knowledge file is missing or unreadable. Check backend/app/knowledge/knowledge.md and syllabus_knowledge.md.") from exc
        chunks = re.split(r"(?m)(?=^##\s+)", content)
        for chunk in chunks:
            chunk = chunk.strip()
            if chunk.startswith("## ") and len(chunk) > 4:
                sections.append(chunk)
    if not sections:
        raise KnowledgeUnavailable("The study knowledge file contains no readable sections.")
    return sections

def terms(text):
    words = {w.lower() for w in re.findall(r"[a-zA-Z][a-zA-Z0-9-]{2,}", text)}
    lowered = text.lower()
    # Preserve common CS notation that ordinary word tokenization drops.
    # A* is the standard name of an informed search algorithm.
    if re.search(r"(?<![a-z0-9])a\s*\*(?![a-z0-9])", lowered):
        words.update({"astar", "a-star", "search", "heuristic", "algorithm", "pathfinding"})
    if re.search(r"\b(?:5th|fifth)(?!\s+edition\b)(?:[-\s]+(?:sem(?:ester)?))?\b", lowered):
        words.update({"fifth", "semester"})
    if re.search(r"\b(?:6th|sixth)(?!\s+edition\b)(?:[-\s]+(?:sem(?:ester)?))?\b", lowered):
        words.update({"sixth", "semester"})
    for kind, num in re.findall(r"\b(module|experiment)[-\s]*(\d+)\b", lowered):
        words.add(f"{kind}-{num}")
    words = {w[:-1] if w.endswith("s") and len(w) > 4 else w for w in words}
    typo_aliases = {
        "funciton": "function",
    }
    words.update(typo_aliases[word] for word in tuple(words) if word in typo_aliases)
    abbreviations = {w.lower() for w in re.findall(
        r"\b(?:ai|ml|llm|api|http|https|sql|dbms|dsa|oop|os|cn|se|toc|cv|nlp|ir|tcp|udp|ip|dns|jvm|jdk|jre|html|css|json|osi|ram|rom|cpu|gpu|git|ci|cd|pca|knn|ann|rl|pda|dfa|nfa|cfg|j2ee|jdbc|jsp)\b",
        text, re.I,
    )}
    words.update(abbreviations)
    if "ai" in abbreviations:
        words.update({"artificial", "intelligence"})
    if "ml" in abbreviations:
        words.update({"machine", "learning"})
    if "llm" in abbreviations:
        words.update({"large", "language", "model"})
    expansions = {
        "dbms": {"database", "management", "system"},
        "dsa": {"data", "structure", "algorithm"},
        "oop": {"object", "oriented", "programming"},
        "os": {"operating", "system"},
        "cn": {"computer", "network"},
        "se": {"software", "engineering"},
        "toc": {"theory", "computation", "automata"},
        "cv": {"computer", "vision"},
        "nlp": {"natural", "language", "processing"},
        "ir": {"information", "retrieval"},
        "tcp": {"transmission", "control", "protocol"},
        "udp": {"user", "datagram", "protocol"},
        "ip": {"internet", "protocol"},
        "dns": {"domain", "name", "system"},
        "jvm": {"java", "virtual", "machine"},
        "jdk": {"java", "development", "kit"},
        "jre": {"java", "runtime", "environment"},
        "osi": {"open", "systems", "interconnection"},
        "ci": {"continuous", "integration"},
        "cd": {"continuous", "deployment", "delivery"},
        "pca": {"principal", "component", "analysis"},
        "knn": {"nearest", "neighbor"},
        "ann": {"artificial", "neural", "network"},
        "rl": {"reinforcement", "learning"},
        "pda": {"pushdown", "automaton"},
        "dfa": {"deterministic", "finite", "automaton"},
        "nfa": {"nondeterministic", "finite", "automaton"},
        "cfg": {"context", "free", "grammar"},
        "jdbc": {"java", "database", "connectivity"},
        "jsp": {"java", "server", "pages"},
    }
    for abbreviation, expanded in expansions.items():
        if abbreviation in abbreviations:
            words.update(expanded)
    return words

def retrieve(query, sections=None, limit=3, max_chars=6500):
    sections = sections if sections is not None else load_sections()
    # Generic prompt/domain words should not make a section appear relevant on their own.
    stop = {
        "computer", "science", "explain", "what", "about", "please", "tell", "give",
        "make", "create", "help", "define", "describe", "difference", "compare",
        "example", "examples", "advantages", "disadvantages", "types", "using",
        "used", "related", "recipe", "are", "is", "was", "were", "the", "and",
        "for", "with", "from", "that", "this", "list", "all", "name", "show",
        "which", "how", "many", "there", "have", "has", "does", "can", "you",
        "subject", "course", "syllabus", "detail", "details",
    }
    raw_q = terms(query)
    q = raw_q - stop
    if not q:
        q = raw_q
    overview_words = {"subject", "course", "syllabus", "list", "all", "overview", "index", "offered"}
    specific_q = q - {"fifth", "sixth", "semester"} - overview_words
    wants_overview = bool(raw_q & overview_words) or not specific_q
    course_codes = set(re.findall(r"\b(?:bcs|bai|bis|bcsl|bail)[a-z0-9]{2,}\b", query.lower()))

    scored = []
    for index, section in enumerate(sections):
        heading = section.splitlines()[0] if section else ""
        heading_lower = heading.lower()
        section_terms = terms(section) - stop
        heading_terms = terms(heading) - stop
        overlap = q & section_terms
        if not overlap:
            continue
        score = len(overlap) / max(1, len(q))
        heading_overlap = q & heading_terms
        score += 0.35 * (len(heading_overlap) / max(1, len(q)))

        if course_codes and any(code in heading_lower for code in course_codes):
            score += 1.5

        if wants_overview and "syllabus course index" in heading_lower:
            if ("fifth" in q and "fifth semester" in heading_lower) or ("sixth" in q and "sixth semester" in heading_lower):
                score += 2.0

        # Avoid ranking a 5th-semester section above 6th-semester sections when only 6th is asked (and vice versa).
        if "fifth" in q and "sixth" not in q and heading_lower.startswith("## sixth semester"):
            score *= 0.25
        elif "sixth" in q and "fifth" not in q and heading_lower.startswith("## fifth semester"):
            score *= 0.25

        scored.append((score, index, section))
    ranked = sorted(scored, key=lambda item: (-item[0], item[1]))
    selected_items = []
    # When a comparison explicitly names both semesters, include evidence from each.
    if {"fifth", "sixth"}.issubset(q):
        for semester in ("fifth semester", "sixth semester"):
            match = next((item for item in ranked if semester in item[2].lower()), None)
            if match:
                selected_items.append(match)
    selected_items.extend(item for item in ranked if item not in selected_items)
    selected = [s for _, _, s in selected_items[:limit]]
    bounded = []
    remaining = max_chars
    for section in selected:
        if remaining <= 0:
            break
        bounded.append(section[:remaining])
        remaining -= len(section)
    return bounded

DOMAIN_TERMS = terms("""
computer science artificial intelligence machine learning deep learning neural network programming python java javascript typescript C C++ C# code algorithm data structure data structures algorithms complexity Big O recursion sorting searching arrays linked lists stacks queues trees graphs hash maps heaps pointers memory allocation object oriented programming OOP classes inheritance polymorphism encapsulation abstraction design patterns software engineering requirements agile SDLC project management quality assurance testing unit integration acceptance regression testing compiler design lexical analysis parsing syntax semantics intermediate code code generation automata theory computation DFA NFA regular expressions context free grammar pushdown automata Turing machines operating systems processes threads scheduling synchronization deadlocks memory management virtual memory paging file system concurrency IPC database DBMS SQL relational database normalization transactions ACID indexing NoSQL keys query schema API HTTP HTTPS REST JSON XML HTML CSS React frontend backend web development Java servlets JSP JDBC JVM JDK JRE mobile Android SQLite computer networks TCP UDP IP DNS OSI routing switching Ethernet sockets cloud computing virtualization containers Docker Kubernetes AWS Azure Google Cloud distributed systems RPC consistency replication consensus blockchain cryptography hashing digital signatures cybersecurity authentication authorization encryption privacy vulnerabilities network security DevOps Git version control continuous integration continuous deployment CI CD Maven Gradle Jenkins Ansible Azure DevOps statistics probability linear algebra optimization data science data visualization regression classification clustering Bayesian decision trees reinforcement learning Markov Q learning SARSA neural networks perceptron transformers generative AI LLM embeddings prompt engineering retrieval augmented generation RAG NLP information retrieval search engines computer vision image processing image enhancement segmentation morphology pattern recognition computer graphics OpenGL transformations shading discrete mathematics logic set theory relations functions combinatorics mobile application development software testing TOSCA cloud storage virtualization quantum computing qubits superposition entanglement quantum gates quantum circuits quantum algorithms BCS501 BCS502 BCS503 BCSL504 BCS515A BAI515A BCS515B BCS515C BCS515D BCS508 BCS601 BCS602 BCS613A BCS613B BCS613C BCS613D BCS654A BCS654B BIS654C BAI654D BCSL606 BIS657A BAIL657C BCSL657D
""") | {"fifth", "sixth", "semester"}
DOMAIN_TERMS.update({"astar", "a-star", "pathfinding", "heuristic"})
OUT_OF_SCOPE_REPLY = "I'm designed to help with computer science and AI studies. I can explain topics, solve study doubts, prepare notes, generate MCQs or viva questions, and summarize study material. Please ask a question related to these subjects."
SCOPE_STOP_WORDS = {
    "the", "what", "which", "when", "where", "why", "how", "is", "are", "can", "could", "would",
    "should", "please", "tell", "show", "give", "make", "best", "recipe", "explain", "about",
}
def is_in_scope(text, history=None):
    query_terms = terms(text) - SCOPE_STOP_WORDS
    if query_terms & DOMAIN_TERMS:
        return True
    # Include every indexed syllabus term so valid subtopics are not rejected
    # merely because they are not in the compact general-domain vocabulary.
    syllabus_terms = set()
    for section in load_sections():
        syllabus_terms.update(terms(section))
    if query_terms & syllabus_terms:
        return True
    # Shared uploads may extend the app's study domain beyond the bundled syllabus.
    from .. import database
    for document in database.shared_document_text():
        if query_terms & (terms(document["filename"] + " " + document["extracted_text"]) - SCOPE_STOP_WORDS):
            return True
    if history:
        context_text = " ".join(m.get("content", "") for m in history[-4:])
        context_terms = terms(context_text) - SCOPE_STOP_WORDS
        if (context_terms & DOMAIN_TERMS) or (context_terms & syllabus_terms):
            return True
    return False
