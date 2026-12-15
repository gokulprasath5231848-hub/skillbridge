from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.assessments.models import (
    Assessment,
    Question,
    Skill,
    SkillPrerequisite,
)


@dataclass(frozen=True)
class SkillSeed:
    slug: str
    name: str
    category: str
    dsa_topic_slug: str | None
    prereqs: tuple[str, ...] = ()


@dataclass(frozen=True)
class QuestionSeed:
    skill_slug: str
    question_type: str
    prompt: str
    code_snippet: str | None
    options: tuple[str, ...]
    correct_answer: str
    explanation: str
    difficulty: str


SKILL_SEEDS: tuple[SkillSeed, ...] = (
    SkillSeed("prog-fundamentals", "Programming Fundamentals", "Foundations", "prog-fundamentals"),
    SkillSeed(
        "variables-types",
        "Variables and Data Types",
        "Foundations",
        "variables-data-types",
        ("prog-fundamentals",),
    ),
    SkillSeed(
        "conditions", "Conditions & Branching", "Foundations", "conditions", ("variables-types",)
    ),
    SkillSeed("loops", "Loops & Iteration", "Foundations", "loops", ("conditions",)),
    SkillSeed("functions", "Functions & Scope", "Foundations", "functions", ("loops",)),
    SkillSeed("arrays", "Arrays & Indexing", "Data Structures", "array-traversal", ("loops",)),
    SkillSeed(
        "strings", "Strings & Parsing", "Data Structures", "arrays-strings-basics", ("arrays",)
    ),
    SkillSeed(
        "pointers-refs",
        "Pointers and References",
        "Memory",
        "pointers-references",
        ("variables-types",),
    ),
    SkillSeed(
        "recursion", "Recursion", "Problem Solving", "recursion-fundamentals", ("functions",)
    ),
    SkillSeed(
        "basic-problem-solving",
        "Basic Problem-Solving",
        "Problem Solving",
        "basic-math-problem-solving",
        ("loops",),
    ),
    SkillSeed(
        "algorithmic-thinking",
        "Algorithmic Thinking & Complexity",
        "Algorithms",
        "complexity-analysis",
        ("arrays", "recursion"),
    ),
)

DIAGNOSTIC_QUESTIONS: tuple[QuestionSeed, ...] = (
    QuestionSeed(
        skill_slug="prog-fundamentals",
        question_type="CONCEPTUAL",
        prompt="Which statement best describes an invariant in a loop?",
        code_snippet=None,
        options=(
            "A variable that never changes type",
            "A condition that holds true before and after every iteration",
            "A constant declared with const",
            "A loop that runs exactly n times",
        ),
        correct_answer="1",
        explanation="A loop invariant is a logical property preserved across every iteration, used to prove correctness.",
        difficulty="EASY",
    ),
    QuestionSeed(
        skill_slug="variables-types",
        question_type="OUTPUT_PREDICTION",
        prompt="What does this C++ snippet print?",
        code_snippet="int a = 100000;\nint b = 100000;\nlong long c = 1LL * a * b;\ncout << c;",
        options=("1410065408", "10000000000", "0", "Compile error"),
        correct_answer="1",
        explanation="Multiplying by 1LL promotes the expression to 64-bit long long before multiplication, avoiding 32-bit overflow.",
        difficulty="EASY",
    ),
    QuestionSeed(
        skill_slug="conditions",
        question_type="CODE_TRACING",
        prompt="What value is returned when x = 15?",
        code_snippet="int classify(int x) {\n    if (x % 3 == 0 && x % 5 == 0) return 3;\n    if (x % 3 == 0) return 1;\n    if (x % 5 == 0) return 2;\n    return 0;\n}",
        options=("0", "1", "2", "3"),
        correct_answer="3",
        explanation="The combined divisibility branch is checked first, so x = 15 returns 3.",
        difficulty="EASY",
    ),
    QuestionSeed(
        skill_slug="loops",
        question_type="OUTPUT_PREDICTION",
        prompt="How many times does the inner statement execute for n = 8?",
        code_snippet="int cnt = 0;\nfor (int i = 1; i < n; i *= 2) {\n    cnt++;\n}",
        options=("2", "3", "4", "8"),
        correct_answer="1",
        explanation="i takes values 1, 2, 4 (3 iterations); i = 8 fails i < 8.",
        difficulty="EASY",
    ),
    QuestionSeed(
        skill_slug="functions",
        question_type="OUTPUT_PREDICTION",
        prompt="What is printed after calling swapAttempt(x, y)?",
        code_snippet="void swapAttempt(int a, int& b) { int t = a; a = b; b = t; }\nint x = 3, y = 7;\nswapAttempt(x, y);\ncout << x << ' ' << y;",
        options=("7 3", "3 3", "3 7", "7 7"),
        correct_answer="1",
        explanation="a is passed by value (copy), while b is a reference to y, so x stays 3 and y becomes 3.",
        difficulty="MEDIUM",
    ),
    QuestionSeed(
        skill_slug="arrays",
        question_type="MCQ",
        prompt="What is the worst-case time complexity to insert an element at index 0 of a dynamic array of size n?",
        code_snippet=None,
        options=("O(1)", "O(log n)", "O(n)", "O(n log n)"),
        correct_answer="2",
        explanation="Inserting at index 0 requires shifting all n existing elements one position to the right.",
        difficulty="EASY",
    ),
    QuestionSeed(
        skill_slug="strings",
        question_type="CONCEPTUAL",
        prompt="Why is `s += ch` preferred over `s = s + ch` inside a loop in C++?",
        code_snippet=None,
        options=(
            "s += ch mutates in-place (amortized O(1)), avoiding O(n) copies per iteration",
            "s = s + ch does not compile for std::string",
            "s += ch automatically sorts characters",
            "Both have identical O(n^2) complexity",
        ),
        correct_answer="0",
        explanation="Appending in-place avoids allocating and copying the full string on every iteration.",
        difficulty="MEDIUM",
    ),
    QuestionSeed(
        skill_slug="pointers-refs",
        question_type="CODE_TRACING",
        prompt="What does this pointer snippet output?",
        code_snippet="int v = 10;\nint* p = &v;\n*p += 5;\ncout << v;",
        options=("10", "15", "Address of v", "Undefined behavior"),
        correct_answer="1",
        explanation="*p dereferences the pointer to v, mutating v directly to 15.",
        difficulty="EASY",
    ),
    QuestionSeed(
        skill_slug="recursion",
        question_type="CODE_TRACING",
        prompt="What does mystery(4) return?",
        code_snippet="int mystery(int n) {\n    if (n <= 1) return n;\n    return mystery(n - 1) + mystery(n - 2);\n}",
        options=("2", "3", "4", "5"),
        correct_answer="1",
        explanation="This computes Fibonacci(4): f(0)=0, f(1)=1, f(2)=1, f(3)=2, f(4)=3.",
        difficulty="MEDIUM",
    ),
    QuestionSeed(
        skill_slug="basic-problem-solving",
        question_type="PROBLEM_SOLVING",
        prompt="Given an array of n integers where 1 <= n <= 10^5, you need to answer 10^5 range-sum queries [L, R]. Which preprocessing approach meets time limits?",
        code_snippet=None,
        options=(
            "Loop from L to R on every query",
            "Build a prefix sum array in O(n) and answer each query in O(1)",
            "Sort the array before each query",
            "Use nested loops to cache all O(n^2) pairs",
        ),
        correct_answer="1",
        explanation="Prefix sums give O(n) build and O(1) query, whereas O(n^2) exceeds both time and memory.",
        difficulty="MEDIUM",
    ),
    QuestionSeed(
        skill_slug="algorithmic-thinking",
        question_type="ALGORITHM_SELECTION",
        prompt="You are given a sorted array of 10^6 integers and need to find the first index >= target. Which algorithm is optimal?",
        code_snippet=None,
        options=(
            "Linear scan",
            "Bubble sort then scan",
            "Binary search (lower_bound) in O(log n)",
            "Depth-First Search",
        ),
        correct_answer="2",
        explanation="Sorted order provides monotonicity, allowing lower_bound binary search in ~20 comparisons.",
        difficulty="EASY",
    ),
    QuestionSeed(
        skill_slug="algorithmic-thinking",
        question_type="ALGORITHM_SELECTION",
        prompt="To find the maximum sum of any contiguous subarray of fixed size k in O(n) time and O(1) space, which pattern applies?",
        code_snippet=None,
        options=(
            "Backtracking",
            "Fixed-size Sliding Window",
            "Floyd-Warshall",
            "2D Dynamic Programming",
        ),
        correct_answer="1",
        explanation="Sliding window updates the window sum in O(1) per step by adding entering and subtracting leaving elements.",
        difficulty="MEDIUM",
    ),
)


