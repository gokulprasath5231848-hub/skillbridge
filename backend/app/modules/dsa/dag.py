from collections import defaultdict, deque


class DagCycleError(ValueError):
    """Raised when a prerequisite update would introduce a cycle in the DSA DAG."""


def validate_dag_edges(edges: list[tuple[str, str]]) -> None:
    """Validate that directed edges (prerequisite -> topic) form a strict DAG."""
    adj: dict[str, list[str]] = defaultdict(list)
    nodes: set[str] = set()
    for prereq, topic in edges:
        if prereq == topic:
            raise DagCycleError(f"Topic '{topic}' cannot depend on itself.")
        adj[prereq].append(topic)
        nodes.add(prereq)
        nodes.add(topic)

    # 0 = unvisited, 1 = visiting, 2 = visited
    state: dict[str, int] = {}

    def dfs(node: str) -> None:
        state[node] = 1
        for nxt in adj[node]:
            nxt_state = state.get(nxt, 0)
            if nxt_state == 1:
                raise DagCycleError(f"Cycle detected involving '{node}' -> '{nxt}'.")
            if nxt_state == 0:
                dfs(nxt)
        state[node] = 2

    for node in sorted(nodes):
        if state.get(node, 0) == 0:
            dfs(node)


def topological_sort(nodes: list[str], edges: list[tuple[str, str]]) -> list[str]:
    """Return a deterministic topological ordering of topic IDs using Kahn's algorithm."""
    validate_dag_edges(edges)
    adj: dict[str, list[str]] = defaultdict(list)
    indegree: dict[str, int] = {node: 0 for node in nodes}
    for prereq, topic in edges:
        if prereq in indegree and topic in indegree:
            adj[prereq].append(topic)
            indegree[topic] += 1

    queue = deque(sorted([n for n, deg in indegree.items() if deg == 0]))
    order: list[str] = []
    while queue:
        cur = queue.popleft()
        order.append(cur)
        for nxt in sorted(adj[cur]):
            indegree[nxt] -= 1
            if indegree[nxt] == 0:
                queue.append(nxt)
    return order
