from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.dsa.dag import validate_dag_edges
from app.modules.dsa.models import DsaCategory, DsaTopic, DsaTopicPrerequisite


@dataclass(frozen=True)
class TopicSeed:
    slug: str
    title: str
    difficulty: str
    availability_status: str
    parent_slug: str | None = None
    prereqs: tuple[str, ...] = ()


@dataclass(frozen=True)
class CategorySeed:
    stage_number: int
    slug: str
    title: str
    description: str
    topics: tuple[TopicSeed, ...]


CURRICULUM_SEED: tuple[CategorySeed, ...] = (
    CategorySeed(
        stage_number=1,
        slug="programming-foundations",
        title="Stage 1 — Programming Foundations",
        description="Core syntax, control flow, memory model, recursion basics, and asymptotic complexity.",
        topics=(
            TopicSeed("prog-fundamentals", "Programming Fundamentals", "FUNDAMENTAL", "AVAILABLE"),
            TopicSeed(
                "variables-data-types",
                "Variables and Data Types",
                "FUNDAMENTAL",
                "AVAILABLE",
                "prog-fundamentals",
                ("prog-fundamentals",),
            ),
            TopicSeed(
                "operators",
                "Operators",
                "FUNDAMENTAL",
                "AVAILABLE",
                "prog-fundamentals",
                ("variables-data-types",),
            ),
            TopicSeed(
                "conditions",
                "Conditions",
                "FUNDAMENTAL",
                "AVAILABLE",
                "prog-fundamentals",
                ("operators",),
            ),
            TopicSeed(
                "loops", "Loops", "FUNDAMENTAL", "AVAILABLE", "prog-fundamentals", ("conditions",)
            ),
            TopicSeed(
                "functions",
                "Functions",
                "FUNDAMENTAL",
                "AVAILABLE",
                "prog-fundamentals",
                ("loops",),
            ),
            TopicSeed(
                "arrays-strings-basics",
                "Arrays and Strings Fundamentals",
                "FUNDAMENTAL",
                "AVAILABLE",
                None,
                ("functions",),
            ),
            TopicSeed(
                "pointers-references",
                "Pointers and References",
                "FUNDAMENTAL",
                "AVAILABLE",
                None,
                ("variables-data-types",),
            ),
            TopicSeed(
                "recursion-fundamentals",
                "Recursion Fundamentals",
                "FUNDAMENTAL",
                "AVAILABLE",
                None,
                ("functions",),
            ),
            TopicSeed(
                "memory-management-basics",
                "Memory Management Basics",
                "FUNDAMENTAL",
                "AVAILABLE",
                None,
                ("pointers-references",),
            ),
            TopicSeed(
                "complexity-analysis",
                "Time and Space Complexity",
                "FUNDAMENTAL",
                "AVAILABLE",
                None,
                ("loops",),
            ),
            TopicSeed(
                "big-o-notation",
                "Big O, Omega, and Theta Notation",
                "FUNDAMENTAL",
                "AVAILABLE",
                "complexity-analysis",
                ("complexity-analysis",),
            ),
            TopicSeed(
                "case-analysis",
                "Best, Average, and Worst-Case Analysis",
                "FUNDAMENTAL",
                "AVAILABLE",
                "complexity-analysis",
                ("big-o-notation",),
            ),
        ),
    ),
    CategorySeed(
        stage_number=2,
        slug="arrays-strings-basic-algorithms",
        title="Stage 2 — Arrays, Strings and Basic Algorithms",
        description="Linear array manipulation, prefix sums, two pointers, sliding window, hashing, and matrices.",
        topics=(
            TopicSeed(
                "array-traversal",
                "Array Traversal, Insertion and Deletion",
                "EASY",
                "AVAILABLE",
                None,
                ("arrays-strings-basics", "complexity-analysis"),
            ),
            TopicSeed(
                "array-reverse-rotation",
                "Reverse Arrays and Rotation",
                "EASY",
                "AVAILABLE",
                None,
                ("array-traversal",),
            ),
            TopicSeed(
                "subarrays-prefix-sums",
                "Subarrays and Prefix Sums",
                "EASY",
                "AVAILABLE",
                None,
                ("array-traversal",),
            ),
            TopicSeed(
                "difference-arrays",
                "Difference Arrays",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("subarrays-prefix-sums",),
            ),
            TopicSeed(
                "two-pointers", "Two Pointers", "EASY", "AVAILABLE", None, ("array-traversal",)
            ),
            TopicSeed(
                "sliding-window",
                "Sliding Window",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("two-pointers", "subarrays-prefix-sums"),
            ),
            TopicSeed(
                "fast-slow-pointers",
                "Fast and Slow Pointers",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("two-pointers",),
            ),
            TopicSeed(
                "hash-tables-maps-sets",
                "Hash Tables, Hash Maps, and Hash Sets",
                "EASY",
                "AVAILABLE",
                None,
                ("array-traversal",),
            ),
            TopicSeed(
                "frequency-counting",
                "Frequency Counting",
                "EASY",
                "AVAILABLE",
                "hash-tables-maps-sets",
                ("hash-tables-maps-sets",),
            ),
            TopicSeed(
                "kadanes-algorithm",
                "Kadane's Algorithm",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("subarrays-prefix-sums",),
            ),
            TopicSeed(
                "matrix-spiral-traversal",
                "Matrix and Spiral Traversal",
                "EASY",
                "AVAILABLE",
                None,
                ("array-traversal",),
            ),
            TopicSeed(
                "basic-math-problem-solving",
                "Basic Mathematical Problem Solving",
                "EASY",
                "AVAILABLE",
                None,
                ("loops",),
            ),
        ),
    ),
    CategorySeed(
        stage_number=3,
        slug="searching-and-sorting",
        title="Stage 3 — Searching and Sorting",
        description="Linear/binary/ternary search variants and comparison/non-comparison sorting algorithms.",
        topics=(
            TopicSeed(
                "linear-search", "Linear Search", "EASY", "AVAILABLE", None, ("array-traversal",)
            ),
            TopicSeed(
                "binary-search",
                "Binary Search & Lower/Upper Bound",
                "EASY",
                "AVAILABLE",
                None,
                ("linear-search",),
            ),
            TopicSeed(
                "binary-search-on-answer",
                "Binary Search on Answer",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("binary-search",),
            ),
            TopicSeed(
                "rotated-and-2d-search",
                "Search in Rotated Arrays & 2D Matrices",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("binary-search", "matrix-spiral-traversal"),
            ),
            TopicSeed(
                "ternary-search", "Ternary Search", "MEDIUM", "DRAFT", None, ("binary-search",)
            ),
            TopicSeed(
                "elementary-sorts",
                "Bubble, Selection, and Insertion Sort",
                "EASY",
                "AVAILABLE",
                None,
                ("array-traversal",),
            ),
            TopicSeed(
                "merge-sort",
                "Merge Sort",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("elementary-sorts", "recursion-fundamentals"),
            ),
            TopicSeed(
                "quick-sort",
                "Quick Sort",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("elementary-sorts", "recursion-fundamentals"),
            ),
            TopicSeed(
                "counting-radix-bucket-sort",
                "Counting, Radix, and Bucket Sort",
                "MEDIUM",
                "DRAFT",
                None,
                ("frequency-counting",),
            ),
            TopicSeed(
                "comparators-and-stability",
                "Custom Comparators & Sort Stability",
                "EASY",
                "AVAILABLE",
                None,
                ("merge-sort",),
            ),
        ),
    ),
    CategorySeed(
        stage_number=4,
        slug="linked-lists",
        title="Stage 4 — Linked Lists",
        description="Singly, doubly, and circular linked lists, reversal, cycle detection, and merging.",
        topics=(
            TopicSeed(
                "singly-linked-lists",
                "Singly Linked Lists",
                "EASY",
                "AVAILABLE",
                None,
                ("pointers-references",),
            ),
            TopicSeed(
                "doubly-circular-linked-lists",
                "Doubly and Circular Linked Lists",
                "EASY",
                "AVAILABLE",
                None,
                ("singly-linked-lists",),
            ),
            TopicSeed(
                "linked-list-reversal-middle",
                "Reversal and Middle Element",
                "EASY",
                "AVAILABLE",
                None,
                ("singly-linked-lists", "fast-slow-pointers"),
            ),
            TopicSeed(
                "floyds-cycle-detection",
                "Floyd's Cycle Detection",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("fast-slow-pointers", "singly-linked-lists"),
            ),
            TopicSeed(
                "merge-intersect-linked-lists",
                "Merging & Intersection of Linked Lists",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("singly-linked-lists",),
            ),
        ),
    ),
    CategorySeed(
        stage_number=5,
        slug="stacks-queues-deques",
        title="Stage 5 — Stacks, Queues and Deques",
        description="Linear LIFO/FIFO structures, circular queues, monotonic stacks/queues, and expressions.",
        topics=(
            TopicSeed(
                "stack-operations",
                "Stack Operations and Applications",
                "EASY",
                "AVAILABLE",
                None,
                ("array-traversal", "singly-linked-lists"),
            ),
            TopicSeed(
                "queue-circular-deque",
                "Queue, Circular Queue, and Deque",
                "EASY",
                "AVAILABLE",
                None,
                ("array-traversal", "singly-linked-lists"),
            ),
            TopicSeed(
                "monotonic-stack",
                "Monotonic Stacks & Next Greater Element",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("stack-operations",),
            ),
            TopicSeed(
                "monotonic-queue",
                "Monotonic Queues",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("queue-circular-deque", "sliding-window"),
            ),
            TopicSeed(
                "expression-evaluation",
                "Infix, Postfix, Prefix & Evaluation",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("stack-operations",),
            ),
            TopicSeed(
                "largest-rectangle-histogram",
                "Largest Rectangle in Histogram",
                "HARD",
                "DRAFT",
                None,
                ("monotonic-stack",),
            ),
        ),
    ),
    CategorySeed(
        stage_number=6,
        slug="recursion-and-backtracking",
        title="Stage 6 — Recursion and Backtracking",
        description="Recursion trees, subsets, permutations, constraint satisfaction, and branch and bound.",
        topics=(
            TopicSeed(
                "recursion-trees-complexity",
                "Recursion Trees & Recursive Complexity",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("recursion-fundamentals", "complexity-analysis"),
            ),
            TopicSeed(
                "subsets-subsequences",
                "Subsets and Subsequences",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("recursion-trees-complexity",),
            ),
            TopicSeed(
                "permutations-combinations",
                "Permutations, Combinations & Combination Sum",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("subsets-subsequences",),
            ),
            TopicSeed(
                "n-queens-sudoku",
                "N-Queens and Sudoku Solver",
                "HARD",
                "AVAILABLE",
                None,
                ("permutations-combinations",),
            ),
            TopicSeed(
                "maze-word-search",
                "Maze Problems and Word Search",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("permutations-combinations", "matrix-spiral-traversal"),
            ),
            TopicSeed(
                "branch-and-bound",
                "Branch and Bound Fundamentals",
                "HARD",
                "PLANNED",
                None,
                ("n-queens-sudoku",),
            ),
        ),
    ),
    CategorySeed(
        stage_number=7,
        slug="trees",
        title="Stage 7 — Trees",
        description="Binary trees, traversals, BSTs, LCA, balanced trees (AVL/Red-Black), and Tree DP.",
        topics=(
            TopicSeed(
                "tree-fundamentals",
                "Tree Fundamentals & Binary Trees",
                "EASY",
                "AVAILABLE",
                None,
                ("recursion-fundamentals", "queue-circular-deque"),
            ),
            TopicSeed(
                "binary-tree-traversals",
                "Preorder, Inorder, Postorder & Level-Order",
                "EASY",
                "AVAILABLE",
                None,
                ("tree-fundamentals", "stack-operations"),
            ),
            TopicSeed(
                "tree-height-diameter",
                "Tree Height, Depth, and Diameter",
                "EASY",
                "AVAILABLE",
                None,
                ("binary-tree-traversals",),
            ),
            TopicSeed(
                "binary-search-trees",
                "Binary Search Trees (Insert & Delete)",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("binary-tree-traversals", "binary-search"),
            ),
            TopicSeed(
                "tree-lca-construction",
                "Lowest Common Ancestor & Construction",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("binary-tree-traversals",),
            ),
            TopicSeed(
                "tree-serialization",
                "Tree Serialization",
                "MEDIUM",
                "DRAFT",
                None,
                ("binary-tree-traversals",),
            ),
            TopicSeed(
                "avl-red-black-trees",
                "Balanced Trees: AVL and Red-Black Trees",
                "HARD",
                "PLANNED",
                None,
                ("binary-search-trees",),
            ),
        ),
    ),
    CategorySeed(
        stage_number=8,
        slug="heaps-and-tries",
        title="Stage 8 — Heaps and Tries",
        description="Min/max heaps, priority queue applications, Top-K patterns, and prefix/bitwise tries.",
        topics=(
            TopicSeed(
                "heaps-priority-queues",
                "Min/Max Heap, Construction & Heap Sort",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("tree-fundamentals", "array-traversal"),
            ),
            TopicSeed(
                "top-k-k-way-merge",
                "Top K Elements & K-Way Merge",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("heaps-priority-queues",),
            ),
            TopicSeed(
                "trie-prefix-search",
                "Trie, Prefix Search & Word Dictionary",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("tree-fundamentals", "hash-tables-maps-sets"),
            ),
            TopicSeed(
                "bitwise-trie", "Bitwise Trie", "HARD", "PLANNED", None, ("trie-prefix-search",)
            ),
        ),
    ),
    CategorySeed(
        stage_number=9,
        slug="graph-algorithms",
        title="Stage 9 — Graph Algorithms",
        description="Graph representations, BFS/DFS, topological sort, shortest paths, MST, DSU, and SCC.",
        topics=(
            TopicSeed(
                "graph-fundamentals",
                "Graph Representations (Matrix & List)",
                "EASY",
                "AVAILABLE",
                None,
                ("tree-fundamentals",),
            ),
            TopicSeed(
                "bfs-dfs",
                "Breadth First Search & Depth First Search",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("graph-fundamentals", "queue-circular-deque", "stack-operations"),
            ),
            TopicSeed(
                "connected-components-cycles",
                "Connected Components, Cycles & Bipartite",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("bfs-dfs",),
            ),
            TopicSeed(
                "topological-sort-kahns",
                "Topological Sorting & Kahn's Algorithm",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("bfs-dfs",),
            ),
            TopicSeed(
                "dijkstra-shortest-path",
                "Dijkstra's Shortest Path",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("bfs-dfs", "heaps-priority-queues"),
            ),
            TopicSeed(
                "bellman-ford-floyd-warshall",
                "Bellman-Ford and Floyd-Warshall",
                "MEDIUM",
                "DRAFT",
                None,
                ("dijkstra-shortest-path",),
            ),
            TopicSeed(
                "dsu-mst",
                "Disjoint Set Union, Prim's & Kruskal's MST",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("connected-components-cycles",),
            ),
            TopicSeed(
                "scc-bridges-articulation",
                "SCC (Kosaraju/Tarjan), Bridges & Articulation",
                "HARD",
                "PLANNED",
                None,
                ("topological-sort-kahns",),
            ),
        ),
    ),
    CategorySeed(
        stage_number=10,
        slug="greedy-algorithms",
        title="Stage 10 — Greedy Algorithms",
        description="Interval scheduling, fractional knapsack, Huffman coding, and exchange arguments.",
        topics=(
            TopicSeed(
                "greedy-fundamentals",
                "Greedy Fundamentals & Activity Selection",
                "EASY",
                "AVAILABLE",
                None,
                ("comparators-and-stability",),
            ),
            TopicSeed(
                "interval-scheduling-merging",
                "Interval Scheduling, Merging & Meeting Rooms",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("greedy-fundamentals",),
            ),
            TopicSeed(
                "fractional-knapsack-huffman",
                "Fractional Knapsack, Job Sequencing & Huffman",
                "MEDIUM",
                "DRAFT",
                None,
                ("greedy-fundamentals", "heaps-priority-queues"),
            ),
            TopicSeed(
                "greedy-proofs-exchange",
                "Greedy Proofs & Exchange Arguments",
                "HARD",
                "PLANNED",
                None,
                ("interval-scheduling-merging",),
            ),
        ),
    ),
    CategorySeed(
        stage_number=11,
        slug="dynamic-programming",
        title="Stage 11 — Dynamic Programming",
        description="Memoization, tabulation, knapsack, subsequences, grid/tree/bitmask/digit DP.",
        topics=(
            TopicSeed(
                "dp-fundamentals",
                "DP Fundamentals: Memoization & Tabulation",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("recursion-trees-complexity",),
            ),
            TopicSeed(
                "fibonacci-stairs-robber",
                "Fibonacci, Climbing Stairs & House Robber",
                "EASY",
                "AVAILABLE",
                None,
                ("dp-fundamentals",),
            ),
            TopicSeed(
                "knapsack-subset-coin",
                "0/1 & Unbounded Knapsack, Coin Change, Subset Sum",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("dp-fundamentals",),
            ),
            TopicSeed(
                "lcs-lis-edit-distance",
                "LCS, LIS, and Edit Distance",
                "MEDIUM",
                "AVAILABLE",
                None,
                ("dp-fundamentals",),
            ),
            TopicSeed(
                "grid-and-interval-dp",
                "Grid DP, Partition & Matrix Chain Multiplication",
                "MEDIUM",
                "DRAFT",
                None,
                ("knapsack-subset-coin",),
            ),
            TopicSeed(
                "tree-bitmask-digit-dp",
                "Tree DP, Bitmask DP, Digit DP & Graph DP",
                "HARD",
                "PLANNED",
                None,
                ("grid-and-interval-dp", "bfs-dfs"),
            ),
        ),
    ),
    CategorySeed(
        stage_number=12,
        slug="bit-manipulation-and-mathematics",
        title="Stage 12 — Bit Manipulation and Mathematics",
        description="Bitwise operators, bitmasking, Euclidean GCD, Sieve, modular arithmetic, combinatorics.",
        topics=(
            TopicSeed(
                "bitwise-basics",
                "Binary Representation, Shifts & Set Bits",
                "EASY",
                "DRAFT",
                None,
                ("basic-math-problem-solving",),
            ),
            TopicSeed(
                "gcd-sieve-primes",
                "Euclidean GCD, Sieve & Prime Factorization",
                "MEDIUM",
                "DRAFT",
                None,
                ("basic-math-problem-solving",),
            ),
            TopicSeed(
                "modular-arithmetic-combinatorics",
                "Modular Exponentiation & Combinatorics",
                "MEDIUM",
                "PLANNED",
                None,
                ("gcd-sieve-primes",),
            ),
        ),
    ),
    CategorySeed(
        stage_number=13,
        slug="string-algorithms",
        title="Stage 13 — String Algorithms",
        description="KMP, Z algorithm, Rabin-Karp rolling hash, Manacher's, and suffix arrays.",
        topics=(
            TopicSeed(
                "kmp-z-rabin-karp",
                "KMP, Z Algorithm & Rabin-Karp Rolling Hash",
                "HARD",
                "PLANNED",
                None,
                ("subarrays-prefix-sums", "hash-tables-maps-sets"),
            ),
            TopicSeed(
                "manachers-suffix-arrays",
                "Manacher's Algorithm & Suffix Arrays",
                "HARD",
                "PLANNED",
                None,
                ("kmp-z-rabin-karp",),
            ),
        ),
    ),
    CategorySeed(
        stage_number=14,
        slug="advanced-data-structures",
        title="Stage 14 — Advanced Data Structures",
        description="Fenwick tree, segment tree with lazy propagation, sparse table, HLD, centroid decomposition.",
        topics=(
            TopicSeed(
                "fenwick-segment-trees",
                "Fenwick Tree (BIT) & Segment Tree",
                "HARD",
                "PLANNED",
                None,
                ("tree-fundamentals", "subarrays-prefix-sums"),
            ),
            TopicSeed(
                "lazy-sparse-persistent",
                "Lazy Propagation, Sparse Table & Persistent DS",
                "HARD",
                "PLANNED",
                None,
                ("fenwick-segment-trees",),
            ),
            TopicSeed(
                "hld-centroid-decomposition",
                "Heavy-Light & Centroid Decomposition",
                "HARD",
                "PLANNED",
                None,
                ("fenwick-segment-trees", "tree-lca-construction"),
            ),
        ),
    ),
    CategorySeed(
        stage_number=15,
        slug="advanced-competitive-programming",
        title="Stage 15 — Advanced Competitive Programming",
        description="Max flow, Convex Hull Trick, D&C DP optimization, Grundy numbers, and sweep line.",
        topics=(
            TopicSeed(
                "network-max-flow",
                "Max Flow (Ford-Fulkerson, Edmonds-Karp, Matching)",
                "HARD",
                "PLANNED",
                None,
                ("bfs-dfs",),
            ),
            TopicSeed(
                "advanced-dp-optimizations",
                "Convex Hull Trick & D&C DP Optimization",
                "HARD",
                "PLANNED",
                None,
                ("grid-and-interval-dp",),
            ),
            TopicSeed(
                "game-theory-geometry",
                "Grundy Numbers, Sweep Line & Geometry",
                "HARD",
                "PLANNED",
                None,
                ("modular-arithmetic-combinatorics",),
            ),
        ),
    ),
)


