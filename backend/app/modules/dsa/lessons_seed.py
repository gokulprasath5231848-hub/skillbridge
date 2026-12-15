from dataclasses import dataclass

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.dsa.models import DsaLesson, DsaProblem, DsaTopic


@dataclass(frozen=True)
class ProblemSeed:
    slug: str
    title: str
    difficulty: str
    pattern: str
    learning_objective: str


@dataclass(frozen=True)
class LessonSeed:
    topic_slug: str
    title: str
    objectives: tuple[str, ...]
    analogy: str
    explanation: str
    visual_steps: tuple[dict[str, object], ...]
    walkthrough: str
    pseudocode: str
    cpp_code: str
    time_complexity: str
    space_complexity: str
    edge_cases: tuple[str, ...]
    common_mistakes: tuple[str, ...]
    checkpoints: tuple[dict[str, object], ...]
    problems: tuple[ProblemSeed, ...]


def _q(
    prompt: str, options: tuple[str, ...], correct_index: int, explanation: str
) -> dict[str, object]:
    return {
        "prompt": prompt,
        "options": list(options),
        "correct_index": correct_index,
        "explanation": explanation,
    }


CORE_LESSONS: tuple[LessonSeed, ...] = (
    LessonSeed(
        topic_slug="prog-fundamentals",
        title="Programming Fundamentals & Control Flow",
        objectives=(
            "Understand variables, types, branching, and iteration",
            "Trace loop invariants",
        ),
        analogy="A recipe executes step-by-step, branching on ingredients and repeating steps until done.",
        explanation="Programs transform typed state using deterministic control flow: sequence, selection, and iteration.",
        visual_steps=(
            {"label": "Initialize sum = 0, i = 1", "array": [1, 2, 3, 4], "active": [0]},
            {"label": "Accumulate element at index 1", "array": [1, 2, 3, 4], "active": [0, 1]},
            {"label": "Loop terminates at n", "array": [1, 2, 3, 4], "active": [0, 1, 2, 3]},
        ),
        walkthrough="Initialize accumulator, iterate i from 0 to n-1, update state, and return result.",
        pseudocode="sum <- 0\nfor i <- 0 to n - 1:\n  sum <- sum + arr[i]\nreturn sum",
        cpp_code=(
            "long long sumArray(const std::vector<int>& arr) {\n"
            "    long long total = 0;\n"
            "    for (int x : arr) total += x;\n"
            "    return total;\n"
            "}"
        ),
        time_complexity="O(n)",
        space_complexity="O(1)",
        edge_cases=("Empty input vector", "32-bit integer overflow when summing large values"),
        common_mistakes=("Using int instead of long long for large sums", "Off-by-one loop bounds"),
        checkpoints=(
            _q(
                "Why use long long for array sums?",
                (
                    "Faster CPU ops",
                    "Prevents 32-bit overflow",
                    "Saves memory",
                    "Required by std::vector",
                ),
                1,
                "Summing 10^5 ints up to 10^9 exceeds 32-bit signed int.",
            ),
            _q(
                "Space complexity of a single accumulator loop?",
                ("O(n)", "O(log n)", "O(1)", "O(n^2)"),
                2,
                "Only a constant number of scalar variables are used.",
            ),
        ),
        problems=(
            ProblemSeed(
                "pf-sum-even", "Sum of Even Elements", "EASY", "Iteration", "Filter and accumulate"
            ),
            ProblemSeed(
                "pf-second-largest",
                "Second Largest Element",
                "MEDIUM",
                "Single Pass",
                "Track top-2 state",
            ),
            ProblemSeed(
                "pf-run-length",
                "Run-Length Encoding",
                "HARD",
                "State Machine",
                "Maintain group boundaries",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="complexity-analysis",
        title="Asymptotic Time & Space Complexity",
        objectives=(
            "Derive Big-O, Omega, and Theta bounds",
            "Compare linear, logarithmic, and quadratic growth",
        ),
        analogy="Measuring how travel time scales with distance rather than stopwatch jitter on one trip.",
        explanation="Asymptotic analysis expresses how operations and auxiliary memory scale as input size n grows.",
        visual_steps=(
            {"label": "O(1) constant lookup", "array": [1, 1, 1, 1], "active": [0]},
            {"label": "O(log n) halving steps", "array": [16, 8, 4, 2, 1], "active": [1, 2]},
            {"label": "O(n) linear scan", "array": [1, 2, 3, 4, 5], "active": [0, 1, 2, 3, 4]},
        ),
        walkthrough="Count dominant operations inside nested loops and drop lower-order terms and constants.",
        pseudocode="for i <- 1 to n:\n  j <- i\n  while j > 1: j <- j / 2",
        cpp_code=(
            "int countHalvings(int n) {\n"
            "    int ops = 0;\n"
            "    for (int i = 1; i <= n; ++i) {\n"
            "        for (int j = i; j > 1; j /= 2) ++ops;\n"
            "    }\n"
            "    return ops;\n"
            "}"
        ),
        time_complexity="O(n log n)",
        space_complexity="O(1)",
        edge_cases=("n = 0 or n = 1", "Input-dependent early exit vs worst case"),
        common_mistakes=(
            "Assuming nested loops are always O(n^2)",
            "Ignoring recursion stack space",
        ),
        checkpoints=(
            _q(
                "Time complexity of halving n until 1?",
                ("O(1)", "O(log n)", "O(n)", "O(n log n)"),
                1,
                "Dividing by 2 takes floor(log2(n)) steps.",
            ),
            _q(
                "What does auxiliary space exclude?",
                ("Recursion stack", "Hash map", "Input array", "Temp vector"),
                2,
                "Auxiliary space measures extra memory beyond the input.",
            ),
        ),
        problems=(
            ProblemSeed(
                "ca-loop-count",
                "Count Exact Loop Steps",
                "EASY",
                "Counting",
                "Analyze single & nested loops",
            ),
            ProblemSeed(
                "ca-harmonic-sum",
                "Harmonic Divisor Loop",
                "MEDIUM",
                "Harmonic Series",
                "Recognize O(n log n) bounds",
            ),
            ProblemSeed(
                "ca-amortized-push",
                "Amortized Dynamic Array Growth",
                "HARD",
                "Amortized Analysis",
                "Prove O(1) amortized append",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="array-traversal",
        title="Arrays: Traversal, Insertion & Deletion",
        objectives=(
            "Perform O(1) random access",
            "Understand O(n) shift cost for middle insert/delete",
        ),
        analogy="Contiguous lockers numbered 0..n-1: jumping to locker k is instant, inserting shifts neighbors.",
        explanation="Contiguous memory enables O(1) indexing and cache-friendly iteration, while middle shifts take O(n).",
        visual_steps=(
            {"label": "Initial contiguous array", "array": [10, 20, 30, 40], "active": []},
            {
                "label": "Shift elements right from index 1",
                "array": [10, 20, 20, 30, 40],
                "active": [2, 3, 4],
            },
            {"label": "Write 15 at index 1", "array": [10, 15, 20, 30, 40], "active": [1]},
        ),
        walkthrough="Shift elements backward from the end when inserting so values are not overwritten.",
        pseudocode="for i <- n down to pos + 1:\n  arr[i] <- arr[i - 1]\narr[pos] <- val",
        cpp_code=(
            "void insertAt(std::vector<int>& arr, size_t pos, int val) {\n"
            "    arr.push_back(0);\n"
            "    for (size_t i = arr.size() - 1; i > pos; --i) arr[i] = arr[i - 1];\n"
            "    arr[pos] = val;\n"
            "}"
        ),
        time_complexity="O(n)",
        space_complexity="O(1) amortized",
        edge_cases=("pos == 0 or pos == n", "Empty array"),
        common_mistakes=(
            "Shifting left-to-right during insertion and overwriting data",
            "Unsigned underflow on size_t",
        ),
        checkpoints=(
            _q(
                "Random access time in a contiguous array?",
                ("O(1)", "O(log n)", "O(n)", "O(n^2)"),
                0,
                "Address = base + index * element_size.",
            ),
            _q(
                "Worst-case cost to insert at index 0?",
                ("O(1)", "O(log n)", "O(n)", "O(n log n)"),
                2,
                "All n elements must shift right by one slot.",
            ),
        ),
        problems=(
            ProblemSeed(
                "arr-max-min", "Find Min and Max in One Pass", "EASY", "Traversal", "Linear scan"
            ),
            ProblemSeed(
                "arr-remove-dups",
                "Remove Duplicates In-Place",
                "MEDIUM",
                "Write Pointer",
                "Maintain unique prefix",
            ),
            ProblemSeed(
                "arr-next-perm",
                "Next Lexicographical Permutation",
                "HARD",
                "In-Place Pivot",
                "Reverse suffix after pivot",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="arrays-strings-basics",
        title="Strings & Character Manipulation",
        objectives=(
            "Manipulate mutable std::string in-place",
            "Handle ASCII frequency and palindromes",
        ),
        analogy="An array of characters where in-place swaps avoid allocating new strings.",
        explanation="C++ std::string is mutable and contiguous, enabling O(n) reversals, checks, and parsing.",
        visual_steps=(
            {
                "label": "Check left=0, right=4",
                "array": ["r", "a", "d", "a", "r"],
                "active": [0, 4],
            },
            {
                "label": "Check left=1, right=3",
                "array": ["r", "a", "d", "a", "r"],
                "active": [1, 3],
            },
        ),
        walkthrough="Compare symmetric indices from both ends until pointers cross.",
        pseudocode="l <- 0, r <- len(s) - 1\nwhile l < r: if s[l] != s[r] return false; l++; r--",
        cpp_code=(
            "bool isPalindrome(const std::string& s) {\n"
            "    size_t l = 0, r = s.size();\n"
            "    while (l + 1 < r) {\n"
            "        if (s[l++] != s[--r]) return false;\n"
            "    }\n"
            "    return true;\n"
            "}"
        ),
        time_complexity="O(n)",
        space_complexity="O(1)",
        edge_cases=("Empty string", "Single character string", "Case sensitivity"),
        common_mistakes=(
            "Concatenating strings in a loop with s = s + ch (O(n^2))",
            "Ignoring empty string bounds",
        ),
        checkpoints=(
            _q(
                "Why avoid s = s + ch inside a loop?",
                ("Syntax error", "O(n^2) copies", "Uses stack overflow", "Breaks UTF-8"),
                1,
                "Rebuilding a new string each iteration costs O(n^2); use push_back.",
            ),
            _q(
                "Space complexity of in-place string reversal?",
                ("O(n)", "O(log n)", "O(1)", "O(n^2)"),
                2,
                "Swapping opposite indices uses constant extra memory.",
            ),
        ),
        problems=(
            ProblemSeed(
                "str-valid-pal",
                "Valid Palindrome",
                "EASY",
                "Two Pointers",
                "Symmetric character comparison",
            ),
            ProblemSeed(
                "str-group-anagrams",
                "Group Anagrams",
                "MEDIUM",
                "Frequency Key",
                "Canonicalize character counts",
            ),
            ProblemSeed(
                "str-min-window",
                "Minimum Window Substring",
                "HARD",
                "Sliding Window",
                "Track required character deficit",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="binary-search",
        title="Binary Search & Lower/Upper Bound",
        objectives=(
            "Eliminate half the search space each step",
            "Avoid integer overflow and off-by-one loops",
        ),
        analogy="Opening a dictionary in the middle and discarding the half that cannot contain the word.",
        explanation="On any monotonic predicate or sorted array, binary search locates targets or boundaries in O(log n).",
        visual_steps=(
            {
                "label": "low=0, high=5, mid=2 (val 7)",
                "array": [2, 4, 7, 10, 15, 20],
                "active": [2],
            },
            {
                "label": "Target 15 > 7: search [3..5], mid=4",
                "array": [2, 4, 7, 10, 15, 20],
                "active": [4],
            },
        ),
        walkthrough="Compute mid = low + (high - low) / 2 and shrink [low, high] strictly every iteration.",
        pseudocode="while low <= high:\n  mid <- low + (high - low) / 2\n  if arr[mid] == target return mid",
        cpp_code=(
            "int binarySearch(const std::vector<int>& nums, int target) {\n"
            "    int low = 0, high = static_cast<int>(nums.size()) - 1;\n"
            "    while (low <= high) {\n"
            "        int mid = low + (high - low) / 2;\n"
            "        if (nums[mid] == target) return mid;\n"
            "        if (nums[mid] < target) low = mid + 1;\n"
            "        else high = mid - 1;\n"
            "    }\n"
            "    return -1;\n"
            "}"
        ),
        time_complexity="O(log n)",
        space_complexity="O(1)",
        edge_cases=(
            "Empty vector",
            "Target smaller than min or larger than max",
            "Duplicate elements",
        ),
        common_mistakes=(
            "(low + high) / 2 overflow",
            "Infinite loop when high = mid without shrinking",
        ),
        checkpoints=(
            _q(
                "Why write low + (high - low) / 2?",
                (
                    "Faster division",
                    "Prevents signed int overflow",
                    "Handles floats",
                    "Required by C++20",
                ),
                1,
                "low + high can overflow 32-bit int when both exceed 10^9.",
            ),
            _q(
                "Precondition for standard binary search?",
                ("Distinct elements", "Monotonic / sorted order", "Even length", "No negatives"),
                1,
                "Monotonicity guarantees discarding half is safe.",
            ),
        ),
        problems=(
            ProblemSeed(
                "bs-first-last",
                "First and Last Position",
                "EASY",
                "Lower/Upper Bound",
                "Find boundary indices",
            ),
            ProblemSeed(
                "bs-koko-bananas",
                "Minimum Eating Speed",
                "MEDIUM",
                "Binary Search on Answer",
                "Search monotonic feasibility",
            ),
            ProblemSeed(
                "bs-median-two",
                "Median of Two Sorted Arrays",
                "HARD",
                "Partition Binary Search",
                "O(log min(n,m)) partition",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="merge-sort",
        title="Merge Sort & Divide and Conquer",
        objectives=(
            "Split, sort recursively, and merge in linear time",
            "Guarantee O(n log n) worst-case stability",
        ),
        analogy="Sorting two pre-sorted decks of cards by always picking the smaller top card.",
        explanation="Merge sort divides the array in halves, sorts each half, and stably merges them in O(n).",
        visual_steps=(
            {
                "label": "Split [8, 3, 5, 1] -> [8, 3] | [5, 1]",
                "array": [8, 3, 5, 1],
                "active": [0, 1],
            },
            {
                "label": "Sort halves -> [3, 8] | [1, 5]",
                "array": [3, 8, 1, 5],
                "active": [0, 1, 2, 3],
            },
            {"label": "Merge -> [1, 3, 5, 8]", "array": [1, 3, 5, 8], "active": [0, 1, 2, 3]},
        ),
        walkthrough="Base case len <= 1; recursively sort [l..m] and [m+1..r]; merge with <= for stability.",
        pseudocode="if l >= r return\nm <- (l + r) / 2\nmergeSort(l, m); mergeSort(m+1, r); merge(l, m, r)",
        cpp_code=(
            "void mergeRange(std::vector<int>& a, int l, int m, int r) {\n"
            "    std::vector<int> tmp;\n"
            "    int i = l, j = m + 1;\n"
            "    while (i <= m && j <= r) tmp.push_back(a[i] <= a[j] ? a[i++] : a[j++]);\n"
            "    while (i <= m) tmp.push_back(a[i++]);\n"
            "    while (j <= r) tmp.push_back(a[j++]);\n"
            "    for (size_t k = 0; k < tmp.size(); ++k) a[l + k] = tmp[k];\n"
            "}"
        ),
        time_complexity="O(n log n)",
        space_complexity="O(n)",
        edge_cases=("Already sorted or reverse sorted", "Duplicate keys"),
        common_mistakes=(
            "Using < instead of <= during merge (breaks stability)",
            "Allocating O(n) vectors per call without reuse",
        ),
        checkpoints=(
            _q(
                "Worst-case time complexity of Merge Sort?",
                ("O(n)", "O(n log n)", "O(n^2)", "O(log n)"),
                1,
                "Recursion depth is log n with O(n) merge work per level.",
            ),
            _q(
                "Is Merge Sort stable?",
                ("Yes, with <=", "No", "Only for distinct keys", "Only iterative"),
                0,
                "Taking left element on equality preserves relative order.",
            ),
        ),
        problems=(
            ProblemSeed(
                "ms-merge-sorted",
                "Merge Two Sorted Arrays",
                "EASY",
                "Two-Way Merge",
                "Linear merge step",
            ),
            ProblemSeed(
                "ms-count-inversions",
                "Count Array Inversions",
                "MEDIUM",
                "Divide & Conquer",
                "Count cross-half inversions",
            ),
            ProblemSeed(
                "ms-reverse-pairs",
                "Reverse Pairs",
                "HARD",
                "Modified Merge Sort",
                "Two-pointer count before merge",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="hash-tables-maps-sets",
        title="Hashing: Hash Maps & Hash Sets",
        objectives=(
            "Achieve O(1) average lookup/insert",
            "Understand collisions and worst-case bounds",
        ),
        analogy="Filing folders into labeled drawers by a hash formula so lookup skips scanning.",
        explanation="Hash tables map keys via a hash function to buckets, trading O(n) space for O(1) average lookups.",
        visual_steps=(
            {"label": "Insert key 2 -> index 0", "array": ["2:0", "7:1", "11:2"], "active": [0]},
            {
                "label": "Query complement 9 - 7 = 2 -> hit",
                "array": ["2:0", "7:1", "11:2"],
                "active": [0, 1],
            },
        ),
        walkthrough="Store seen values or frequencies in unordered_map / unordered_set and query complements in O(1).",
        pseudocode="seen <- empty map\nfor i, x in arr: if (target - x) in seen return [seen[target-x], i]; seen[x] <- i",
        cpp_code=(
            "std::vector<int> twoSum(const std::vector<int>& nums, int target) {\n"
            "    std::unordered_map<int, int> seen;\n"
            "    for (int i = 0; i < static_cast<int>(nums.size()); ++i) {\n"
            "        auto it = seen.find(target - nums[i]);\n"
            "        if (it != seen.end()) return {it->second, i};\n"
            "        seen[nums[i]] = i;\n"
            "    }\n"
            "    return {};\n"
            "}"
        ),
        time_complexity="O(n) average",
        space_complexity="O(n)",
        edge_cases=("Duplicate keys", "Hash collisions in adversarial inputs"),
        common_mistakes=(
            "Inserting all elements first and pairing an index with itself",
            "Using unordered_map when ordered keys are needed",
        ),
        checkpoints=(
            _q(
                "Average lookup time in unordered_map?",
                ("O(1)", "O(log n)", "O(n)", "O(n log n)"),
                0,
                "Hash indexing gives expected constant-time bucket access.",
            ),
            _q(
                "Why check seen before inserting current element in Two Sum?",
                (
                    "Saves memory",
                    "Prevents pairing element with itself",
                    "Avoids sorting",
                    "Faster hash",
                ),
                1,
                "Ensures two distinct indices are returned.",
            ),
        ),
        problems=(
            ProblemSeed(
                "hs-two-sum", "Two Sum", "EASY", "Complement Lookup", "Single-pass hash map"
            ),
            ProblemSeed(
                "hs-subarray-sum-k",
                "Subarray Sum Equals K",
                "MEDIUM",
                "Prefix + Hash Map",
                "Count matching prefix differences",
            ),
            ProblemSeed(
                "hs-longest-consec",
                "Longest Consecutive Sequence",
                "HARD",
                "Hash Set Start",
                "Only expand from sequence starts",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="two-pointers",
        title="Two Pointers",
        objectives=(
            "Reduce O(n^2) pair scans to O(n)",
            "Apply opposite-ends and same-direction pointers",
        ),
        analogy="Two people walking toward each other from opposite ends of a sorted row.",
        explanation="Two pointers maintain a monotonic invariant across indices so each pointer moves at most n times.",
        visual_steps=(
            {
                "label": "l=0 (1), r=4 (11): sum=12 > 9 -> r--",
                "array": [1, 3, 4, 8, 11],
                "active": [0, 4],
            },
            {
                "label": "l=0 (1), r=3 (8): sum=9 == target",
                "array": [1, 3, 4, 8, 11],
                "active": [0, 3],
            },
        ),
        walkthrough="On sorted input, increment left when sum < target and decrement right when sum > target.",
        pseudocode="l <- 0, r <- n - 1\nwhile l < r: adjust l or r based on comparison",
        cpp_code=(
            "bool hasPairSum(const std::vector<int>& sorted, int target) {\n"
            "    int l = 0, r = static_cast<int>(sorted.size()) - 1;\n"
            "    while (l < r) {\n"
            "        int s = sorted[l] + sorted[r];\n"
            "        if (s == target) return true;\n"
            "        if (s < target) ++l;\n"
            "        else --r;\n"
            "    }\n"
            "    return false;\n"
            "}"
        ),
        time_complexity="O(n)",
        space_complexity="O(1)",
        edge_cases=("Array size < 2", "Negative numbers in sorted array"),
        common_mistakes=("Applying two-pointer sum without sorting first", "Allowing l == r"),
        checkpoints=(
            _q(
                "Why does two pointers achieve O(n) time?",
                (
                    "Binary search inside",
                    "Each pointer moves monotonically at most n steps",
                    "Uses hash map",
                    "Skips odd indices",
                ),
                1,
                "Total pointer movements are bounded by n.",
            ),
            _q(
                "Auxiliary space of opposite-end two pointers?",
                ("O(1)", "O(log n)", "O(n)", "O(n^2)"),
                0,
                "Only two index variables are maintained.",
            ),
        ),
        problems=(
            ProblemSeed(
                "tp-move-zeroes",
                "Move Zeroes",
                "EASY",
                "Read/Write Pointers",
                "Compact non-zero prefix",
            ),
            ProblemSeed(
                "tp-three-sum",
                "3Sum",
                "MEDIUM",
                "Sort + Two Pointers",
                "Fix one element, two-pointer pair",
            ),
            ProblemSeed(
                "tp-trap-rain",
                "Trapping Rain Water",
                "HARD",
                "Opposite Pointers",
                "Track prefix/suffix max heights",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="sliding-window",
        title="Sliding Window",
        objectives=(
            "Solve fixed and variable contiguous subarray problems in O(n)",
            "Maintain window invariants",
        ),
        analogy="A camera frame sliding across a strip of film, adding the entering frame and dropping the leaving one.",
        explanation="Sliding window avoids recomputing overlapping subarrays by updating window state incrementally.",
        visual_steps=(
            {"label": "Window [0..2]: sum = 9", "array": [2, 5, 2, 8, 1], "active": [0, 1, 2]},
            {"label": "Slide to [1..3]: +8 -2 = 15", "array": [2, 5, 2, 8, 1], "active": [1, 2, 3]},
        ),
        walkthrough="Expand right pointer to add elements; shrink left pointer while window violates constraint.",
        pseudocode="for right <- 0 to n - 1:\n  add arr[right]\n  while invalid: remove arr[left]; left++",
        cpp_code=(
            "int maxWindowSum(const std::vector<int>& nums, int k) {\n"
            "    if (k <= 0 || static_cast<int>(nums.size()) < k) return 0;\n"
            "    int sum = 0, best = 0;\n"
            "    for (int i = 0; i < k; ++i) sum += nums[i];\n"
            "    best = sum;\n"
            "    for (int r = k; r < static_cast<int>(nums.size()); ++r) {\n"
            "        sum += nums[r] - nums[r - k];\n"
            "        if (sum > best) best = sum;\n"
            "    }\n"
            "    return best;\n"
            "}"
        ),
        time_complexity="O(n)",
        space_complexity="O(1)",
        edge_cases=("k > nums.size()", "Negative numbers in variable-window sum problems"),
        common_mistakes=(
            "Using variable sliding window on arrays with negative numbers for sum targets",
            "Forgetting to update answer after shrinking",
        ),
        checkpoints=(
            _q(
                "When does variable sliding window fail for target sum?",
                ("Large arrays", "Negative numbers break monotonicity", "Sorted arrays", "Even k"),
                1,
                "Adding/removing negatives can both increase and decrease sum.",
            ),
            _q(
                "Time complexity of variable window where left & right only advance?",
                ("O(n^2)", "O(n log n)", "O(n)", "O(k)"),
                2,
                "Each element enters and leaves the window at most once.",
            ),
        ),
        problems=(
            ProblemSeed(
                "sw-max-avg",
                "Maximum Average Subarray I",
                "EASY",
                "Fixed Window",
                "Maintain size-k sum",
            ),
            ProblemSeed(
                "sw-longest-unique",
                "Longest Substring Without Repeating",
                "MEDIUM",
                "Variable Window",
                "Shrink left on duplicate",
            ),
            ProblemSeed(
                "sw-max-k-distinct",
                "Subarrays with K Different Integers",
                "HARD",
                "At-Most-K Trick",
                "atMost(K) - atMost(K-1)",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="singly-linked-lists",
        title="Singly Linked Lists",
        objectives=(
            "Traverse and mutate pointer-linked nodes safely",
            "Avoid dangling pointers and memory leaks",
        ),
        analogy="A scavenger hunt where each clue points only to the next location.",
        explanation="Linked lists store nodes non-contiguously with next pointers, giving O(1) head insert/delete and O(n) search.",
        visual_steps=(
            {"label": "Head -> 10 -> 20 -> 30", "array": [10, 20, 30], "active": [0]},
            {
                "label": "Insert 5 at head -> 5 -> 10 -> 20 -> 30",
                "array": [5, 10, 20, 30],
                "active": [0],
            },
        ),
        walkthrough="Use a dummy sentinel node when head itself may change.",
        pseudocode="node <- new Node(val)\nnode.next <- head\nhead <- node",
        cpp_code=(
            "struct ListNode { int val; ListNode* next; };\n"
            "ListNode* reverseList(ListNode* head) {\n"
            "    ListNode* prev = nullptr;\n"
            "    while (head) {\n"
            "        ListNode* nxt = head->next;\n"
            "        head->next = prev;\n"
            "        prev = head;\n"
            "        head = nxt;\n"
            "    }\n"
            "    return prev;\n"
            "}"
        ),
        time_complexity="O(n)",
        space_complexity="O(1)",
        edge_cases=("Empty list (nullptr)", "Single-node list"),
        common_mistakes=(
            "Dereferencing nullptr before checking",
            "Losing rest of list by overwriting head->next before saving nxt",
        ),
        checkpoints=(
            _q(
                "Time to insert at the head of a singly linked list?",
                ("O(1)", "O(log n)", "O(n)", "O(n^2)"),
                0,
                "Only one pointer reassignment is needed.",
            ),
            _q(
                "Why use a dummy sentinel node?",
                (
                    "Reduces space",
                    "Simplifies head edge cases",
                    "Enables O(1) indexing",
                    "Prevents cycles",
                ),
                1,
                "Removes special-case branching when head is modified.",
            ),
        ),
        problems=(
            ProblemSeed(
                "ll-reverse",
                "Reverse Linked List",
                "EASY",
                "3-Pointer Reversal",
                "Flip next pointers iteratively",
            ),
            ProblemSeed(
                "ll-remove-nth",
                "Remove Nth Node From End",
                "MEDIUM",
                "Gap Pointers",
                "Advance fast by n steps",
            ),
            ProblemSeed(
                "ll-merge-k",
                "Merge K Sorted Lists",
                "HARD",
                "Min-Heap / D&C",
                "Merge heads via priority queue",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="stack-operations",
        title="Stacks & LIFO Applications",
        objectives=(
            "Use LIFO ordering for matching, undo, and monotonic queries",
            "Implement push/pop/top in O(1)",
        ),
        analogy="A stack of plates: the last plate placed on top is the first one removed.",
        explanation="Stacks enforce Last-In-First-Out access, ideal for nested structures and expression parsing.",
        visual_steps=(
            {"label": "Push '(' -> stack: ['(']", "array": ["("], "active": [0]},
            {"label": "See ')' -> match & pop '('", "array": [], "active": []},
        ),
        walkthrough="Push opening tokens onto stack; on closing token verify non-empty stack and matching top.",
        pseudocode="for ch in s: if open push(ch); else if empty or !match(top, ch) return false; pop",
        cpp_code=(
            "bool isValidParens(const std::string& s) {\n"
            "    std::stack<char> st;\n"
            "    for (char c : s) {\n"
            "        if (c == '(' || c == '[' || c == '{') st.push(c);\n"
            "        else {\n"
            "            if (st.empty()) return false;\n"
            "            char top = st.top(); st.pop();\n"
            "            if ((c == ')' && top != '(') || (c == ']' && top != '[') || (c == '}' && top != '{')) return false;\n"
            "        }\n"
            "    }\n"
            "    return st.empty();\n"
            "}"
        ),
        time_complexity="O(n)",
        space_complexity="O(n)",
        edge_cases=("Empty string", "Unclosed opening brackets left at end"),
        common_mistakes=(
            "Calling st.top() or st.pop() on an empty stack",
            "Forgetting final st.empty() check",
        ),
        checkpoints=(
            _q(
                "What happens if you call st.top() on an empty std::stack?",
                ("Returns 0", "Undefined behavior", "Throws std::out_of_range", "Returns -1"),
                1,
                "Always check !st.empty() before top() or pop().",
            ),
            _q(
                "Order property of a stack?",
                ("FIFO", "LIFO", "Sorted", "Random"),
                1,
                "Last-In, First-Out.",
            ),
        ),
        problems=(
            ProblemSeed(
                "st-valid-parens",
                "Valid Parentheses",
                "EASY",
                "Bracket Matching",
                "LIFO nesting check",
            ),
            ProblemSeed(
                "st-daily-temps",
                "Daily Temperatures",
                "MEDIUM",
                "Monotonic Stack",
                "Maintain decreasing index stack",
            ),
            ProblemSeed(
                "st-largest-rect",
                "Largest Rectangle in Histogram",
                "HARD",
                "Monotonic Stack",
                "Compute span on pop",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="queue-circular-deque",
        title="Queues, Circular Queues & Deques",
        objectives=(
            "Use FIFO queues for level-order processing",
            "Wrap circular buffer indices with modulo",
        ),
        analogy="A ticket counter line where the first person in line is served first.",
        explanation="Queues provide O(1) push-back and pop-front; circular buffers avoid shifting arrays.",
        visual_steps=(
            {
                "label": "Enqueue 10, 20 -> front=0, rear=1",
                "array": [10, 20, "_", "_"],
                "active": [0, 1],
            },
            {"label": "Dequeue 10 -> front=1", "array": ["_", 20, "_", "_"], "active": [1]},
        ),
        walkthrough="Advance front = (front + 1) % cap and rear = (rear + 1) % cap while tracking size.",
        pseudocode="push(x): rear <- (rear + 1) % cap; buf[rear] <- x; size++",
        cpp_code=(
            "class CircularQueue {\n"
            "    std::vector<int> buf; int head = 0, count = 0;\n"
            "public:\n"
            "    explicit CircularQueue(int k) : buf(k) {}\n"
            "    bool push(int v) {\n"
            "        if (count == static_cast<int>(buf.size())) return false;\n"
            "        buf[(head + count) % buf.size()] = v; ++count; return true;\n"
            "    }\n"
            "    bool pop() {\n"
            "        if (count == 0) return false;\n"
            "        head = (head + 1) % buf.size(); --count; return true;\n"
            "    }\n"
            "};"
        ),
        time_complexity="O(1) per operation",
        space_complexity="O(k)",
        edge_cases=("Full queue vs empty queue", "Capacity k = 1"),
        common_mistakes=(
            "Popping from vector front with erase() (O(n))",
            "Ambiguous full vs empty without count",
        ),
        checkpoints=(
            _q(
                "Why use a circular array instead of std::vector::erase(begin())?",
                ("Simpler syntax", "Avoids O(n) shift on pop", "Uses less RAM", "Allows sorting"),
                1,
                "Circular wrap keeps dequeue O(1).",
            ),
            _q(
                "Which traversal relies on a FIFO queue?",
                ("DFS", "BFS", "Quicksort", "Inorder"),
                1,
                "Breadth-First Search explores nodes level by level using a queue.",
            ),
        ),
        problems=(
            ProblemSeed(
                "q-impl-stack",
                "Implement Queue using Stacks",
                "EASY",
                "Amortized FIFO",
                "Lazy transfer between two stacks",
            ),
            ProblemSeed(
                "q-rotting-oranges",
                "Rotting Oranges",
                "MEDIUM",
                "Multi-Source BFS",
                "Seed queue with all initial sources",
            ),
            ProblemSeed(
                "q-sliding-max",
                "Sliding Window Maximum",
                "HARD",
                "Monotonic Deque",
                "Evict out-of-window and smaller back",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="recursion-fundamentals",
        title="Recursion Fundamentals & Call Stack",
        objectives=(
            "Define base cases and recursive transitions",
            "Account for call-stack space complexity",
        ),
        analogy="Russian nesting dolls: opening each doll reveals a smaller one until the smallest base doll.",
        explanation="Recursion solves a problem by reducing it to smaller self-similar subproblems on the call stack.",
        visual_steps=(
            {
                "label": "fact(3) -> waits on fact(2)",
                "array": ["fact(3)", "fact(2)", "fact(1)"],
                "active": [0],
            },
            {
                "label": "fact(1)=1 -> unwinds 2*1=2 -> 3*2=6",
                "array": ["fact(3)=6", "fact(2)=2", "fact(1)=1"],
                "active": [0, 1, 2],
            },
        ),
        walkthrough="Always verify a reachable base case and strict progress toward it.",
        pseudocode="fn f(n): if n <= 1 return 1; return n * f(n - 1)",
        cpp_code=(
            "long long factorial(int n) {\n"
            "    if (n <= 1) return 1;\n"
            "    return static_cast<long long>(n) * factorial(n - 1);\n"
            "}"
        ),
        time_complexity="O(n)",
        space_complexity="O(n) stack",
        edge_cases=("n = 0", "Deep recursion causing stack overflow (> ~10^5 frames)"),
        common_mistakes=(
            "Missing base case causing stack overflow",
            "Redundant exponential recomputation",
        ),
        checkpoints=(
            _q(
                "What happens without a reachable base case?",
                ("Returns 0", "Stack overflow / infinite recursion", "Compiler error", "O(1) exit"),
                1,
                "Frames accumulate until stack memory is exhausted.",
            ),
            _q(
                "Space complexity of factorial(n) recursion?",
                ("O(1)", "O(log n)", "O(n)", "O(n^2)"),
                2,
                "n active stack frames exist simultaneously.",
            ),
        ),
        problems=(
            ProblemSeed(
                "rec-pow",
                "Fast Power x^n",
                "EASY",
                "Binary Exponentiation",
                "Halve exponent each step",
            ),
            ProblemSeed(
                "rec-generate-parens",
                "Generate Parentheses",
                "MEDIUM",
                "Constrained Recursion",
                "Track open and close counts",
            ),
            ProblemSeed(
                "rec-kth-symbol",
                "K-th Symbol in Grammar",
                "HARD",
                "Recursive Symmetry",
                "Map index to parent half",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="subsets-subsequences",
        title="Backtracking: Subsets & State Undo",
        objectives=(
            "Explore decision trees with choose-explore-unchoose",
            "Prune invalid branches early",
        ),
        analogy="Trying paths in a maze and leaving breadcrumbs so you can step back and try another turn.",
        explanation="Backtracking builds candidate solutions incrementally and undoes choices upon returning.",
        visual_steps=(
            {"label": "Choose 1 -> path [1]", "array": [1, 2], "active": [0]},
            {"label": "Explore [1, 2], then pop 2 -> [1]", "array": [1, 2], "active": [0, 1]},
        ),
        walkthrough="At index i, either include nums[i] and recurse, then pop_back, or skip nums[i].",
        pseudocode="dfs(i, path): if i == n: emit(path); return\npath.push(a[i]); dfs(i+1, path); path.pop(); dfs(i+1, path)",
        cpp_code=(
            "void subsetsDfs(const std::vector<int>& nums, size_t idx,\n"
            "                std::vector<int>& path, std::vector<std::vector<int>>& out) {\n"
            "    if (idx == nums.size()) { out.push_back(path); return; }\n"
            "    path.push_back(nums[idx]);\n"
            "    subsetsDfs(nums, idx + 1, path, out);\n"
            "    path.pop_back();\n"
            "    subsetsDfs(nums, idx + 1, path, out);\n"
            "}"
        ),
        time_complexity="O(n * 2^n)",
        space_complexity="O(n) recursion",
        edge_cases=("Empty input array", "Duplicate elements requiring sort + skip"),
        common_mistakes=(
            "Forgetting path.pop_back() after recursive call",
            "Copying path unnecessarily",
        ),
        checkpoints=(
            _q(
                "How many subsets does a set of size n have?",
                ("n", "n^2", "2^n", "n!"),
                2,
                "Each element has 2 choices: include or exclude.",
            ),
            _q(
                "Why call path.pop_back() after dfs()?",
                ("Free heap", "Restore state for sibling branch", "Sort output", "Prevent cycles"),
                1,
                "Backtracking requires undoing the current choice.",
            ),
        ),
        problems=(
            ProblemSeed("bt-subsets", "Subsets", "EASY", "Include/Exclude", "Generate power set"),
            ProblemSeed(
                "bt-comb-sum",
                "Combination Sum",
                "MEDIUM",
                "Backtracking + Pruning",
                "Reuse index while target > 0",
            ),
            ProblemSeed(
                "bt-n-queens",
                "N-Queens",
                "HARD",
                "Constraint Backtracking",
                "Track occupied columns and diagonals",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="binary-tree-traversals",
        title="Binary Tree Traversals (DFS & BFS)",
        objectives=(
            "Implement Preorder, Inorder, Postorder, and Level-Order",
            "Choose DFS vs BFS by problem",
        ),
        analogy="Exploring a family tree either branch-by-branch (DFS) or generation-by-generation (BFS).",
        explanation="Tree traversals visit every node once in O(n) time; DFS uses a stack/recursion, BFS uses a queue.",
        visual_steps=(
            {"label": "Level 0: visit root 1", "array": [1, 2, 3], "active": [0]},
            {"label": "Level 1: visit 2, 3", "array": [1, 2, 3], "active": [1, 2]},
        ),
        walkthrough="Inorder visits Left -> Node -> Right; Level-order pops queue size per level.",
        pseudocode="inorder(node): if !node return; inorder(node.left); visit(node); inorder(node.right)",
        cpp_code=(
            "struct TreeNode { int val; TreeNode* left; TreeNode* right; };\n"
            "void inorder(TreeNode* root, std::vector<int>& out) {\n"
            "    if (!root) return;\n"
            "    inorder(root->left, out);\n"
            "    out.push_back(root->val);\n"
            "    inorder(root->right, out);\n"
            "}"
        ),
        time_complexity="O(n)",
        space_complexity="O(h) DFS / O(w) BFS",
        edge_cases=("Empty tree (nullptr)", "Skewed tree of height n"),
        common_mistakes=(
            "Assuming tree height is always O(log n)",
            "Not snapshotting queue.size() per BFS level",
        ),
        checkpoints=(
            _q(
                "Which traversal of a BST yields sorted order?",
                ("Preorder", "Inorder", "Postorder", "Level-order"),
                1,
                "Left < Root < Right matches Inorder.",
            ),
            _q(
                "Worst-case height h of an unbalanced binary tree?",
                ("O(1)", "O(log n)", "O(n)", "O(n log n)"),
                2,
                "A skewed chain has height n.",
            ),
        ),
        problems=(
            ProblemSeed(
                "tr-max-depth",
                "Maximum Depth of Binary Tree",
                "EASY",
                "Postorder DFS",
                "1 + max(left, right)",
            ),
            ProblemSeed(
                "tr-level-order",
                "Binary Tree Level Order",
                "MEDIUM",
                "BFS Queue",
                "Group nodes by level size",
            ),
            ProblemSeed(
                "tr-serialize",
                "Serialize and Deserialize Tree",
                "HARD",
                "Preorder + Null Markers",
                "Reconstruct exact structure",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="heaps-priority-queues",
        title="Heaps & Priority Queues",
        objectives=(
            "Maintain min/max extremes in O(log n)",
            "Solve Top-K problems without full O(n log n) sort",
        ),
        analogy="An emergency triage desk where the highest-priority patient is always treated next.",
        explanation="A binary heap is a complete binary tree stored in an array supporting O(log n) push/pop and O(1) top.",
        visual_steps=(
            {"label": "Push 5, 2, 8 into min-heap -> top is 2", "array": [2, 5, 8], "active": [0]},
            {"label": "Pop 2 -> heapify down -> top is 5", "array": [5, 8], "active": [0]},
        ),
        walkthrough="To find K largest elements, maintain a min-heap of size K and pop whenever size > K.",
        pseudocode="for x in nums: minHeap.push(x); if minHeap.size() > k: minHeap.pop()",
        cpp_code=(
            "int kthLargest(const std::vector<int>& nums, int k) {\n"
            "    std::priority_queue<int, std::vector<int>, std::greater<int>> pq;\n"
            "    for (int x : nums) {\n"
            "        pq.push(x);\n"
            "        if (static_cast<int>(pq.size()) > k) pq.pop();\n"
            "    }\n"
            "    return pq.top();\n"
            "}"
        ),
        time_complexity="O(n log k)",
        space_complexity="O(k)",
        edge_cases=("k == 1 or k == n", "Duplicate elements"),
        common_mistakes=(
            "Using a max-heap of size n instead of min-heap of size k",
            "Forgetting std::priority_queue defaults to max-heap",
        ),
        checkpoints=(
            _q(
                "Default ordering of C++ std::priority_queue<int>?",
                ("Min-heap", "Max-heap", "FIFO", "Sorted array"),
                1,
                "std::less<int> puts the largest element at top().",
            ),
            _q(
                "Time complexity of Top-K using size-K heap?",
                ("O(n)", "O(n log k)", "O(k log n)", "O(n^2)"),
                1,
                "Each of n elements incurs at most O(log k) heap work.",
            ),
        ),
        problems=(
            ProblemSeed(
                "hp-last-stone",
                "Last Stone Weight",
                "EASY",
                "Max-Heap Simulation",
                "Pop two largest and push diff",
            ),
            ProblemSeed(
                "hp-k-closest",
                "K Closest Points to Origin",
                "MEDIUM",
                "Size-K Max-Heap",
                "Evict farthest point",
            ),
            ProblemSeed(
                "hp-median-stream",
                "Find Median from Data Stream",
                "HARD",
                "Two Heaps",
                "Balance max-heap lower & min-heap upper",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="graph-fundamentals",
        title="Graph Representations: Adjacency List & Matrix",
        objectives=(
            "Model directed/undirected graphs",
            "Compare O(V+E) list vs O(V^2) matrix tradeoffs",
        ),
        analogy="A flight map where cities are vertices and direct routes are edges.",
        explanation="Adjacency lists store only existing edges in O(V + E) space, ideal for sparse real-world graphs.",
        visual_steps=(
            {
                "label": "Edge (0, 1): add 1 to adj[0] and 0 to adj[1]",
                "array": ["0:[1]", "1:[0]"],
                "active": [0, 1],
            },
        ),
        walkthrough="Initialize vector<vector<int>> adj(n) and append neighbors for each edge.",
        pseudocode="for (u, v) in edges: adj[u].push(v); if undirected: adj[v].push(u)",
        cpp_code=(
            "std::vector<std::vector<int>> buildAdjList(int n, const std::vector<std::pair<int, int>>& edges) {\n"
            "    std::vector<std::vector<int>> adj(n);\n"
            "    for (auto [u, v] : edges) {\n"
            "        adj[u].push_back(v);\n"
            "        adj[v].push_back(u);\n"
            "    }\n"
            "    return adj;\n"
            "}"
        ),
        time_complexity="O(V + E)",
        space_complexity="O(V + E)",
        edge_cases=(
            "Disconnected vertices",
            "Self-loops or parallel edges",
            "1-indexed vs 0-indexed input",
        ),
        common_mistakes=(
            "Using O(V^2) matrix for V = 10^5 (memory limit exceeded)",
            "Adding only one direction for undirected graphs",
        ),
        checkpoints=(
            _q(
                "Space complexity of an adjacency list?",
                ("O(V^2)", "O(V + E)", "O(E log V)", "O(1)"),
                1,
                "Stores V lists containing 2E entries total.",
            ),
            _q(
                "When is an adjacency matrix preferred?",
                ("Sparse graphs", "Dense graphs needing O(1) edge check", "Trees", "DAGs"),
                1,
                "Matrix lookup adj[u][v] is O(1) at O(V^2) space.",
            ),
        ),
        problems=(
            ProblemSeed(
                "gr-town-judge",
                "Find the Town Judge",
                "EASY",
                "In/Out Degree",
                "Track net degree = n - 1",
            ),
            ProblemSeed(
                "gr-clone-graph",
                "Clone Graph",
                "MEDIUM",
                "Graph Map Traversal",
                "Map old node -> cloned node",
            ),
            ProblemSeed(
                "gr-alien-dict",
                "Alien Dictionary",
                "HARD",
                "DAG + Topological Sort",
                "Extract character ordering edges",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="bfs-dfs",
        title="Breadth First Search & Depth First Search",
        objectives=(
            "Traverse graphs safely with visited tracking",
            "Use BFS for unweighted shortest paths and DFS for connectivity",
        ),
        analogy="BFS ripples outward like a stone dropped in water; DFS follows one corridor until a dead end.",
        explanation="Both BFS and DFS visit every reachable vertex and edge once in O(V + E) when guarded by visited[].",
        visual_steps=(
            {
                "label": "BFS from 0 -> enqueue neighbors [1, 2]",
                "array": [0, 1, 2, 3],
                "active": [0],
            },
            {"label": "Pop 1 -> discover 3 at distance 2", "array": [0, 1, 2, 3], "active": [1, 3]},
        ),
        walkthrough="Mark visited BEFORE pushing to the BFS queue so nodes are never enqueued multiple times.",
        pseudocode="vis[src] <- true; q.push(src)\nwhile !q.empty(): u <- q.pop(); for v in adj[u]: if !vis[v]: vis[v] <- true; q.push(v)",
        cpp_code=(
            "std::vector<int> bfsDistances(int n, const std::vector<std::vector<int>>& adj, int src) {\n"
            "    std::vector<int> dist(n, -1);\n"
            "    std::queue<int> q;\n"
            "    dist[src] = 0; q.push(src);\n"
            "    while (!q.empty()) {\n"
            "        int u = q.front(); q.pop();\n"
            "        for (int v : adj[u]) {\n"
            "            if (dist[v] == -1) { dist[v] = dist[u] + 1; q.push(v); }\n"
            "        }\n"
            "    }\n"
            "    return dist;\n"
            "}"
        ),
        time_complexity="O(V + E)",
        space_complexity="O(V)",
        edge_cases=("Unreachable nodes (dist == -1)", "Cycles in undirected/directed graphs"),
        common_mistakes=(
            "Marking visited on pop instead of push (causes duplicate queue entries)",
            "Forgetting visited[] in cyclic graphs",
        ),
        checkpoints=(
            _q(
                "Why mark visited when pushing to BFS queue?",
                (
                    "Faster pop",
                    "Prevents exponential duplicate enqueues",
                    "Saves edges",
                    "Required for DFS",
                ),
                1,
                "Multiple neighbors can reach the same unvisited node before it pops.",
            ),
            _q(
                "Does BFS find shortest paths in weighted graphs?",
                ("Yes", "Only when all edge weights are equal", "Only on trees", "Never"),
                1,
                "Use Dijkstra for non-negative varying weights.",
            ),
        ),
        problems=(
            ProblemSeed(
                "bd-flood-fill",
                "Flood Fill",
                "EASY",
                "Grid DFS/BFS",
                "4-directional connected region",
            ),
            ProblemSeed(
                "bd-num-islands",
                "Number of Islands",
                "MEDIUM",
                "Connected Components",
                "Count DFS/BFS launches",
            ),
            ProblemSeed(
                "bd-word-ladder",
                "Word Ladder",
                "HARD",
                "Unweighted Shortest Path",
                "BFS over 1-char mutations",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="greedy-fundamentals",
        title="Greedy Fundamentals & Activity Selection",
        objectives=(
            "Identify greedy choice property",
            "Sort intervals by end time to maximize non-overlapping picks",
        ),
        analogy="Booking as many meetings as possible in one room by always picking the meeting that ends earliest.",
        explanation="Greedy algorithms make locally optimal choices that can be proven globally optimal via exchange arguments.",
        visual_steps=(
            {
                "label": "Sort by end: [1,3], [2,5], [4,7]",
                "array": ["[1,3]", "[2,5]", "[4,7]"],
                "active": [0],
            },
            {
                "label": "Pick [1,3]; skip [2,5]; pick [4,7]",
                "array": ["[1,3]", "[4,7]"],
                "active": [0, 1],
            },
        ),
        walkthrough="Sort intervals by end time ascending; pick each interval whose start >= lastEnd.",
        pseudocode="sort by end asc\ncount <- 0, lastEnd <- -inf\nfor (s, e) in intervals: if s >= lastEnd: count++; lastEnd <- e",
        cpp_code=(
            "int maxActivities(std::vector<std::pair<int, int>>& intervals) {\n"
            "    std::sort(intervals.begin(), intervals.end(),\n"
            "              [](auto& a, auto& b) { return a.second < b.second; });\n"
            "    int count = 0, lastEnd = INT_MIN;\n"
            "    for (auto [s, e] : intervals) {\n"
            "        if (s >= lastEnd) { ++count; lastEnd = e; }\n"
            "    }\n"
            "    return count;\n"
            "}"
        ),
        time_complexity="O(n log n)",
        space_complexity="O(1) extra",
        edge_cases=("Empty interval list", "Touching endpoints [1,3] and [3,5]"),
        common_mistakes=(
            "Sorting by start time or duration instead of end time",
            "Using greedy when DP is required (e.g. 0/1 Knapsack)",
        ),
        checkpoints=(
            _q(
                "Which sort order solves Activity Selection?",
                ("Start time", "Duration", "End time ascending", "Value descending"),
                2,
                "Ending earliest leaves maximum remaining time.",
            ),
            _q(
                "Does greedy solve 0/1 Knapsack?",
                ("Yes", "No, requires DP", "Only for small W", "Always"),
                1,
                "Fractional knapsack is greedy; 0/1 knapsack requires DP.",
            ),
        ),
        problems=(
            ProblemSeed(
                "gd-assign-cookies",
                "Assign Cookies",
                "EASY",
                "Two-Pointer Greedy",
                "Match smallest sufficient cookie",
            ),
            ProblemSeed(
                "gd-jump-game",
                "Jump Game",
                "MEDIUM",
                "Reachability Horizon",
                "Track furthest reachable index",
            ),
            ProblemSeed(
                "gd-candy",
                "Candy Distribution",
                "HARD",
                "Two-Pass Greedy",
                "Left-to-right and right-to-left slopes",
            ),
        ),
    ),
    LessonSeed(
        topic_slug="dp-fundamentals",
        title="DP Fundamentals: Memoization & Tabulation",
        objectives=(
            "Identify overlapping subproblems and optimal substructure",
            "Convert top-down memoization to bottom-up tabulation",
        ),
        analogy="Writing answers to sub-questions on sticky notes so you never solve the same sub-question twice.",
        explanation="Dynamic programming caches subproblem results to reduce exponential recursion to polynomial time.",
        visual_steps=(
            {"label": "Base: dp[0]=1, dp[1]=1", "array": [1, 1, "?", "?"], "active": [0, 1]},
            {"label": "Transition: dp[2]=2, dp[3]=3", "array": [1, 1, 2, 3], "active": [2, 3]},
        ),
        walkthrough="Define state dp[i], base cases dp[0..1], and transition dp[i] = dp[i-1] + dp[i-2].",
        pseudocode="dp[0] <- 1, dp[1] <- 1\nfor i <- 2 to n: dp[i] <- dp[i-1] + dp[i-2]",
        cpp_code=(
            "int climbStairs(int n) {\n"
            "    if (n <= 1) return 1;\n"
            "    int prev2 = 1, prev1 = 1;\n"
            "    for (int i = 2; i <= n; ++i) {\n"
            "        int cur = prev1 + prev2;\n"
            "        prev2 = prev1;\n"
            "        prev1 = cur;\n"
            "    }\n"
            "    return prev1;\n"
            "}"
        ),
        time_complexity="O(n)",
        space_complexity="O(1) space-optimized",
        edge_cases=("n = 0 or n = 1", "Large n overflowing 32-bit int"),
        common_mistakes=(
            "Confusing DP state meaning",
            "Not initializing memo table with a sentinel like -1",
        ),
        checkpoints=(
            _q(
                "Two properties required for Dynamic Programming?",
                (
                    "Sorting & hashing",
                    "Overlapping subproblems & optimal substructure",
                    "Greedy choice & cycles",
                    "Recursion & pointers",
                ),
                1,
                "DP caches repeated subproblems whose optimal answers compose.",
            ),
            _q(
                "Space complexity of rolling-variable Fibonacci/Stairs?",
                ("O(n)", "O(log n)", "O(1)", "O(n^2)"),
                2,
                "Only the previous two states are needed.",
            ),
        ),
        problems=(
            ProblemSeed(
                "dp-climb-stairs",
                "Climbing Stairs",
                "EASY",
                "1D Linear DP",
                "Fibonacci state transition",
            ),
            ProblemSeed(
                "dp-house-robber",
                "House Robber",
                "MEDIUM",
                "Take/Skip DP",
                "max(dp[i-1], dp[i-2] + nums[i])",
            ),
            ProblemSeed(
                "dp-edit-distance",
                "Edit Distance",
                "HARD",
                "2D String DP",
                "Insert/delete/replace transitions",
            ),
        ),
    ),
)


def seed_core_lessons(db: Session) -> None:
    """Idempotently seed structured C++ lessons and problems for core Phase 04 topics."""
    topics_by_slug = {t.slug: t for t in db.scalars(select(DsaTopic)).all()}
    existing_lessons = {lesson.topic_id: lesson for lesson in db.scalars(select(DsaLesson)).all()}
    existing_problems = {p.slug: p for p in db.scalars(select(DsaProblem)).all()}

    for seed in CORE_LESSONS:
        topic = topics_by_slug.get(seed.topic_slug)
        if topic is None:
            continue

        if topic.id not in existing_lessons:
            db.add(
                DsaLesson(
                    topic_id=topic.id,
                    title=seed.title,
                    learning_objectives=list(seed.objectives),
                    analogy_md=seed.analogy,
                    explanation_md=seed.explanation,
                    visual_config={"steps": list(seed.visual_steps)},
                    walkthrough_md=seed.walkthrough,
                    pseudocode=seed.pseudocode,
                    cpp_code=seed.cpp_code,
                    time_complexity=seed.time_complexity,
                    space_complexity=seed.space_complexity,
                    edge_cases=list(seed.edge_cases),
                    common_mistakes=list(seed.common_mistakes),
                    checkpoint_questions=list(seed.checkpoints),
                    availability_status="AVAILABLE",
                )
            )

        for prob in seed.problems:
            if prob.slug not in existing_problems:
                db.add(
                    DsaProblem(
                        topic_id=topic.id,
                        slug=prob.slug,
                        title=prob.title,
                        difficulty=prob.difficulty,
                        pattern=prob.pattern,
                        learning_objective=prob.learning_objective,
                        source_platform="SkillBridge Original",
                        verification_status="VERIFIED",
                    )
                )

    db.commit()
