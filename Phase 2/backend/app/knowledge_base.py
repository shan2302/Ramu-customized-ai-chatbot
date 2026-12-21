"""Verified 5th- and 6th-semester syllabus facts and first-order rules for Phase 2."""

from dataclasses import dataclass
from pathlib import Path
import re


@dataclass(frozen=True)
class Rule:
    head: tuple
    body: list[tuple]
    name: str = ""


KNOWLEDGE_DIR = Path(__file__).parent / "knowledge"
SYLLABUS_PATH = KNOWLEDGE_DIR / "syllabus_knowledge.md"
CONCEPTS_PATH = KNOWLEDGE_DIR / "knowledge.md"


def _normalize_course_type(raw_line: str) -> str:
    lowered = raw_line.lower()
    if "ipcc" in lowered or "theory/practical" in lowered:
        return "Theory/Practical (IPCC)"
    if "practical" in lowered:
        return "Practical (Lab)"
    return "Theory"


def _split_sections(path: Path) -> list[str]:
    if not path.exists():
        return []
    text = path.read_text(encoding="utf-8")
    return [
        chunk.strip()
        for chunk in re.split(r"(?m)(?=^##\s+)", text)
        if chunk.strip().startswith("## ") and len(chunk.strip()) > 4
    ]


def _extract_subblocks(body_lines: list[str]) -> tuple[str, dict[str, str]]:
    """Separate main body text from bold subsection blocks like **Course outcomes:**."""
    markers = {
        "**Prescribed Textbook/Sections:**": "textbook",
        "**Course outcomes:**": "outcomes",
        "**Activity-Based / Practical-Based Learning:**": "activity",
        "**Suggested Learning Resources:**": "resources",
        "**Additional Practical Requirements / Activities:**": "activity",
        "**Academic implementation requirement:**": "implementation_note",
        "**Course note:**": "note",
    }
    main_lines: list[str] = []
    extras: dict[str, list[str]] = {}
    current_key: str | None = None

    for line in body_lines:
        stripped = line.strip()
        if stripped == "---":
            continue
        if stripped in markers:
            current_key = markers[stripped]
            extras.setdefault(current_key, [])
            continue
        inline_matched = False
        for marker_prefix, key in markers.items():
            if stripped.startswith(marker_prefix):
                current_key = key
                extras.setdefault(current_key, [])
                rest = stripped[len(marker_prefix):].strip()
                if rest:
                    extras[current_key].append(rest)
                inline_matched = True
                break
        if inline_matched:
            continue
        if current_key is not None:
            extras[current_key].append(line)
        else:
            main_lines.append(line)

    cleaned_extras = {
        key: "\n".join(lines).strip()
        for key, lines in extras.items()
        if "\n".join(lines).strip()
    }
    return "\n".join(main_lines).strip(), cleaned_extras


