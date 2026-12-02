import argparse
import os
import sys

from apkindex import find_package, get_dependencies, parse_index
from graph import (build_dependency_graph, build_index_map,
                   get_load_order, parse_test_repo)
from repository import download_index
from visual import build_ascii_tree, save_graph_files


def build_parser():
    parser = argparse.ArgumentParser(
        description="Dependency graph visualizer for Alpine packages")
    parser.add_argument("--package", required=True,
                        help="name of the package to analyze")
    parser.add_argument("--repo", required=True,
                        help="repository URL or path to a test file")
    parser.add_argument("--test-mode", action="store_true",
                        help="treat --repo as a path to a test graph file")
    parser.add_argument("--version", required=True,
                        help="package version")
    parser.add_argument("--output", default="graph.svg",
                        help="SVG image to create (a .dot file with the "
                             "graph text is saved next to it)")
    parser.add_argument("--ascii-tree", action="store_true",
                        help="print dependencies as an ASCII tree")
    parser.add_argument("--filter", default="", dest="filter_substring",
                        help="skip packages whose name contains this")
    parser.add_argument("--load-order", action="store_true",
                        help="print package installation order")
    return parser


def validate(config):
    if not config["package"].strip():
        raise ValueError("package name must not be empty")
    if not config["version"].strip():
        raise ValueError("version must not be empty")
    if not config["output"].endswith(".svg"):
        raise ValueError("output file must have the .svg extension")
    if config["test_mode"]:
        if not os.path.isfile(config["repo"]):
            raise ValueError(f"test file not found: {config['repo']}")
    elif not config["repo"].startswith(("http://", "https://")):
        raise ValueError("repo must be an http(s) URL (or use --test-mode)")


def resolve_graph(config):
    package = config["package"]
    filter_sub = config["filter_substring"]
    if config["test_mode"]:
        dep_map = parse_test_repo(config["repo"])
        if package not in dep_map:
            raise RuntimeError(f"package {package} not found")
        return build_dependency_graph(package, dep_map, filter_sub)
    packages = parse_index(download_index(config["repo"]))
    target = find_package(packages, package, config["version"])
    if target is None:
        raise RuntimeError(f"package {package} {config['version']} not found")
    dep_map = build_index_map(packages)
    dep_map[package] = get_dependencies(target)
    return build_dependency_graph(package, dep_map, filter_sub)


def print_load_order(order):
    for step, package in enumerate(order, start=1):
        print(f"{step}. {package}")


def count_edges(graph):
    return sum(len(set(deps)) for deps in graph.values())


def report(config, graph):
    if not graph:
        print("(empty graph: the root package is excluded by --filter)")
        return
    if config["load_order"]:
        print_load_order(get_load_order(config["package"], graph))
    if config["ascii_tree"]:
        print(build_ascii_tree(graph, config["package"]))
    dot_path, svg_path = save_graph_files(
        graph, config["package"], config["output"])
    print(f"Graph: {len(graph)} packages, {count_edges(graph)} dependencies")
    print(f"Saved: {dot_path}, {svg_path}")


def main():
    config = vars(build_parser().parse_args())
    try:
        validate(config)
        report(config, resolve_graph(config))
    except (ValueError, RuntimeError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