def validate_seed_dag() -> None:
    """Verify at import/test time that the seeded 15-stage curriculum has zero cycles."""
    edges: list[tuple[str, str]] = []
    for cat in CURRICULUM_SEED:
        for topic in cat.topics:
            for prereq in topic.prereqs:
                edges.append((prereq, topic.slug))
    validate_dag_edges(edges)


def seed_dsa_curriculum(db: Session) -> None:
    """Idempotently seed all 15 DSA stages, topics, and prerequisite edges."""
    validate_seed_dag()

    existing_cats = {c.slug: c for c in db.scalars(select(DsaCategory)).all()}
    for cat_seed in CURRICULUM_SEED:
        if cat_seed.slug not in existing_cats:
            cat = DsaCategory(
                stage_number=cat_seed.stage_number,
                slug=cat_seed.slug,
                title=cat_seed.title,
                description=cat_seed.description,
            )
            db.add(cat)
            existing_cats[cat_seed.slug] = cat
    db.flush()

    existing_topics = {t.slug: t for t in db.scalars(select(DsaTopic)).all()}
    for cat_seed in CURRICULUM_SEED:
        cat = existing_cats[cat_seed.slug]
        for idx, topic_seed in enumerate(cat_seed.topics, start=1):
            if topic_seed.slug not in existing_topics:
                topic = DsaTopic(
                    category_id=cat.id,
                    slug=topic_seed.slug,
                    title=topic_seed.title,
                    difficulty=topic_seed.difficulty,
                    availability_status=topic_seed.availability_status,
                    sort_order=idx,
                )
                db.add(topic)
                existing_topics[topic_seed.slug] = topic
    db.flush()

    # Link parent topics and prerequisite edges
    existing_edges = {
        (e.topic_id, e.prerequisite_topic_id)
        for e in db.scalars(select(DsaTopicPrerequisite)).all()
    }
    for cat_seed in CURRICULUM_SEED:
        for topic_seed in cat_seed.topics:
            topic = existing_topics[topic_seed.slug]
            if topic_seed.parent_slug and topic.parent_topic_id is None:
                topic.parent_topic_id = existing_topics[topic_seed.parent_slug].id
            for prereq_slug in topic_seed.prereqs:
                prereq = existing_topics[prereq_slug]
                pair = (topic.id, prereq.id)
                if pair not in existing_edges:
                    db.add(
                        DsaTopicPrerequisite(
                            topic_id=topic.id,
                            prerequisite_topic_id=prereq.id,
                        )
                    )
                    existing_edges.add(pair)

    db.commit()
