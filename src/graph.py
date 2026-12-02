from collections import deque

VERSION_OPERATORS = ("=", "<", ">", "~")
CONFLICT_PREFIX = "!"
PAIR_SEPARATOR = ":"


def strip_version(dep_name):
    for operator in VERSION_OPERATORS:
        dep_name, _, _ = dep_name.partition(operator)
    return dep_name


def parse_test_repo(path):
    graph_data = {}
    with open(path, encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.strip()
            if not line or PAIR_SEPARATOR not in line:
                continue
            pkg, _, deps_str = line.partition(PAIR_SEPARATOR)
            graph_data[pkg.strip()] = deps_str.split()
    return graph_data


def build_index_map(packages):
    dep_map = {}
    for pkg in packages:
        name = pkg.get("P")
        deps = pkg.get("D", "").split()
        if name and name not in dep_map:
            dep_map[name] = deps
        for token in pkg.get("p", "").split():
            clean_token = strip_version(token)
            if clean_token not in dep_map:
                dep_map[clean_token] = deps
    return dep_map


def is_filtered(name, filter_sub):
    return bool(filter_sub) and filter_sub in name


def clean_dependencies(raw_deps, filter_sub):
    names = [strip_version(item) for item in raw_deps
             if not item.startswith(CONFLICT_PREFIX)]
    return [name for name in names if not is_filtered(name, filter_sub)]


def build_dependency_graph(start_pkg, dep_map, filter_sub=""):
    if is_filtered(start_pkg, filter_sub):
        return {}
    graph = {start_pkg: []}
    visited = {start_pkg}
    queue = deque([start_pkg])
    while queue:
        current = queue.popleft()
        visible = clean_dependencies(dep_map.get(current, []), filter_sub)
        graph[current] = visible
        for dep in visible:
            if dep not in visited:
                visited.add(dep)
                graph.setdefault(dep, [])
                queue.append(dep)
    return graph


def get_load_order(start_pkg, graph):
    order = []
    if start_pkg not in graph:
        return order
    visited = {start_pkg}
    stack = [(start_pkg, iter(graph.get(start_pkg, [])))]
    while stack:
        node, children = stack[-1]
        child = next(children, None)
        if child is None:
            order.append(node)
            stack.pop()
        elif child not in visited:
            visited.add(child)
            stack.append((child, iter(graph.get(child, []))))
    return order
