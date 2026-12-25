"""First-order unification, forward/backward chaining, and 5th/6th-semester NL query engine."""

from __future__ import annotations

import re
import unicodedata
from typing import Any

from .knowledge_base import (
    CONCEPTS,
    COURSE_ALIAS_TO_CODE,
    COURSES_BY_CODE,
    FACTS,
    RULES,
    Rule,
)

_SYMBOLIC_QUERY_RE = re.compile(r"^\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\((.*)\)\s*\.?\s*$")
_COURSE_CODE_RE = re.compile(r"\b((?:BCS|BAI|BIS|BCSL|BAIL)[A-Z0-9]{2,})\b", re.I)


def is_variable(term: Any) -> bool:
    return isinstance(term, str) and term.startswith("?")


def _walk(term: Any, subs: dict[str, Any]) -> Any:
    while is_variable(term) and term in subs and subs[term] is not term:
        term = subs[term]
    return term


def apply_substitutions(term: Any, subs: dict[str, Any]) -> Any:
    term = _walk(term, subs)
    if isinstance(term, tuple):
        return tuple(apply_substitutions(item, subs) for item in term)
    if isinstance(term, list):
        return [apply_substitutions(item, subs) for item in term]
    return term


def _occurs_in(var: str, value: Any, subs: dict[str, Any]) -> bool:
    value = _walk(value, subs)
    if var == value:
        return True
    if isinstance(value, (tuple, list)):
        return any(_occurs_in(var, item, subs) for item in value)
    return False


def unify(pattern: Any, fact: Any, substitutions: dict[str, Any] | None = None) -> dict[str, Any] | None:
    """First-order unification with variable bindings and occurs-check."""
    subs = dict(substitutions) if substitutions is not None else {}
    left = _walk(pattern, subs)
    right = _walk(fact, subs)

    if left == right:
        return subs
    if isinstance(left, str) and isinstance(right, str) and not is_variable(left) and not is_variable(right):
        if left.casefold() == right.casefold():
            return subs
    if is_variable(left):
        if left == "?_" or left == "?":
            return subs
        if _occurs_in(left, right, subs):
            return None
        subs[left] = right
        return subs
    if is_variable(right):
        if right == "?_" or right == "?":
            return subs
        if _occurs_in(right, left, subs):
            return None
        subs[right] = left
        return subs
    if isinstance(left, (tuple, list)) and isinstance(right, (tuple, list)):
        if len(left) != len(right):
            return None
        for l_item, r_item in zip(left, right):
            subs = unify(l_item, r_item, subs)
            if subs is None:
                return None
        return subs
    return None


def _split_args(arg_str: str) -> list[str]:
    args: list[str] = []
    current: list[str] = []
    quote: str | None = None
    depth = 0
    for char in arg_str:
        if quote:
            current.append(char)
            if char == quote:
                quote = None
            continue
        if char in ('"', "'"):
            quote = char
            current.append(char)
        elif char == "(":
            depth += 1
            current.append(char)
        elif char == ")":
            depth = max(0, depth - 1)
            current.append(char)
        elif char == "," and depth == 0:
            args.append("".join(current).strip())
            current = []
        else:
            current.append(char)
    tail = "".join(current).strip()
    if tail:
        args.append(tail)
    return args


def _parse_atom(token: str) -> Any:
    token = token.strip()
    if (token.startswith('"') and token.endswith('"')) or (token.startswith("'") and token.endswith("'")):
        return token[1:-1]
    if re.fullmatch(r"-?\d+", token):
        return int(token)
    return token


def parse_symbolic_query(text: str) -> tuple | None:
    match = _SYMBOLIC_QUERY_RE.match(text.strip())
    if not match:
        return None
    predicate = match.group(1)
    raw_args = match.group(2).strip()
    if not raw_args:
        return (predicate,)
    return (predicate, *(_parse_atom(arg) for arg in _split_args(raw_args)))


def _match_body_conjunction(
    goals: list[tuple],
    known_facts: list[tuple],
    subs: dict[str, Any],
) -> list[tuple[dict[str, Any], list[tuple]]]:
    if not goals:
        return [(subs, [])]
    first, rest = goals[0], goals[1:]
    results: list[tuple[dict[str, Any], list[tuple]]] = []
    for fact in known_facts:
        if len(fact) != len(first) or fact[0] != first[0]:
            continue
        next_subs = unify(first, fact, subs)
        if next_subs is not None:
            for final_subs, used in _match_body_conjunction(rest, known_facts, next_subs):
                results.append((final_subs, [fact] + used))
    return results


def _compute_forward_closure(
    facts: list[tuple],
    rules: list[Rule],
    max_iterations: int = 8,
) -> tuple[list[tuple], dict[tuple, dict[str, Any]]]:
    known = list(dict.fromkeys(facts))
    known_set = set(known)
    provenance: dict[tuple, dict[str, Any]] = {
        fact: {"type": "fact", "statement": fact} for fact in known
    }

    for _ in range(max_iterations):
        added = False
        for rule in rules:
            for subs, premises in _match_body_conjunction(rule.body, known, {}):
                conclusion = apply_substitutions(rule.head, subs)
                if conclusion not in known_set:
                    known_set.add(conclusion)
                    known.append(conclusion)
                    provenance[conclusion] = {
                        "type": "rule",
                        "rule": rule.name or f"{rule.head} :- {rule.body}",
                        "conclusion": conclusion,
                        "premises": premises,
                    }
                    added = True
        if not added:
            break
    return known, provenance


def _build_proof_trace(
    statement: tuple,
    provenance: dict[tuple, dict[str, Any]],
    seen: set[tuple] | None = None,
) -> list[dict[str, Any]]:
    seen = seen if seen is not None else set()
    if statement in seen or statement not in provenance:
        return []
    seen.add(statement)
    entry = provenance[statement]
    if entry["type"] == "fact":
        return [{"type": "fact", "statement": _summarize_fact(statement)}]
    steps: list[dict[str, Any]] = []
    for premise in entry.get("premises", []):
        steps.extend(_build_proof_trace(premise, provenance, seen))
    steps.append({
        "type": "rule",
        "rule": entry["rule"],
        "conclusion": _summarize_fact(statement),
    })
    return steps


def _summarize_fact(fact: tuple) -> tuple | list:
    """Shorten long text fields in proof trace cards so SVG/UI stays readable."""
    shortened = []
    for item in fact:
        if isinstance(item, str) and len(item) > 95:
            shortened.append(item[:92].rstrip() + "...")
        else:
            shortened.append(item)
    return tuple(shortened)


def _standardize_rule(rule: Rule, counter: list[int]) -> Rule:
    counter[0] += 1
    suffix = f"_{counter[0]}"

    def rename(term: Any) -> Any:
        if is_variable(term):
            return f"{term}{suffix}"
        if isinstance(term, tuple):
            return tuple(rename(item) for item in term)
        return term

    return Rule(
        name=rule.name,
        head=rename(rule.head),
        body=[rename(atom) for atom in rule.body],
    )