def _build_knowledge():
    facts: list[tuple] = []
    seen_facts: set[tuple] = set()
    courses: dict[str, dict] = {}
    concepts: list[dict] = []

    def add_fact(fact: tuple):
        if fact not in seen_facts:
            seen_facts.add(fact)
            facts.append(fact)

    syllabus_sections = _split_sections(SYLLABUS_PATH)
    for section in syllabus_sections:
        lines = section.splitlines()
        heading = lines[0][3:].strip()
        body = "\n".join(lines[1:]).strip()
        lowered_heading = heading.lower()

        if lowered_heading == "fifth semester syllabus course index":
            add_fact(("semester_index", 5, body))
            continue
        if lowered_heading == "sixth semester syllabus course index":
            add_fact(("semester_index", 6, body))
            continue

        parts = [part.strip() for part in heading.split("|")]
        if len(parts) < 3:
            continue
        sem_text, course_label, part_title = parts[0], parts[1], " | ".join(parts[2:])
        sem_num = 5 if "fifth" in sem_text.lower() or "5th" in sem_text.lower() else 6

        code_match = re.search(r"\(([^)]+)\)\s*$", course_label)
        if not code_match:
            continue
        raw_codes = [c.strip().upper() for c in code_match.group(1).split("/") if c.strip()]
        primary_code = raw_codes[0]
        course_title = course_label[: code_match.start()].strip()

        body_lines = lines[1:]
        course_type = "Theory"
        if body_lines and body_lines[0].startswith("Course type:"):
            course_type = _normalize_course_type(body_lines[0])
            body_lines = body_lines[1:]

        main_content, extras = _extract_subblocks(body_lines)

        course_entry = courses.setdefault(
            primary_code,
            {
                "code": primary_code,
                "aliases": raw_codes[1:],
                "title": course_title,
                "semester": sem_num,
                "type": course_type,
                "objectives": "",
                "modules": [],
                "experiments": [],
                "assignments": [],
                "outcomes": "",
                "resources": "",
                "activity": "",
                "complex_experiments": "",
                "note": "",
                "implementation_note": "",
            },
        )

        add_fact(("course", primary_code, course_title, sem_num, course_type))
        for alias in raw_codes[1:]:
            add_fact(("course_alias", alias, primary_code))

        part_lower = part_title.lower()
        if "course objective" in part_lower:
            course_entry["objectives"] = main_content
            add_fact(("course_objectives", primary_code, main_content))
        elif "course outcome" in part_lower:
            course_entry["outcomes"] = main_content
            add_fact(("course_outcomes", primary_code, main_content))
        elif part_lower.startswith("module"):
            mod_match = re.search(r"module\s*(\d+)", part_lower)
            mod_num = int(mod_match.group(1)) if mod_match else len(course_entry["modules"]) + 1
            textbook_note = extras.get("textbook", "")
            full_mod = main_content
            if textbook_note:
                full_mod = f"{full_mod}\n\nPrescribed Textbook/Sections:\n{textbook_note}".strip()
            course_entry["modules"].append((mod_num, part_title, full_mod))
            add_fact(("course_module", primary_code, mod_num, part_title, full_mod))
            add_fact(("has_theory_modules", primary_code))
        elif "practical experiments" in part_lower or "practical components" in part_lower:
            exp_match = re.search(r"experiment\s*(\d+)", part_lower)
            exp_num = int(exp_match.group(1)) if exp_match else len(course_entry["experiments"]) + 1
            course_entry["experiments"].append((exp_num, part_title, main_content))
            add_fact(("course_experiment", primary_code, exp_num, part_title, main_content))
            add_fact(("has_lab_experiments", primary_code))
        elif "programming assignment" in part_lower:
            assign_match = re.search(r"assignment\s*(\d+)", part_lower)
            assign_num = int(assign_match.group(1)) if assign_match else len(course_entry["assignments"]) + 1
            course_entry["assignments"].append((assign_num, part_title, main_content))
            add_fact(("course_assignment", primary_code, assign_num, part_title, main_content))
        elif "complex experiments" in part_lower:
            course_entry["complex_experiments"] = main_content
            add_fact(("course_complex_experiments", primary_code, main_content))

        if "outcomes" in extras and not course_entry["outcomes"]:
            course_entry["outcomes"] = extras["outcomes"]
            add_fact(("course_outcomes", primary_code, extras["outcomes"]))
        if "resources" in extras:
            if not course_entry["resources"]:
                course_entry["resources"] = extras["resources"]
            elif extras["resources"] not in course_entry["resources"]:
                course_entry["resources"] = f"{course_entry['resources']}\n{extras['resources']}"
            add_fact(("course_resources", primary_code, extras["resources"]))
        if "activity" in extras:
            if not course_entry["activity"]:
                course_entry["activity"] = extras["activity"]
            elif extras["activity"] not in course_entry["activity"]:
                course_entry["activity"] = f"{course_entry['activity']}\n{extras['activity']}"
            add_fact(("course_activity", primary_code, extras["activity"]))
        if "note" in extras and extras["note"]:
            course_entry["note"] = extras["note"]
            add_fact(("course_note", primary_code, extras["note"]))
        if "implementation_note" in extras and extras["implementation_note"]:
            course_entry["implementation_note"] = extras["implementation_note"]
            add_fact(("course_implementation_note", primary_code, extras["implementation_note"]))

    concept_sections = _split_sections(CONCEPTS_PATH)
    for section in concept_sections:
        lines = section.splitlines()
        topic = lines[0][3:].strip()
        body = "\n".join(lines[1:]).strip()
        definition = ""
        simple = ""
        example = ""
        for line in lines[1:]:
            if line.startswith("**Definition:**"):
                definition = line.replace("**Definition:**", "", 1).strip()
            elif line.startswith("**Simple explanation:**"):
                simple = line.replace("**Simple explanation:**", "", 1).strip()
            elif line.startswith("**Example:**"):
                example = line.replace("**Example:**", "", 1).strip()
        concepts.append(
            {
                "topic": topic,
                "definition": definition,
                "simple": simple,
                "example": example,
                "body": body,
            }
        )
        add_fact(("concept", topic, definition, simple, example))

    # Verified academic tracks, progression, and prerequisite pairs across 5th -> 6th semester
    tracks = {
        "BCS501": "Software Engineering",
        "BCS502": "Networks and Systems",
        "BCS503": "Theory and Compilers",
        "BCSL504": "Web and Applications",
        "BCS515A": "Graphics and Vision",
        "BCS515B": "Artificial Intelligence and ML",
        "BCS515C": "Networks and Systems",
        "BCS515D": "Networks and Systems",
        "BCS508": "Environment and Sustainability",
        "BCS601": "Networks and Systems",
        "BCS602": "Artificial Intelligence and ML",
        "BCS613A": "Networks and Systems",
        "BCS613B": "Graphics and Vision",
        "BCS613C": "Theory and Compilers",
        "BCS613D": "Web and Applications",
        "BCS654A": "Algorithms and Data Structures",
        "BCS654B": "Networks and Systems",
        "BIS654C": "Web and Applications",
        "BAI654D": "Artificial Intelligence and ML",
        "BCSL606": "Artificial Intelligence and ML",
        "BIS657A": "Software Engineering",
        "BAIL657C": "Artificial Intelligence and ML",
        "BCSL657D": "Software Engineering",
    }
    for code, track in tracks.items():
        add_fact(("course_track", code, track))

    categories = {
        "BCS501": "Core Theory",
        "BCS502": "IPCC",
        "BCS503": "Core Theory",
        "BCSL504": "Core Lab",
        "BCS515A": "Professional Elective",
        "BCS515B": "Professional Elective",
        "BCS515C": "Professional Elective",
        "BCS515D": "Professional Elective",
        "BCS508": "Core Theory",
        "BCS601": "IPCC",
        "BCS602": "Core Theory",
        "BCS613A": "Professional Elective",
        "BCS613B": "Professional Elective",
        "BCS613C": "Professional Elective",
        "BCS613D": "Professional Elective",
        "BCS654A": "Open Elective",
        "BCS654B": "Open Elective",
        "BIS654C": "Open Elective",
        "BAI654D": "Open Elective",
        "BCSL606": "Core Lab",
        "BIS657A": "Ability Enhancement / Skill Lab",
        "BAIL657C": "Ability Enhancement / Skill Lab",
        "BCSL657D": "Ability Enhancement / Skill Lab",
    }
    for code, category in categories.items():
        add_fact(("course_category", code, category))

    add_fact(("semester_follows", 6, 5))
    for prev_code, next_code in [
        ("BCS501", "BIS657A"),
        ("BCS501", "BCSL657D"),
        ("BCS503", "BCS613C"),
        ("BCSL504", "BCS613D"),
        ("BCS515A", "BCS613B"),
        ("BCS515B", "BCS602"),
        ("BCS515B", "BAI654D"),
        ("BCS515D", "BCS601"),
        ("BCS602", "BCSL606"),
        ("BCS602", "BAIL657C"),
    ]:
        add_fact(("prerequisite_pair", prev_code, next_code))

    # Verified sample student readiness facts for symbolic rule queries
    add_fact(("studied_topic", "Shantanu", "AI"))
    add_fact(("completed_module", "Shantanu", "BCS515B", 1))
    add_fact(("completed_module", "Shantanu", "BCS515B", 2))
    add_fact(("has_attendance", "Shantanu", "sufficient"))
    add_fact(("has_cie", "Shantanu", "qualified"))

    return facts, courses, concepts, syllabus_sections, concept_sections


