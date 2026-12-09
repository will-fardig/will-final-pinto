import subprocess
import sys

CHECKS = [
    ("PA1 Grammar", ["validate_bnf.py", "usilang.bnf"]),
    ("PA2 Lexer", ["test_lexer.py"]),
    ("PA3 Parser", ["test_parser.py"]),
    ("PA4 Names", ["test_symtable.py"]),
    ("PA5 Scope", ["test_scope_resolver.py"]),
    ("PA6 Frames", ["test_frames.py"]),
    ("PA7 Parameters and closures", ["test_parameters.py"]),
    ("PA8 Dispatch", ["test_dispatcher.py"]),
    ("PA9 Heap", ["test_gc.py"]),
    ("PA10 Channels", ["test_channels.py"]),
]


def main(argv):
    username = argv[1] if len(argv) > 1 else "student"
    failed = 0
    for label, args in CHECKS:
        result = subprocess.run(
            [sys.executable, *args],
            input=f"{username}\n",
            capture_output=True,
            text=True,
            timeout=300,
        )
        lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
        summary = next(
            (
                line.rstrip(":").split(" (")[0]
                for line in reversed(lines)
                if line.endswith("_VERIFIED") or line.startswith("SUCCESS TOKEN")
            ),
            "",
        )
        status = "PASS" if result.returncode == 0 else "FAIL"
        if status == "FAIL":
            failed += 1
        print(f"[{status}] {label:<30} python {' '.join(args):<32} {summary}")
    print(f"\n{len(CHECKS) - failed}/{len(CHECKS)} PA checks passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