def _bc_prove(
    goal: tuple,
    facts: list[tuple],
    rules: list[Rule],
    subs: dict[str, Any],
    depth: int,
    visited: frozenset[tuple],
    counter: list[int],
    max_depth: int = 6,
    max_solutions: int = 200,
) -> list[tuple[dict[str, Any], list[dict[str, Any]]]]:
    if depth > max_depth:
        return []
    resolved_goal = apply_substitutions(goal, subs)
    if resolved_goal in visited:
        return []
    next_visited = visited | {resolved_goal}
    solutions: list[tuple[dict[str, Any], list[dict[str, Any]]]] = []

    for fact in facts:
        if len(fact) != len(resolved_goal) or fact[0] != resolved_goal[0]:
            continue
        next_subs = unify(resolved_goal, fact, subs)
        if next_subs is not None:
            solutions.append((next_subs, [{"type": "fact", "statement": _summarize_fact(fact)}]))
            if len(solutions) >= max_solutions:
                return solutions

    for rule in rules:
        if len(rule.head) != len(resolved_goal) or rule.head[0] != resolved_goal[0]:
            continue
        std_rule = _standardize_rule(rule, counter)
        head_subs = unify(resolved_goal, std_rule.head, subs)
        if head_subs is None:
            continue
        body_results = _bc_prove_all(
            std_rule.body,
            facts,
            rules,
            head_subs,
            depth + 1,
            next_visited,
            counter,
            max_depth,
            max_solutions - len(solutions),
        )
        for final_subs, body_steps in body_results:
            concluded = apply_substitutions(std_rule.head, final_subs)
            step = {
                "type": "rule",
                "rule": rule.name or f"{rule.head} :- {rule.body}",
                "conclusion": _summarize_fact(concluded),
            }
            solutions.append((final_subs, body_steps + [step]))
            if len(solutions) >= max_solutions:
                return solutions
    return solutions


def _bc_prove_all(
    goals: list[tuple],
    facts: list[tuple],
    rules: list[Rule],
    subs: dict[str, Any],
    depth: int,
    visited: frozenset[tuple],
    counter: list[int],
    max_depth: int,
    limit: int,
) -> list[tuple[dict[str, Any], list[dict[str, Any]]]]:
    if not goals:
        return [(subs, [])]
    first, rest = goals[0], goals[1:]
    results: list[tuple[dict[str, Any], list[dict[str, Any]]]] = []
    for next_subs, first_steps in _bc_prove(
        first, facts, rules, subs, depth, visited, counter, max_depth, max_solutions=max(1, limit)
    ):
        for final_subs, rest_steps in _bc_prove_all(
            rest, facts, rules, next_subs, depth, visited, counter, max_depth, max(1, limit - len(results))
        ):
            results.append((final_subs, first_steps + rest_steps))
            if len(results) >= limit:
                return results
    return results


def _dedupe_steps(steps: list[dict[str, Any]]) -> list[dict[str, Any]]:
    deduped: list[dict[str, Any]] = []
    seen: set[str] = set()
    for step in steps:
        key = repr(step)
        if key not in seen:
            seen.add(key)
            deduped.append(step)
    return deduped


def _format_symbolic_results(goal: tuple, matches: list[tuple], steps: list[dict[str, Any]], strategy: str) -> dict[str, Any]:
    if not matches:
        return {
            "status": "not_proved",
            "answer": (
                f"No proof was found for {goal} using {strategy} chaining over the verified local knowledge base. "
                "Absence of proof does not establish that the statement is false."
            ),
            "follow_up": None,
            "explanation": [],
        }
    has_vars = any(is_variable(item) for item in goal)
    if not has_vars:
        answer = f"YES — proved {matches[0]} using {strategy} chaining."
    else:
        lines = [f"Found {len(matches)} verified match(es) for {goal} ({strategy} chaining):"]
        for item in matches[:25]:
            lines.append(f"- {item}")
        if len(matches) > 25:
            lines.append(f"... and {len(matches) - 25} more.")
        answer = "\n".join(lines)
    return {
        "status": "proved",
        "answer": answer,
        "follow_up": None,
        "explanation": _dedupe_steps(steps)[:20],
    }


def _run_symbolic_goal(
    goal: tuple,
    facts: list[tuple],
    rules: list[Rule],
    strategy: str,
) -> dict[str, Any]:
    if strategy == "forward":
        known, provenance = _compute_forward_closure(facts, rules)
        matches = []
        steps: list[dict[str, Any]] = []
        for statement in known:
            if len(statement) == len(goal) and statement[0] == goal[0] and unify(goal, statement) is not None:
                matches.append(statement)
                steps.extend(_build_proof_trace(statement, provenance))
        return _format_symbolic_results(goal, matches, steps, "forward")

    counter = [0]
    solutions = _bc_prove(goal, facts, rules, {}, 0, frozenset(), counter)
    matches = []
    steps = []
    seen_matches = set()
    for final_subs, proof_steps in solutions:
        resolved = apply_substitutions(goal, final_subs)
        if resolved not in seen_matches:
            seen_matches.add(resolved)
            matches.append(resolved)
        steps.extend(proof_steps)
    return _format_symbolic_results(goal, matches, steps, "backward")


# ---------------------------------------------------------------------------
# Natural-language parser & grounded 5th / 6th semester syllabus responder
# ---------------------------------------------------------------------------

_BASE_STOP_WORDS = {
    "a", "an", "and", "are", "about", "all", "can", "compare", "course", "courses",
    "define", "describe", "detail", "details", "difference", "differences", "do", "does",
    "explain", "fifth", "for", "from", "give", "have", "how", "in", "is", "it", "list",
    "me", "meaning", "of", "on", "or", "please", "related", "sem", "semester", "show",
    "sixth", "subject", "subjects", "syllabus", "tell", "the", "there", "these", "this",
    "to", "topic", "topics", "what", "when", "where", "which", "who", "why", "with", "vs",
    "between", "5th", "6th", "fifth-semester", "sixth-semester", "overview", "offered",
}

_QUERY_FILLER_WORDS = {
    "teaches", "teach", "taught", "cover", "covers", "covered", "include", "includes",
    "included", "mention", "mentions", "mentioned", "study", "studied", "learn", "learned",
    "appear", "appears", "belong", "belongs", "module", "modules", "unit", "units",
    "experiment", "experiments", "lab", "labs", "practical", "practicals", "concept",
    "concepts", "algorithm", "algorithms", "model", "models", "method", "methods",
    "technique", "techniques", "protocol", "protocols", "find", "know", "uses", "use",
    "using", "used", "work", "works", "working", "many",
}

_STOP_WORDS = _BASE_STOP_WORDS | _QUERY_FILLER_WORDS


def _normalize_search_text(text: str) -> str:
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    ascii_text = ascii_text.lower().replace("'s", "").replace("'", "")
    return ascii_text