FACTS, COURSES_BY_CODE, CONCEPTS, SYLLABUS_SECTIONS, CONCEPT_SECTIONS = _build_knowledge()

COURSE_ALIAS_TO_CODE = {}
for _code, _info in COURSES_BY_CODE.items():
    COURSE_ALIAS_TO_CODE[_code] = _code
    for _alias in _info["aliases"]:
        COURSE_ALIAS_TO_CODE[_alias] = _code


# Verified first-order rules for 5th/6th semester syllabus and study reasoning
RULES = [
    Rule(
        name="fifth_semester_course",
        head=("is_fifth_semester_course", "?code", "?title"),
        body=[("course", "?code", "?title", 5, "?type")],
    ),
    Rule(
        name="sixth_semester_course",
        head=("is_sixth_semester_course", "?code", "?title"),
        body=[("course", "?code", "?title", 6, "?type")],
    ),
    Rule(
        name="theory_course",
        head=("is_theory_course", "?code", "?title"),
        body=[("course", "?code", "?title", "?sem", "Theory")],
    ),
    Rule(
        name="ipcc_course",
        head=("is_ipcc_course", "?code", "?title"),
        body=[("course", "?code", "?title", "?sem", "Theory/Practical (IPCC)")],
    ),
    Rule(
        name="lab_course",
        head=("is_lab_course", "?code", "?title"),
        body=[("course", "?code", "?title", "?sem", "Practical (Lab)")],
    ),
    Rule(
        name="practical_assessment_required",
        head=("requires_practical_assessment", "?code"),
        body=[("has_lab_experiments", "?code")],
    ),
    Rule(
        name="covers_module",
        head=("covers_syllabus_module", "?code", "?num", "?title"),
        body=[("course_module", "?code", "?num", "?title", "?content")],
    ),
    Rule(
        name="includes_experiment",
        head=("includes_lab_experiment", "?code", "?num", "?title"),
        body=[("course_experiment", "?code", "?num", "?title", "?content")],
    ),
    Rule(
        name="alias_maps_to_semester",
        head=("course_in_semester", "?alias", "?sem"),
        body=[("course_alias", "?alias", "?code"), ("course", "?code", "?title", "?sem", "?type")],
    ),
    Rule(
        name="primary_maps_to_semester",
        head=("course_in_semester", "?code", "?sem"),
        body=[("course", "?code", "?title", "?sem", "?type")],
    ),
    Rule(
        name="same_semester_courses",
        head=("same_semester", "?c1", "?c2"),
        body=[("course", "?c1", "?t1", "?sem", "?ty1"), ("course", "?c2", "?t2", "?sem", "?ty2")],
    ),
    Rule(
        name="same_track_courses",
        head=("same_track", "?c1", "?c2", "?track"),
        body=[("course_track", "?c1", "?track"), ("course_track", "?c2", "?track")],
    ),
    Rule(
        name="next_semester_progression",
        head=("next_semester_course", "?prev", "?next"),
        body=[
            ("prerequisite_pair", "?prev", "?next"),
            ("course", "?prev", "?t1", 5, "?ty1"),
            ("course", "?next", "?t2", 6, "?ty2"),
        ],
    ),
    Rule(
        name="ai_track_classification",
        head=("ai_domain_course", "?code", "?title", "?sem"),
        body=[
            ("course", "?code", "?title", "?sem", "?type"),
            ("course_track", "?code", "Artificial Intelligence and ML"),
        ],
    ),
    Rule(
        name="systems_track_classification",
        head=("systems_domain_course", "?code", "?title", "?sem"),
        body=[
            ("course", "?code", "?title", "?sem", "?type"),
            ("course_track", "?code", "Networks and Systems"),
        ],
    ),
    Rule(
        name="software_eng_track_classification",
        head=("software_eng_domain_course", "?code", "?title", "?sem"),
        body=[
            ("course", "?code", "?title", "?sem", "?type"),
            ("course_track", "?code", "Software Engineering"),
        ],
    ),
    Rule(
        name="prepared_by_topic",
        head=("prepared", "?student", "?topic"),
        body=[("studied_topic", "?student", "?topic")],
    ),
    Rule(
        name="prepared_by_modules",
        head=("prepared", "?student", "?code"),
        body=[("completed_module", "?student", "?code", 1), ("completed_module", "?student", "?code", 2)],
    ),
    Rule(
        name="exam_eligibility",
        head=("exam_eligible", "?student", "?code"),
        body=[
            ("course", "?code", "?title", "?sem", "?type"),
            ("has_attendance", "?student", "sufficient"),
            ("has_cie", "?student", "qualified"),
        ],
    ),
    Rule(
        name="sixth_semester_readiness",
        head=("can_take_sixth_sem_course", "?student", "?next"),
        body=[("prerequisite_pair", "?prev", "?next"), ("prepared", "?student", "?prev")],
    ),
    Rule(
        name="professional_elective_course",
        head=("is_professional_elective", "?code", "?title", "?sem"),
        body=[("course", "?code", "?title", "?sem", "?type"), ("course_category", "?code", "Professional Elective")],
    ),
    Rule(
        name="open_elective_course",
        head=("is_open_elective", "?code", "?title", "?sem"),
        body=[("course", "?code", "?title", "?sem", "?type"), ("course_category", "?code", "Open Elective")],
    ),
]
