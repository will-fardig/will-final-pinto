# USILang: CS379 Final Project

## Setup

Python 3.13 or prob any other version but that's what I'm using

```sh
git clone https://github.com/will-fardig/will-pa-ten
cd will-pa-ten
```

## Actually run stuff

```sh
python run_event.py examples/event.txt
```

It will say: `attendees = 15`.

| Command | Expected output | Exit |
|---|---|---|
| `python run_event.py examples/event.txt` | `attendees = 15` | 0 |
| `python run_event.py examples/event_five.txt` | `attendees = 23` | 0 |
| `python run_event.py examples/const_event.txt` | `guests = 19` | 0 |
| `python run_event.py examples/bad_token.txt` | `PA2 lexer error: Unrecognized character '@' on line 1` | 1 |
| `python run_event.py examples/bad_syntax.txt` | `PA3 parser error: Line 1: expected NUMBER, IDENT, MINUS or LPAREN, found SEMI (';').` | 1 |
| `python run_event.py examples/bad_name.txt` | `PA4 name check error: Use of undeclared variable 'group' (line 2).` | 1 |
| `python run_event.py examples/zero_divide.txt` | `PA7 evaluation error: division by zero` | 1 |
| `python run_event.py examples/bad_const_syntax.txt` | `PA3 parser error: Line 1: expected IDENT, found ASSIGN ('=').` | 1 |
| `python run_event.py examples/bad_const_assign.txt` | `PA4 name check error: Cannot assign to constant 'seats' (line 2).` | 1 |

## Extension choice: adding `const` to the lang

Implemented like so:

```
const NAME = expression;
```

Example:

```
const seats = 4;
let tables = 6;
let guests = tables * seats - 3;
guests = guests + -2;
```

```sh
python run_event.py examples/const_event.txt
```

Expected: `guests = 19`

## Tests

| Check | Command | Success output |
|---|---|---|
| All PA checks | `python run_all_checks.py <USI-username>` | `10/10 PA checks passed` |
| PA1 Grammar | `python validate_bnf.py usilang.bnf` | success token |
| PA2 Lexer | `python test_lexer.py` | success token |
| PA3 Parser | `python test_parser.py` | success token |
| PA4 Names | `python test_symtable.py` | success token |
| PA5 Scope | `python test_scope_resolver.py` | success token |
| PA6 Frames | `python test_frames.py` | `ACTIVATION_RECORD_VERIFIED` |
| PA7 Parameters | `python test_parameters.py` | `PARAMETER_BINDING_VERIFIED` |
| PA8 Dispatch | `python test_dispatcher.py` | `VTABLE_DISPATCH_VERIFIED` |
| PA9 Heap | `python test_gc.py` | `GC_HEAP_VERIFIED` |
| PA10 Channels | `python test_channels.py` | `CHANNEL_SYNC_VERIFIED` |
| Extension | `python test_extended_parser.py` | `EXTENDED_PARSER_VERIFIED` |
| Negative cases | `python test_negative_cases.py` | `NEGATIVE_CASES_VERIFIED` |

## AI Usage Note
As requested:
- Claude: used to integrate my PA1–PA10 code, learn how to do the const extension, and I had it write the test scripts
- Prompts included asking for help with debugging and at times finishing those parts of the final project