def _extract_tokens(text: str, stop_words: set[str] | None = None) -> set[str]:
    norm_text = _normalize_search_text(text)
    raw = set(re.findall(r"[a-z0-9][a-z0-9-]*", norm_text))
    expanded: set[str] = set()
    for tok in raw:
        if len(tok) < 2 and tok not in {"a", "c"}:
            continue
        expanded.add(tok)
        if "-" in tok:
            expanded.add(tok.replace("-", ""))
            expanded.update(part for part in tok.split("-") if len(part) >= 2)
    if re.search(r"(?<![a-z0-9])a\s*\*(?![a-z0-9])", norm_text):
        expanded.update({"a*", "astar", "heuristic", "search"})
    stem = {w[:-1] if w.endswith("s") and len(w) > 4 else w for w in expanded}
    return stem - stop_words if stop_words else stem

_COURSE_SYNONYMS = {
    "sepm": "BCS501",
    "software engineering": "BCS501",
    "project management": "BCS501",
    "computer networks": "BCS502",
    "cn": "BCS502",
    "theory of computation": "BCS503",
    "toc": "BCS503",
    "automata": "BCS503",
    "web technology": "BCSL504",
    "web tech": "BCSL504",
    "computer graphics": "BCS515A",
    "unix": "BCS515C",
    "unix system programming": "BCS515C",
    "distributed systems": "BCS515D",
    "environmental studies": "BCS508",
    "e-waste": "BCS508",
    "cloud computing": "BCS601",
    "machine learning lab": "BCSL606",
    "ml lab": "BCSL606",
    "machine learning": "BCS602",
    "blockchain": "BCS613A",
    "computer vision": "BCS613B",
    "compiler design": "BCS613C",
    "advanced java": "BCS613D",
    "data structures": "BCS654A",
    "operating systems": "BCS654B",
    "mobile application development": "BIS654C",
    "android": "BIS654C",
    "introduction to artificial intelligence": "BAI654D",
    "tosca": "BIS657A",
    "automated software testing": "BIS657A",
    "generative ai": "BAIL657C",
    "gen ai": "BAIL657C",
    "devops": "BCSL657D",
}


def _detect_semesters(text: str) -> set[int]:
    lowered = text.lower()
    sems = set()
    if re.search(r"\b(?:5th|fifth)(?!\s+edition\b)(?:[-\s]+(?:sem(?:ester)?))?\b", lowered):
        sems.add(5)
    if re.search(r"\b(?:6th|sixth)(?!\s+edition\b)(?:[-\s]+(?:sem(?:ester)?))?\b", lowered):
        sems.add(6)
    return sems


def _find_courses_in_text(text: str) -> list[str]:
    found: list[str] = []
    upper = text.upper()
    for match in _COURSE_CODE_RE.findall(upper):
        canonical = COURSE_ALIAS_TO_CODE.get(match, match)
        if canonical in COURSES_BY_CODE and canonical not in found:
            found.append(canonical)

    lowered = text.lower()
    sems = _detect_semesters(lowered)

    # Check longest synonym phrases first and mask matched spans so
    # "machine learning lab" does not also trigger "machine learning".
    remaining_text = lowered
    for phrase, code in sorted(_COURSE_SYNONYMS.items(), key=lambda item: -len(item[0])):
        pattern = rf"\b{re.escape(phrase)}\b"
        if re.search(pattern, remaining_text):
            if code not in found:
                found.append(code)
            remaining_text = re.sub(pattern, " ", remaining_text)

    # Disambiguate "Artificial Intelligence" between 5th sem (BCS515B) and 6th sem (BAI654D).
    if re.search(r"\bartificial intelligence\b", lowered) or re.search(r"\bai\b", lowered):
        if 5 in sems and "BCS515B" not in found:
            found.append("BCS515B")
        if 6 in sems and "BAI654D" not in found:
            found.append("BAI654D")
        if not sems and not found and ("syllabus" in lowered or "module" in lowered or "course" in lowered or "subject" in lowered):
            found.extend(["BCS515B", "BAI654D"])

    return found


def _format_semester_list(sem: int, strategy: str, facts: list[tuple], rules: list[Rule]) -> tuple[str, list[dict[str, Any]]]:
    rule_head = ("is_fifth_semester_course", "?code", "?title") if sem == 5 else ("is_sixth_semester_course", "?code", "?title")
    result = _run_symbolic_goal(rule_head, facts, rules, strategy)
    sem_courses = [info for info in COURSES_BY_CODE.values() if info["semester"] == sem]
    label = "5th (Fifth)" if sem == 5 else "6th (Sixth)"
    lines = [f"**{label} Semester Courses ({len(sem_courses)} courses):**"]
    for idx, info in enumerate(sem_courses, 1):
        aliases = f" / {' / '.join(info['aliases'])}" if info["aliases"] else ""
        lines.append(f"{idx}. **{info['title']} (`{info['code']}{aliases}`)** — {info['type']}")
    steps = [
        {"type": "fact", "statement": ("semester_index", sem, f"{len(sem_courses)} courses")},
        *result["explanation"][:6],
    ]
    return "\n".join(lines), steps


