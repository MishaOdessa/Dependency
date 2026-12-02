import os
import shutil
import subprocess

DOT_COMMAND = "dot"
DOT_TIMEOUT_SECONDS = 120
ROOT_STYLE = 'style=filled, fillcolor="#cfe8ff"'
BRANCH_MIDDLE = "├── "
BRANCH_LAST = "└── "
PREFIX_PIPE = "│   "
PREFIX_BLANK = "    "
REPEAT_MARK = " (*)"


def quote_name(name):
    escaped = name.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def build_dot(graph, root):
    lines = [
        "digraph dependencies {",
        "    rankdir=LR;",
        "    node [shape=box];",
        f"    {quote_name(root)} [{ROOT_STYLE}];",
    ]
    for package, dependencies in graph.items():
        for dependency in dict.fromkeys(dependencies):
            lines.append(
                f"    {quote_name(package)} -> {quote_name(dependency)};")
    lines.append("}")
    return "\n".join(lines) + "\n"


def tree_items(names, prefix):
    unique = list(dict.fromkeys(names))
    last_index = len(unique) - 1
    return [(name, prefix, index == last_index)
            for index, name in enumerate(unique)]


def build_ascii_tree(graph, root):
    lines = [root]
    expanded = {root}
    stack = list(reversed(tree_items(graph.get(root, []), "")))
    while stack:
        name, prefix, is_last = stack.pop()
        dependencies = graph.get(name, [])
        seen_before = name in expanded
        mark = REPEAT_MARK if seen_before and dependencies else ""
        branch = BRANCH_LAST if is_last else BRANCH_MIDDLE
        lines.append(f"{prefix}{branch}{name}{mark}")
        if seen_before or not dependencies:
            continue
        expanded.add(name)
        child_prefix = prefix + (PREFIX_BLANK if is_last else PREFIX_PIPE)
        stack.extend(reversed(tree_items(dependencies, child_prefix)))
    return "\n".join(lines)


def write_text(path, text):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def render_svg(dot_path, svg_path):
    if shutil.which(DOT_COMMAND) is None:
        raise RuntimeError(
            "Graphviz is not installed ('dot' was not found); "
            "install it, for example: sudo dnf install graphviz")
    try:
        subprocess.run(
            [DOT_COMMAND, "-Tsvg", dot_path, "-o", svg_path],
            check=True, capture_output=True, text=True,
            timeout=DOT_TIMEOUT_SECONDS)
    except subprocess.CalledProcessError as error:
        raise RuntimeError(f"dot failed: {error.stderr.strip()}") from error
    except subprocess.TimeoutExpired as error:
        raise RuntimeError("dot took too long to draw the graph") from error


def save_graph_files(graph, root, svg_path):
    """Save the DOT text and the SVG image; return both file paths."""
    dot_path = os.path.splitext(svg_path)[0] + ".dot"
    write_text(dot_path, build_dot(graph, root))
    render_svg(dot_path, svg_path)
    return dot_path, svg_path