def seed_skill_dna(db: Session) -> Assessment:
    """Idempotently seed Skill DNA skills, prerequisites, and initial diagnostic assessment."""
    existing_skills = {s.slug: s for s in db.scalars(select(Skill)).all()}
    for s_seed in SKILL_SEEDS:
        if s_seed.slug not in existing_skills:
            skill = Skill(
                slug=s_seed.slug,
                name=s_seed.name,
                category=s_seed.category,
                dsa_topic_slug=s_seed.dsa_topic_slug,
            )
            db.add(skill)
            existing_skills[s_seed.slug] = skill
    db.flush()

    existing_prereqs = {
        (p.skill_id, p.prerequisite_skill_id) for p in db.scalars(select(SkillPrerequisite)).all()
    }
    for s_seed in SKILL_SEEDS:
        skill = existing_skills[s_seed.slug]
        for pre_slug in s_seed.prereqs:
            pre = existing_skills[pre_slug]
            pair = (skill.id, pre.id)
            if pair not in existing_prereqs:
                db.add(SkillPrerequisite(skill_id=skill.id, prerequisite_skill_id=pre.id))
                existing_prereqs.add(pair)

    assessment = db.scalar(select(Assessment).where(Assessment.slug == "skill-dna-diagnostic-v1"))
    if assessment is None:
        assessment = Assessment(
            slug="skill-dna-diagnostic-v1",
            title="Skill DNA — Programming & Algorithmic Diagnostic",
            description=(
                "Evaluates fundamentals across 11 core categories to generate your initial "
                "skill profile and prerequisite recommendations."
            ),
            assessment_type="DIAGNOSTIC",
            time_limit_minutes=20,
            is_published=True,
        )
        db.add(assessment)
        db.flush()

        for idx, q_seed in enumerate(DIAGNOSTIC_QUESTIONS, start=1):
            db.add(
                Question(
                    assessment_id=assessment.id,
                    skill_id=existing_skills[q_seed.skill_slug].id,
                    question_type=q_seed.question_type,
                    prompt_markdown=q_seed.prompt,
                    code_snippet=q_seed.code_snippet,
                    options=list(q_seed.options),
                    correct_answer=q_seed.correct_answer,
                    explanation=q_seed.explanation,
                    difficulty=q_seed.difficulty,
                    sort_order=idx,
                )
            )

    db.commit()
    db.refresh(assessment)
    return assessment