def _format_course_summary(code: str, query_lower: str) -> tuple[str, list[dict[str, Any]]]:
    info = COURSES_BY_CODE[code]
    aliases = f" / {' / '.join(info['aliases'])}" if info["aliases"] else ""
    header = f"**{info['title']} (`{info['code']}{aliases}`)** — Semester {info['semester']} ({info['type']})"
    steps: list[dict[str, Any]] = [
        {"type": "fact", "statement": ("course", code, info["title"], info["semester"], info["type"])}
    ]

    mod_match = re.search(r"\b(?:module|unit)[-\s]*(\d+)\b", query_lower)
    exp_match = re.search(r"\bexperiment[-\s]*(\d+)\b", query_lower)
    assign_match = re.search(r"\bassignment[-\s]*(\d+)\b", query_lower)

    if mod_match:
        num = int(mod_match.group(1))
        for m_num, m_title, m_content in info["modules"]:
            if m_num == num:
                steps.append({"type": "rule", "rule": "covers_module", "conclusion": ("covers_syllabus_module", code, m_num, m_title)})
                return f"{header}\n\n**{m_title}**\n{m_content}", steps
        return f"{header}\n\nModule {num} is not listed for `{code}` in the verified syllabus.", steps

    if exp_match:
        num = int(exp_match.group(1))
        for e_num, e_title, e_content in info["experiments"]:
            if e_num == num:
                steps.append({"type": "rule", "rule": "includes_experiment", "conclusion": ("includes_lab_experiment", code, e_num, e_title)})
                return f"{header}\n\n**{e_title}**\n{e_content}", steps
        return f"{header}\n\nExperiment {num} is not listed for `{code}` in the verified syllabus.", steps

    if assign_match and info["assignments"]:
        num = int(assign_match.group(1))
        for a_num, a_title, a_content in info["assignments"]:
            if a_num == num:
                steps.append({"type": "fact", "statement": ("course_assignment", code, a_num, a_title)})
                return f"{header}\n\n**{a_title}**\n{a_content}", steps
        return f"{header}\n\nProgramming Assignment {num} is not listed for `{code}` in the verified syllabus.", steps

    if re.search(r"\b(?:complex\s+experiments?|challenge\s+labs?)\b", query_lower):
        if info["complex_experiments"]:
            steps.append({"type": "fact", "statement": ("course_complex_experiments", code, "verified complex experiments")})
            return f"{header}\n\n**Complex Experiments:**\n{info['complex_experiments']}", steps
        return f"{header}\n\nNo complex experiments are listed for `{code}` in the verified syllabus.", steps

    if re.search(r"\b(?:programming\s+)?assignments?\b", query_lower):
        parts = [header]
        if info["assignments"]:
            parts.append(f"\n**Programming Assignments ({len(info['assignments'])}):**")
            for a_num, a_title, a_content in info["assignments"]:
                parts.append(f"- **{a_title}:** {a_content}")
                steps.append({"type": "fact", "statement": ("course_assignment", code, a_num, a_title)})
        if info["activity"]:
            parts.append("\n**Activity-Based / Practical-Based Learning:**\n" + info["activity"])
            steps.append({"type": "fact", "statement": ("course_activity", code, "verified activity-based learning")})
        if len(parts) > 1:
            return "\n".join(parts), steps
        return f"{header}\n\nNo separate programming assignments are listed for `{code}` in the verified syllabus.", steps

    if re.search(r"\b(?:activity[- ]based|practical[- ]based|field\s+survey|course\s+activit(?:y|ies)|learning\s+activit(?:y|ies))\b", query_lower):
        parts = [header]
        if info["activity"]:
            parts.append("\n**Activity-Based / Practical-Based Learning:**\n" + info["activity"])
            steps.append({"type": "fact", "statement": ("course_activity", code, "verified activity-based learning")})
        if info["implementation_note"]:
            parts.append("\n**Academic Implementation Requirement:**\n" + info["implementation_note"])
            steps.append({"type": "fact", "statement": ("course_implementation_note", code, info["implementation_note"])})
        if len(parts) > 1:
            return "\n".join(parts), steps
        return f"{header}\n\nNo separate activity-based learning items are listed for `{code}` in the verified syllabus.", steps

    if re.search(r"\b(experiment|experiments|practical|practicals|lab)\b", query_lower) and info["experiments"]:
        lines = [header, "", f"**Practical Experiments ({len(info['experiments'])}):**"]
        for e_num, e_title, e_content in info["experiments"]:
            lines.append(f"- **Experiment {e_num}:** {e_content}")
            steps.append({"type": "fact", "statement": ("course_experiment", code, e_num, e_title)})
        if info["assignments"]:
            lines.append(f"\n**Programming Assignments ({len(info['assignments'])}):**")
            for _, a_title, a_content in info["assignments"]:
                lines.append(f"- **{a_title}:** {a_content}")
        if info["complex_experiments"]:
            lines.append("\n**Complex Experiments:**\n" + info["complex_experiments"])
        if info["activity"]:
            lines.append("\n**Additional Practical Activities:**\n" + info["activity"])
        return "\n".join(lines), steps

    if re.search(r"\b(module|modules|unit|units|syllabus)\b", query_lower) and info["modules"]:
        lines = [header, "", f"**Modules ({len(info['modules'])}):**"]
        for m_num, m_title, m_content in info["modules"]:
            lines.append(f"\n### {m_title}\n{m_content}")
            steps.append({"type": "rule", "rule": "covers_module", "conclusion": ("covers_syllabus_module", code, m_num, m_title)})
        return "\n".join(lines), steps

    if re.search(r"\bobjective", query_lower) and info["objectives"]:
        steps.append({"type": "fact", "statement": ("course_objectives", code, "verified objectives")})
        return f"{header}\n\n**Course Objectives:**\n{info['objectives']}", steps

    if re.search(r"\boutcome", query_lower) and info["outcomes"]:
        steps.append({"type": "fact", "statement": ("course_outcomes", code, "verified outcomes")})
        return f"{header}\n\n**Course Outcomes:**\n{info['outcomes']}", steps

    if re.search(r"\b(?:bridge\s+course|course\s+note)\b", query_lower) and info["note"]:
        steps.append({"type": "fact", "statement": ("course_note", code, info["note"])})
        return f"{header}\n\n**Course Note:**\n{info['note']}", steps

    if re.search(r"\b(textbook|resource|reference|book)\b", query_lower):
        parts = [header]
        if info["resources"]:
            parts.append("\n**Suggested Learning Resources:**\n" + info["resources"])
            steps.append({"type": "fact", "statement": ("course_resources", code, "verified learning resources")})
        for m_num, m_title, m_content in info["modules"]:
            if "Prescribed Textbook/Sections:" in m_content:
                tb = m_content.split("Prescribed Textbook/Sections:", 1)[1].strip()
                parts.append(f"- **{m_title}:** {tb}")
        if len(parts) > 1:
            return "\n".join(parts), steps
        return f"{header}\n\nNo textbooks or learning resources are listed for `{code}` in the verified syllabus.", steps

    if re.search(r"\b(what type|course type|course code|which sem(?:ester)?|what sem(?:ester)?)\b", query_lower):
        rule_name = "fifth_semester_course" if info["semester"] == 5 else "sixth_semester_course"
        steps.append({"type": "rule", "rule": rule_name, "conclusion": (f"is_{'fifth' if info['semester'] == 5 else 'sixth'}_semester_course", code, info["title"])})
        return f"`{code}`{f' (alias: `{aliases[3:]}`)' if aliases else ''} (**{info['title']}**) is in **Semester {info['semester']}** and its course type is **{info['type']}**.", steps

    # General course overview
    lines = [header]
    if info["note"]:
        lines.append("\n**Course Note:**\n" + info["note"])
    if info["objectives"]:
        lines.append("\n**Course Objectives:**\n" + info["objectives"])
    if info["modules"]:
        lines.append(f"\n**Modules ({len(info['modules'])}):**")
        for m_num, m_title, m_content in info["modules"]:
            first_topics = m_content.splitlines()[0] if m_content else m_title
            lines.append(f"- **{m_title}:** {first_topics}")
            steps.append({"type": "rule", "rule": "covers_module", "conclusion": ("covers_syllabus_module", code, m_num, m_title)})
    if info["experiments"]:
        lines.append(f"\n**Practical Experiments ({len(info['experiments'])}):**")
        for e_num, _, e_content in info["experiments"][:6]:
            first_line = e_content.splitlines()[0] if e_content else ""
            lines.append(f"- **Experiment {e_num}:** {first_line}")
        if len(info["experiments"]) > 6:
            lines.append(f"- ... ({len(info['experiments']) - 6} more experiments)")
        steps.append({"type": "rule", "rule": "practical_assessment_required", "conclusion": ("requires_practical_assessment", code)})
    if info["assignments"]:
        lines.append(f"\n**Programming Assignments ({len(info['assignments'])}):**")
        for _, a_title, a_content in info["assignments"]:
            lines.append(f"- **{a_title}:** {a_content}")
    if info["complex_experiments"]:
        lines.append("\n**Complex Experiments:**\n" + info["complex_experiments"])
    if info["activity"]:
        lines.append("\n**Activity-Based / Practical-Based Learning:**\n" + info["activity"])
    if info["outcomes"]:
        lines.append("\n**Course Outcomes:**\n" + info["outcomes"])
    return "\n".join(lines), steps


