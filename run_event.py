import sys

from lexer import LexError, tokenize
from parser import Assignment, ConstDeclaration, Declaration, ParseError, parse
from symtable import Environment, SemanticError, check_program
from parameters import Cell, assign_through, evaluate


def run(source):
    tree = parse(tokenize(source))
    check_program(tree)
    runtime = Environment()
    for stmt in tree.statements:
        if not isinstance(stmt, (Declaration, ConstDeclaration, Assignment)):
            raise TypeError(
                f"Unsupported statement: {type(stmt).__name__}"
            )
        value = evaluate(stmt.expr, runtime)
        if isinstance(stmt, (Declaration, ConstDeclaration)):
            runtime.define(stmt.name, Cell(value))
        elif isinstance(stmt, Assignment):
            assign_through(runtime, stmt.name, value)
    return runtime, tree


STAGES = (
    (LexError, "PA2 lexer"),
    (ParseError, "PA3 parser"),
    (SemanticError, "PA4 name check"),
    (ZeroDivisionError, "PA7 evaluation"),
    (TypeError, "runner"),
)


def main(argv):
    if len(argv) != 2:
        print("usage: python run_event.py <source-file>", file=sys.stderr)
        return 2
    path = argv[1]
    try:
        with open(path, encoding="utf-8") as handle:
            source = handle.read()
    except OSError as exc:
        print(f"error: cannot read {path}: {exc.strerror}", file=sys.stderr)
        return 2
    try:
        runtime, tree = run(source)
    except tuple(kind for kind, _ in STAGES) as exc:
        stage = next(label for kind, label in STAGES if isinstance(exc, kind))
        print(f"{stage} error: {exc}", file=sys.stderr)
        return 1
    if tree.statements:
        name = tree.statements[-1].name
        print(f"{name} = {runtime.resolve(name).value}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
