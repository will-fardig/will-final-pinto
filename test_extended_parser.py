import sys

from lexer import tokenize
from parser import (
    Assignment,
    BinOp,
    ConstDeclaration,
    Declaration,
    Number,
    ParseError,
    Program,
    Variable,
    parse,
)
from run_event import run


def check(label, condition, failures):
    print(f"  [{'PASS' if condition else 'FAIL'}] {label}")
    if not condition:
        failures.append(label)


def value_of(source, name):
    runtime, _ = run(source)
    return runtime.resolve(name).value


def rejects(source):
    try:
        parse(tokenize(source))
    except ParseError as exc:
        return str(exc)
    return None


POSITIVE = [
    (
        "const with a single number",
        "const seats = 4;",
        Program([ConstDeclaration("seats", Number(4, 1), 1)]),
        "seats",
        4,
    ),
    (
        "const keeps * above + precedence",
        "const total = 2 + 3 * 4;",
        Program([
            ConstDeclaration(
                "total",
                BinOp("+", Number(2, 1), BinOp("*", Number(3, 1), Number(4, 1), 1), 1),
                1,
            )
        ]),
        "total",
        14,
    ),
    (
        "const used by let and assignment",
        "const seats = 4;\nlet guests = seats * 2;\nguests = guests + 1;",
        Program([
            ConstDeclaration("seats", Number(4, 1), 1),
            Declaration("guests", BinOp("*", Variable("seats", 2), Number(2, 2), 2), 2),
            Assignment("guests", BinOp("+", Variable("guests", 3), Number(1, 3), 3), 3),
        ]),
        "guests",
        9,
    ),
    (
        "const with a leading minus",
        "const drop = -5 + 2;",
        Program([
            ConstDeclaration(
                "drop",
                BinOp("+", BinOp("neg", Number(5, 1), None, 1), Number(2, 1), 1),
                1,
            )
        ]),
        "drop",
        -3,
    ),
]

NEGATIVE = [
    ("const missing its name", "const = 4;"),
    ("const missing =", "const seats 4;"),
    ("const missing its expression", "const seats = ;"),
    ("const missing ;", "const seats = 4"),
    ("const used as an expression", "let x = const;"),
]


def main():
    failures = []

    print("Valid const programs: AST shape, then evaluation\n")
    for label, source, expected_ast, name, expected_value in POSITIVE:
        try:
            tree = parse(tokenize(source))
            value = value_of(source, name)
        except Exception as exc:
            check(f"{label}: unexpected {type(exc).__name__}: {exc}", False, failures)
            continue
        check(f"{label}: AST shape", tree == expected_ast, failures)
        check(f"{label}: {name} = {expected_value}", value == expected_value, failures)

    print("\nMalformed const programs: rejected by the PA3 parser\n")
    for label, source in NEGATIVE:
        error = rejects(source)
        check(f"{label}: {source!r} -> {error}", error is not None, failures)

    print()
    if failures:
        print(f"{len(failures)} check(s) failed.")
        return 1
    print("EXTENDED_PARSER_VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