def _iter_course_sections(info: dict[str, Any]):
    for _, m_title, m_content in info["modules"]:
        yield m_title, m_content
    for _, e_title, e_content in info["experiments"]:
        yield e_title, e_content
    for _, a_title, a_content in info["assignments"]:
        yield a_title, a_content
    if info["complex_experiments"]:
        yield "Complex Experiments", info["complex_experiments"]
    if info["objectives"]:
        yield "Course Objectives", info["objectives"]
    if info["outcomes"]:
        yield "Course Outcomes", info["outcomes"]
    if info["activity"]:
        yield "Activity-Based / Practical-Based Learning", info["activity"]
    if info["note"]:
        yield "Course Note", info["note"]


def _search_topics_and_concepts(query: str) -> tuple[str, list[dict[str, Any]]] | None:
    lowered = _normalize_search_text(query)
    raw_tokens = _extract_tokens(query)
    norm_tokens = _extract_tokens(query, _STOP_WORDS) or _extract_tokens(query, _BASE_STOP_WORDS)
    if not norm_tokens:
        return None

    is_location_query = bool(
        re.search(r"\b(?:which|what)\s+(?:course|subject|module|unit|experiment|semester)s?\b|\bwhere\s+is\b", lowered)
    )

    # 1) Match concepts in knowledge.md (require full or strong multi-token + title match)
    best_concept = None
    best_concept_score = 0
    for concept in CONCEPTS:
        title_norm = _normalize_search_text(concept["topic"])
        body_norm = _normalize_search_text(concept["body"])
        title_tokens = _extract_tokens(concept["topic"])
        body_tokens = _extract_tokens(concept["body"])
        all_tokens = title_tokens | body_tokens

        matched_all = norm_tokens & all_tokens
        matched_title = norm_tokens & title_tokens
        if not matched_all:
            continue
        if len(norm_tokens) == 1:
            tok = next(iter(norm_tokens))
            if not matched_title and tok not in body_norm:
                continue
            if not matched_title and len(re.findall(rf"\b{re.escape(tok)}\b", body_norm)) < 2:
                continue
        else:
            min_needed = len(norm_tokens) if len(norm_tokens) <= 2 else len(norm_tokens) - 1
            if len(matched_all) < min_needed:
                continue
            if not matched_title and len(matched_all) < len(norm_tokens):
                continue

        score = 4 * len(matched_title) + len(matched_all)
        if "a*" in raw_tokens and "a*" in title_norm:
            score += 12
        if score > best_concept_score:
            best_concept_score = score
            best_concept = concept

    # 2) Match syllabus modules/experiments/objectives/assignments containing the query tokens
    sems = _detect_semesters(lowered)
    syllabus_hits: list[tuple[int, int, str, str, str]] = []
    for code, info in COURSES_BY_CODE.items():
        if sems and info["semester"] not in sems:
            continue
        course_matched_tokens: set[str] = set()
        course_section_hits: list[tuple[int, str, str, set[str]]] = []

        for sec_title, sec_content in _iter_course_sections(info):
            sec_norm = _normalize_search_text(f"{info['title']} {sec_title} {sec_content}")
            sec_tokens = _extract_tokens(sec_norm)
            matched_here = {
                tok for tok in norm_tokens
                if tok in sec_tokens or (len(tok) >= 4 and tok in sec_norm)
            }
            if matched_here:
                course_matched_tokens.update(matched_here)
                course_section_hits.append((len(matched_here), sec_title, sec_content, matched_here))

            needed = len(norm_tokens) if len(norm_tokens) <= 2 else max(2, len(norm_tokens) - 1)
            if len(matched_here) >= needed:
                # Prefer direct module/experiment hits over outcomes/objectives on ties
                priority = 2 if sec_title.startswith(("Module", "Practical", "Programming", "Complex")) else 1
                syllabus_hits.append((len(matched_here), priority, code, sec_title, sec_content))

        # Handle multi-topic queries whose tokens span multiple sections of the same course
        # (e.g., "Docker and Kubernetes" in BCS601 Exp 7 & Exp 10).
        if not any(hit[2] == code for hit in syllabus_hits) and len(norm_tokens) >= 2:
            needed_course = len(norm_tokens) if len(norm_tokens) <= 3 else len(norm_tokens) - 1
            if len(course_matched_tokens) >= needed_course:
                course_section_hits.sort(key=lambda item: -item[0])
                covered: set[str] = set()
                for cnt, sec_title, sec_content, mset in course_section_hits:
                    if not (mset - covered):
                        continue
                    covered.update(mset)
                    syllabus_hits.append((len(course_matched_tokens), 1, code, sec_title, sec_content))
                    if covered >= course_matched_tokens or len(covered) >= needed_course:
                        break

    syllabus_hits.sort(key=lambda item: (-item[0], -item[1]))

    parts: list[str] = []
    steps: list[dict[str, Any]] = []

    def append_concept():
        if best_concept and best_concept_score >= 4:
            parts.append(f"**{best_concept['topic']}**")
            if best_concept["definition"]:
                parts.append(f"**Definition:** {best_concept['definition']}")
            if best_concept["simple"]:
                parts.append(f"**Simple explanation:** {best_concept['simple']}")
            if best_concept["example"]:
                parts.append(f"**Example:** {best_concept['example']}")
            steps.append({"type": "fact", "statement": ("concept", best_concept["topic"], best_concept["definition"][:80])})

    def append_syllabus():
        if syllabus_hits:
            if parts:
                parts.append("")
            parts.append("**Where this appears in the 5th/6th Semester Syllabus:**")
            seen_pairs: set[tuple[str, str]] = set()
            for _, _, code, sub_title, sub_content in syllabus_hits:
                if (code, sub_title) in seen_pairs:
                    continue
                seen_pairs.add((code, sub_title))
                info = COURSES_BY_CODE[code]
                snippet = sub_content.splitlines()[0] if sub_content else sub_title
                parts.append(f"- **Sem {info['semester']} · {info['title']} (`{code}`) · {sub_title}:** {snippet}")
                steps.append({"type": "fact", "statement": ("syllabus_topic_match", code, info["semester"], sub_title)})
                if len(seen_pairs) >= 4:
                    break

    if is_location_query and syllabus_hits:
        append_syllabus()
        if best_concept and best_concept_score >= 5:
            parts.append("")
            append_concept()
    else:
        append_concept()
        append_syllabus()

    if not parts:
        return None
    return "\n".join(parts), steps


