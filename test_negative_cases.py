import subprocess
import sys
from pathlib import Path

from dispatcher import ClassDecl, USIObject, build_vtable, dispatch
from frames import ActivationRecord
from lexer import LexError, tokenize
from parameters import Cell, Closure, FunctionDecl, bind_parameters, evaluate
from parser import BinOp, Number, ParseError, Variable, parse
from symtable import Environment, SemanticError, check_program

ROOT = Path(__file__).resolve().parent


def first_failing_stage(source):
    try:
        tokens = tokenize(source)
    except LexError as exc:
        return "PA2 lexer", exc
    try:
        tree = parse(tokens)
    except ParseError as exc:
        return "PA3 parser", exc
    try:
        check_program(tree)
    except SemanticError as exc:
        return "PA4 name check", exc
    runtime = Environment()
    try:
        for stmt in tree.statements:
            value = evaluate(stmt.expr, runtime)
            if type(stmt).__name__ == "Assignment":
                runtime.resolve(stmt.name).value = value
            else:
                runtime.define(stmt.name, Cell(value))
    except ZeroDivisionError as exc:
        return "PA7 evaluation", exc
    return None, None


SOURCE_CASES = [
    ("invalid token @", "let attendees = @;", "PA2 lexer", LexError, "'@'"),
    ("invalid token $", "let price = 5 $ 2;", "PA2 lexer", LexError, "'$'"),
    ("missing expression", "let attendees = 2 + ;", "PA3 parser", ParseError, "found SEMI"),
    ("missing semicolon", "let attendees = 2", "PA3 parser", ParseError, "expected SEMI"),
    ("unclosed parenthesis", "let x = (1 + 2;", "PA3 parser", ParseError, "expected RPAREN"),
    ("statement starting with a number", "5 = x;", "PA3 parser", ParseError, "expected LET, CONST or IDENT"),
    ("undeclared name in expression", "let groups = 3;\nlet attendees = 2 + group * 4;", "PA4 name check", SemanticError, "'group'"),
    ("assignment to undeclared name", "total = 1;", "PA4 name check", SemanticError, "'total'"),
    ("use before declaration", "let a = b;\nlet b = 1;", "PA4 name check", SemanticError, "'b'"),
    ("duplicate let declaration", "let x = 1;\nlet x = 2;", "PA4 name check", SemanticError, "Duplicate declaration of 'x'"),
    ("const missing its name", "const = 4;", "PA3 parser", ParseError, "expected IDENT"),
    ("const missing its expression", "const seats = ;", "PA3 parser", ParseError, "found SEMI"),
    ("assignment to a const", "const seats = 4;\nseats = 5;", "PA4 name check", SemanticError, "Cannot assign to constant 'seats'"),
    ("const redeclared with let", "const seats = 4;\nlet seats = 5;", "PA4 name check", SemanticError, "Duplicate declaration of 'seats'"),
    ("division by zero", "let attendees = 1 / 0;", "PA7 evaluation", ZeroDivisionError, "division by zero"),
]


def expect_raises(action, error_type, text):
    try:
        action()
    except error_type as exc:
        return str(exc), text in str(exc)
    except Exception as exc:
        return f"wrong error {type(exc).__name__}: {exc}", False
    return "no error raised", False


def closure_wrong_arity():
    add = Closure(FunctionDecl(["a", "b"], BinOp("+", Variable("a", 0), Variable("b", 0), 0)), Environment())
    add.call([1], Environment())


def bind_wrong_arity():
    caller = Environment()
    caller.define("x", Cell(1))
    record = ActivationRecord("swap", {}, Environment(), "call site", None, None)
    bind_parameters([("a", "value"), ("b", "value")], [Variable("x", 0)], caller, record)


def _animal():
    speak = Closure(FunctionDecl(["self"], Number(1, 0)), Environment())
    return USIObject(build_vtable(ClassDecl("Animal", {"speak": speak})), {})


def method_wrong_arity():
    dispatch(_animal(), "speak", [42], Environment())


def undefined_method():
    dispatch(_animal(), "fly", [], Environment())


def method_on_non_object():
    dispatch(7, "speak", [], Environment())


API_CASES = [
    ("closure called with too few arguments", closure_wrong_arity, "PA7 call", TypeError, "expected 2 argument(s), got 1"),
    ("parameter binding with too few arguments", bind_wrong_arity, "PA7 call", TypeError, "expected 2 argument(s), got 1"),
    ("method called with too many arguments", method_wrong_arity, "PA8 dispatch -> PA7 call", TypeError, "expected 1 argument(s), got 2"),
    ("undefined method fly on Animal", undefined_method, "PA8 dispatch", AttributeError, "'fly'"),
    ("method call on a non-object", method_on_non_object, "PA8 dispatch", TypeError, "non-object"),
]

CLI_CASES = [
    ("event.txt", 0, "attendees = 15"),
    ("event_five.txt", 0, "attendees = 23"),
    ("const_event.txt", 0, "guests = 19"),
    ("bad_token.txt", 1, "PA2 lexer error"),
    ("bad_syntax.txt", 1, "PA3 parser error"),
    ("bad_name.txt", 1, "PA4 name check error"),
    ("zero_divide.txt", 1, "PA7 evaluation error"),
    ("bad_const_syntax.txt", 1, "PA3 parser error"),
    ("bad_const_assign.txt", 1, "PA4 name check error"),
]


def check(label, condition, failures):
    print(f"  [{'PASS' if condition else 'FAIL'}] {label}")
    if not condition:
        failures.append(label)


def main():
    failures = []

    print("Source programs: expected stage and error\n")
    for label, source, stage, error_type, text in SOURCE_CASES:
        actual_stage, exc = first_failing_stage(source)
        ok = actual_stage == stage and isinstance(exc, error_type) and text in str(exc)
        check(f"{label} | expected {stage} {error_type.__name__} | got {actual_stage}: {exc}", ok, failures)

    print("\nRuntime APIs: calls and methods\n")
    for label, action, stage, error_type, text in API_CASES:
        message, ok = expect_raises(action, error_type, text)
        check(f"{label} | expected {stage} {error_type.__name__} | got: {message}", ok, failures)

    print("\nCommand line: python run_event.py examples/<file>\n")
    for name, expected_status, text in CLI_CASES:
        result = subprocess.run(
            [sys.executable, str(ROOT / "run_event.py"), str(ROOT / "examples" / name)],
            capture_output=True,
            text=True,
            cwd=ROOT,
        )
        output = (result.stdout + result.stderr).strip()
        ok = result.returncode == expected_status and text in output
        check(f"{name} | expected exit {expected_status} | got exit {result.returncode}: {output}", ok, failures)

    print()
    if failures:
        print(f"{len(failures)} check(s) failed.")
        return 1
    print("NEGATIVE_CASES_VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