def _answer_natural_language(
    query: str,
    strategy: str,
    facts: list[tuple],
    rules: list[Rule],
    dialogue_state: dict[str, Any] | None,
) -> dict[str, Any]:
    lowered = query.lower().strip()
    state = dialogue_state if dialogue_state is not None else {}

    # 1. Handle "Why?" explanation requests using the previous trace
    if re.search(r"\b(?:why|how did you (?:get|reach|derive|prove)|show (?:the )?proof)\b", lowered):
        last_trace = state.get("last_trace") or []
        if last_trace:
            lines = ["**Proof explanation for the previous answer:**"]
            for idx, step in enumerate(last_trace, 1):
                if step.get("type") == "rule":
                    lines.append(f"{idx}. Applied rule `{step.get('rule')}` -> derived `{step.get('conclusion')}`")
                else:
                    lines.append(f"{idx}. Verified fact `{step.get('statement')}`")
            return {
                "status": "proved",
                "answer": "\n".join(lines),
                "follow_up": None,
                "explanation": last_trace,
            }
        return {
            "status": "not_proved",
            "answer": "There is no previous proof trace in this session yet. Ask a syllabus or symbolic question first, then ask 'Why?'.",
            "follow_up": None,
            "explanation": [],
        }

    # 2. Handle pending missing-information follow-up from a previous turn
    pending = state.pop("pending_rule", None)
    if pending == "exam_eligible":
        courses = _find_courses_in_text(query)
        code = courses[0] if courses else "BCS501"
        has_att = "sufficient" in lowered or "yes" in lowered or "attendance" in lowered
        has_cie = "qualified" in lowered or "yes" in lowered or "cie" in lowered
        if "shantanu" in lowered:
            return _run_symbolic_goal(("exam_eligible", "Shantanu", code), facts, rules, strategy)
        if has_att and has_cie:
            temp_facts = list(facts) + [
                ("has_attendance", "Student", "sufficient"),
                ("has_cie", "Student", "qualified"),
            ]
            return _run_symbolic_goal(("exam_eligible", "Student", code), temp_facts, rules, strategy)

    sems = _detect_semesters(query)
    courses = _find_courses_in_text(query)

    # 3. Rule / readiness / prerequisite questions in natural language
    if re.search(r"\b(eligible|eligibility|prepared|prerequisites?|ready for|can (?:i|a student|shantanu) take)\b", lowered):
        if "prerequisite" in lowered and courses:
            code = courses[0]
            res_next = _run_symbolic_goal(("next_semester_course", code, "?next"), facts, rules, strategy)
            res_prev = _run_symbolic_goal(("next_semester_course", "?prev", code), facts, rules, strategy)
            combined_steps = res_next["explanation"] + res_prev["explanation"]
            parts = []
            if res_prev["status"] == "proved":
                parts.append(f"**Prerequisite courses leading to `{code}`:**\n" + res_prev["answer"])
            else:
                parts.append(f"No prior prerequisite is listed for `{code}` in the verified 5th/6th-semester knowledge base.")
            if res_next["status"] == "proved":
                parts.append(f"**6th-semester courses building on `{code}`:**\n" + res_next["answer"])
            if COURSES_BY_CODE[code]["note"]:
                parts.append(f"**Course note:** {COURSES_BY_CODE[code]['note']}")
                combined_steps.append({"type": "fact", "statement": ("course_note", code, COURSES_BY_CODE[code]["note"])})
            return {
                "status": "proved" if (res_next["status"] == "proved" or res_prev["status"] == "proved" or COURSES_BY_CODE[code]["note"]) else "not_proved",
                "answer": "\n\n".join(parts),
                "follow_up": None,
                "explanation": _dedupe_steps(combined_steps),
            }
        if "shantanu" in lowered:
            if "eligible" in lowered:
                target = courses[0] if courses else "?code"
                return _run_symbolic_goal(("exam_eligible", "Shantanu", target), facts, rules, strategy)
            if "take" in lowered and courses:
                return _run_symbolic_goal(("can_take_sixth_sem_course", "Shantanu", courses[0]), facts, rules, strategy)
            return _run_symbolic_goal(("prepared", "Shantanu", "?topic"), facts, rules, strategy)
        state["pending_rule"] = "exam_eligible"
        return {
            "status": "follow_up",
            "answer": "To evaluate exam eligibility, please state whether attendance is sufficient and CIE is qualified (or name a student in the KB such as Shantanu) and the course code.",
            "follow_up": "To evaluate exam eligibility, please state whether attendance is sufficient and CIE is qualified (or name a student in the KB such as Shantanu) and the course code.",
            "explanation": [],
        }

    # 4. Comparison queries (both semesters or two courses)
    is_compare = bool(re.search(r"\b(compare|difference|differences|vs\.?|versus)\b", lowered))
    if is_compare and sems == {5, 6} and not courses:
        s5_text, s5_steps = _format_semester_list(5, strategy, facts, rules)
        s6_text, s6_steps = _format_semester_list(6, strategy, facts, rules)
        prog = _run_symbolic_goal(("next_semester_course", "?fifth", "?sixth"), facts, rules, strategy)
        summary = (
            f"{s5_text}\n\n{s6_text}\n\n"
            "**5th -> 6th Semester Curriculum Progression:**\n"
            "- 5th semester builds core foundations (SEPM `BCS501`, Computer Networks `BCS502`, TOC `BCS503`, Web Tech Lab `BCSL504`, plus electives like AI `BCS515B`, Computer Graphics `BCS515A`, Distributed Systems `BCS515D`).\n"
            "- 6th semester advances into Cloud Computing (`BCS601`), Machine Learning (`BCS602` & `BCSL606`), Compiler Design (`BCS613C`), Computer Vision (`BCS613B`), Advanced Java (`BCS613D`), Blockchain (`BCS613A`), Open Electives (`BCS654A`–`BAI654D`), and applied labs (`BIS657A`, `BAIL657C`, `BCSL657D`)."
        )
        return {
            "status": "proved",
            "answer": summary,
            "follow_up": None,
            "explanation": _dedupe_steps(s5_steps + s6_steps + prog["explanation"])[:20],
        }

    if is_compare and len(courses) >= 2:
        c1, c2 = courses[0], courses[1]
        i1, i2 = COURSES_BY_CODE[c1], COURSES_BY_CODE[c2]
        same_sem = _run_symbolic_goal(("same_semester", c1, c2), facts, rules, strategy)
        answer = (
            f"**Comparison: {i1['title']} (`{c1}`) vs {i2['title']} (`{c2}`)**\n\n"
            f"- **`{c1}`:** Semester {i1['semester']} · {i1['type']} · {len(i1['modules'])} modules, {len(i1['experiments'])} experiments.\n"
            f"  - Objectives: {i1['objectives'][:280]}{'...' if len(i1['objectives']) > 280 else ''}\n"
            f"- **`{c2}`:** Semester {i2['semester']} · {i2['type']} · {len(i2['modules'])} modules, {len(i2['experiments'])} experiments.\n"
            f"  - Objectives: {i2['objectives'][:280]}{'...' if len(i2['objectives']) > 280 else ''}\n"
            f"- **Same semester:** {'Yes (Semester ' + str(i1['semester']) + ')' if same_sem['status'] == 'proved' else 'No (Semester ' + str(i1['semester']) + ' vs Semester ' + str(i2['semester']) + ')'}"
        )
        steps = [
            {"type": "fact", "statement": ("course", c1, i1["title"], i1["semester"], i1["type"])},
            {"type": "fact", "statement": ("course", c2, i2["title"], i2["semester"], i2["type"])},
            *same_sem["explanation"][:4],
        ]
        return {"status": "proved", "answer": answer, "follow_up": None, "explanation": _dedupe_steps(steps)}

    # 5. Filtered course-category queries (IPCC, Lab/Practical, Theory, Electives)
    category_filters = [
        (r"\bipcc\b", "IPCC Courses", lambda c, i: i["type"] == "Theory/Practical (IPCC)", ("is_ipcc_course", "?code", "?title")),
        (r"\b(?:open\s+electives?)\b", "Open Elective Courses", lambda c, i: ("course_category", c, "Open Elective") in facts, ("is_open_elective", "?code", "?title", "?sem")),
        (r"\b(?:professional\s+electives?|electives?)\b", "Elective Courses", lambda c, i: ("course_category", c, "Professional Elective") in facts or ("course_category", c, "Open Elective") in facts, ("is_professional_elective", "?code", "?title", "?sem")),
        (r"\b(?:lab|practical)\s+(?:courses?|subjects?)\b", "Practical (Lab) Courses", lambda c, i: i["type"] == "Practical (Lab)", ("is_lab_course", "?code", "?title")),
        (r"\btheory\s+(?:courses?|subjects?)\b", "Theory Courses", lambda c, i: i["type"] == "Theory", ("is_theory_course", "?code", "?title")),
    ]
    if not courses:
        for pat, label, pred, rule_goal in category_filters:
            if re.search(pat, lowered):
                matched_courses = [
                    (c, i) for c, i in COURSES_BY_CODE.items()
                    if pred(c, i) and (not sems or i["semester"] in sems)
                ]
                if pat == r"\b(?:professional\s+electives?|electives?)\b" and "professional" in lowered:
                    matched_courses = [
                        (c, i) for c, i in COURSES_BY_CODE.items()
                        if ("course_category", c, "Professional Elective") in facts and (not sems or i["semester"] in sems)
                    ]
                if matched_courses:
                    rule_res = _run_symbolic_goal(rule_goal, facts, rules, strategy)
                    sem_note = f" in Semester {', '.join(str(s) for s in sorted(sems))}" if sems else ""
                    lines = [f"**{label}{sem_note} ({len(matched_courses)} courses):**"]
                    for idx, (c, i) in enumerate(matched_courses, 1):
                        aliases = f" / {' / '.join(i['aliases'])}" if i["aliases"] else ""
                        lines.append(f"{idx}. **{i['title']} (`{c}{aliases}`)** — Semester {i['semester']} ({i['type']})")
                    return {
                        "status": "proved",
                        "answer": "\n".join(lines),
                        "follow_up": None,
                        "explanation": rule_res["explanation"][:10],
                    }

    # 6. Semester course overview / list (5th, 6th, or both)
    asks_list = bool(re.search(r"\b(subjects?|courses?|list|all|overview|syllabus|what are)\b", lowered))
    if sems and not courses and (asks_list or len(lowered.split()) <= 8):
        sections_out = []
        all_steps = []
        for sem in sorted(sems):
            text_out, steps_out = _format_semester_list(sem, strategy, facts, rules)
            sections_out.append(text_out)
            all_steps.extend(steps_out)
        return {
            "status": "proved",
            "answer": "\n\n".join(sections_out),
            "follow_up": None,
            "explanation": _dedupe_steps(all_steps)[:20],
        }

    # 7. Specific course queries (by code or title) — unless the user is asking
    # "how X works" or about a specific sub-topic inside a course without naming a course code.
    has_explicit_code = bool(_COURSE_CODE_RE.search(query))
    asks_course_section = bool(
        re.search(
            r"\b(module|modules|unit|units|experiment|experiments|practical|practicals|lab|assignment|assignments|"
            r"objective|objectives|outcome|outcomes|textbook|resource|reference|book|syllabus|"
            r"course code|what type|course type|which sem|what sem|bridge course|course note|"
            r"activity[- ]based|practical[- ]based|field\s+survey)\b",
            lowered,
        )
    )
    if courses and not has_explicit_code and not asks_course_section and not is_compare:
        synonym_tokens = set()
        for code in courses:
            synonym_tokens |= _extract_tokens(COURSES_BY_CODE[code]["title"], _STOP_WORDS)
        for phrase, code in _COURSE_SYNONYMS.items():
            if code in courses and re.search(rf"\b{re.escape(phrase)}\b", lowered):
                synonym_tokens |= _extract_tokens(phrase, _STOP_WORDS)
        query_tokens = _extract_tokens(query, _STOP_WORDS)
        extra_topic_tokens = query_tokens - synonym_tokens
        asks_how_works = bool(re.search(r"\bhow (?:does|do|it)\b|\bhow\b.*\bworks?\b", lowered))
        asks_definition = bool(
            re.search(r"\b(?:what is|what are|define|explain|describe|meaning of|tell me about)\b", lowered)
        )
        if extra_topic_tokens or asks_how_works or asks_definition:
            topic_match = _search_topics_and_concepts(query)
            if topic_match:
                answer, steps = topic_match
                return {
                    "status": "proved",
                    "answer": answer,
                    "follow_up": None,
                    "explanation": _dedupe_steps(steps)[:20],
                }

    if courses:
        outputs = []
        all_steps = []
        for code in courses[:2]:
            text_out, steps_out = _format_course_summary(code, lowered)
            outputs.append(text_out)
            all_steps.extend(steps_out)
        return {
            "status": "proved",
            "answer": "\n\n---\n\n".join(outputs),
            "follow_up": None,
            "explanation": _dedupe_steps(all_steps)[:20],
        }

    # 7. Concept & syllabus topic keyword search
    topic_match = _search_topics_and_concepts(query)
    if topic_match:
        answer, steps = topic_match
        return {
            "status": "proved",
            "answer": answer,
            "follow_up": None,
            "explanation": _dedupe_steps(steps)[:20],
        }

    # 8. Out-of-scope / unprovable query (do not equate absence of proof with falsehood)
    return {
        "status": "not_proved",
        "answer": (
            "No matching verified facts or rules were found in the local 5th- and 6th-semester CS knowledge base for that query. "
            "Absence of proof does not mean the claim is false — try asking about a 5th/6th semester course (e.g. BCS501–BCSL657D), "
            "a CS concept, or a symbolic predicate such as `prepared(Shantanu, AI)`."
        ),
        "follow_up": None,
        "explanation": [],
    }


def forward_chain(
    facts: list[tuple],
    rules: list[Rule],
    query: str | tuple | None = None,
    dialogue_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Bottom-up forward chaining over verified facts and first-order rules."""
    if query is None:
        known, _ = _compute_forward_closure(facts, rules)
        return {
            "status": "proved",
            "answer": f"Derived {len(known)} facts via forward chaining.",
            "follow_up": None,
            "explanation": [],
        }

    if isinstance(query, tuple):
        return _run_symbolic_goal(query, facts, rules, "forward")

    symbolic_goal = parse_symbolic_query(query)
    if symbolic_goal is not None:
        return _run_symbolic_goal(symbolic_goal, facts, rules, "forward")

    return _answer_natural_language(query, "forward", facts, rules, dialogue_state=dialogue_state)


def backward_chain(
    query: str | tuple,
    facts: list[tuple],
    rules: list[Rule],
    dialogue_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Top-down goal-directed backward chaining with dialogue state and proof traces."""
    if isinstance(query, tuple):
        return _run_symbolic_goal(query, facts, rules, "backward")

    symbolic_goal = parse_symbolic_query(query)
    if symbolic_goal is not None:
        return _run_symbolic_goal(symbolic_goal, facts, rules, "backward")

    return _answer_natural_language(query, "backward", facts, rules, dialogue_state=dialogue_state)


# ---------------------------------------------------------------------------
# Resolution by refutation (resolution strategy)
# ---------------------------------------------------------------------------
# A clause is a tuple of literals. A literal is (sign, predicate, *args) where
# sign is +1 (positive) or -1 (negative). A fact becomes a unit positive clause.
# A rule head :- body becomes clause [(+1, head), (-1, body1), (-1, body2), ...].
# Resolution derives the empty clause from a negated goal to prove entailment.


def _lit_sign(lit):
    return lit[0]


def _lit_pred(lit):
    return lit[1]


def _lit_args(lit):
    return lit[2:]


def _flip(lit):
    return (-lit[0], lit[1], *lit[2:])


def _apply_subs_lit(lit, subs):
    return (lit[0], lit[1], *apply_substitutions(lit[2:], subs))


def _standardize_clause(clause, counter):
    """Rename variables in a clause apart so clauses don't share variables."""
    counter[0] += 1
    suffix = f"_{counter[0]}"

    def rename(term):
        if is_variable(term):
            return f"{term}{suffix}"
        if isinstance(term, tuple):
            return tuple(rename(item) for item in term)
        return term

    return tuple(
        (sign, pred, *[rename(arg) for arg in args])
        for (sign, pred, *args) in clause
    )


def _resolve_pair(c1, c2, counter):
    """Return all resolvents of two clauses (variables standardized apart)."""
    c1 = _standardize_clause(c1, counter)
    c2 = _standardize_clause(c2, counter)
    resolvents = []
    for i, l1 in enumerate(c1):
        for j, l2 in enumerate(c2):
            if _lit_sign(l1) == _lit_sign(l2):
                continue
            if _lit_pred(l1) != _lit_pred(l2):
                continue
            subs = unify(_lit_args(l1), _lit_args(l2))
            if subs is None:
                continue
            resolvent = []
            for k, lit in enumerate(c1):
                if k == i:
                    continue
                resolvent.append(_apply_subs_lit(lit, subs))
            for k, lit in enumerate(c2):
                if k == j:
                    continue
                resolvent.append(_apply_subs_lit(lit, subs))
            resolvents.append(tuple(resolvent))
    return resolvents


def resolution_chain(goal, facts, rules, max_iterations=80, max_clauses=600):
    """Resolution-by-refutation prover for a positive goal tuple.

    Returns a dict compatible with the other chaining strategies:
    {status, answer, follow_up, explanation}.
    """
    counter = [0]
    clauses = set()
    all_clauses = []
    provenance = {}

    def add(clause, source, parents):
        key = frozenset(clause)
        if key in clauses:
            return None
        clauses.add(key)
        all_clauses.append(clause)
        provenance[key] = (source, parents)
        return clause

    # Facts -> unit positive clauses
    for fact in facts:
        add(((1, fact[0], *fact[1:]),), 'fact', ())
    # Rules -> clauses: head positive, body literals negative
    for rule in rules:
        std = _standardize_rule(rule, counter)
        head = (1, std.head[0], *std.head[1:])
        body = [(-1, b[0], *b[1:]) for b in std.body]
        add((head, *body), rule.name or f"{std.head} :- {std.body}", ())
    # Negated goal -> unit negative clause (proof by contradiction)
    neg_goal = ((-1, goal[0], *goal[1:]),)
    add(neg_goal, 'negated_goal', ())

    proven = False
    derivation = []
    qi = 0
    iterations = 0
    while qi < len(all_clauses) and not proven and iterations < max_iterations:
        iterations += 1
        c1 = all_clauses[qi]
        qi += 1
        targets = list(all_clauses)
        for c2 in targets:
            if c2 == c1:
                continue
            for res in _resolve_pair(c1, c2, counter):
                if len(res) == 0:
                    proven = True
                    derivation.append((res, 'resolution', (c1, c2)))
                    break
                added = add(res, 'resolution', (c1, c2))
                if added is not None:
                    derivation.append((res, 'resolution', (c1, c2)))
            if proven:
                break
        if len(clauses) > max_clauses:
            break

    if proven:
        answer = f"YES — proved {goal} by resolution (refutation) over the verified local knowledge base."
        status = "proved"
    else:
        answer = (
            f"No refutation was found for {goal} by resolution over the verified local knowledge base. "
            "Absence of proof does not establish that the statement is false."
        )
        status = "not_proved"

    explanation = []
    for res, source, parents in derivation[:24]:
        explanation.append({
            "type": "rule",
            "rule": source,
            "conclusion": _summarize_clause(res) if res else ("EMPTY_CLAUSE",),
            "parents": [_summarize_clause(p) for p in parents],
        })
    return {
        "status": status,
        "answer": answer,
        "follow_up": None,
        "explanation": explanation,
    }


def _summarize_clause(clause):
    parts = []
    for sign, pred, *args in clause:
        prefix = "" if sign == 1 else "NOT "
        parts.append(f"{prefix}{pred}({', '.join(map(str, args))})")
    return " ∨ ".join(parts) if parts else "[]"


def resolution(
    query: str | tuple,
    facts: list[tuple],
    rules: list[Rule],
    dialogue_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Resolution-by-refutation over verified facts and first-order rules."""
    if isinstance(query, tuple):
        return resolution_chain(query, facts, rules)

    symbolic_goal = parse_symbolic_query(query)
    if symbolic_goal is not None:
        return resolution_chain(symbolic_goal, facts, rules)

    return _answer_natural_language(query, "resolution", facts, rules, dialogue_state=dialogue_state)
