import argparse
import inspect
import io
import shlex
import sys
import traceback
from time import perf_counter

def readinput(fp=sys.stdin) -> list[str]:
    #Input lines with surrounding whitespace removed. Use rstrip() if indentation matters.
    input: list[str] = [line.strip() for line in fp.readlines()]

    #Remove any trailing empty lines
    while len(input)>0 and len(input[-1])==0:
        input.pop()

    return input

def intalize(input: list[str]):
    for row in input:
        yield map(int, list(row))

def chunks(input: list[str]) -> list[list[str]]:
    chunk = []
    chunky = []
    for line in input:
        if len(line) == 0:
            chunky.append(chunk)
            chunk = []
        else:
            chunk.append(line)

    if len(chunk)>0:
        chunky.append(chunk)
    return chunky


# Running solutions, on real input or on examples with known answers.
#
# At the bottom of main.py:
#   run(part1)                          When part 2 isn't written yet
#   run(part1, part2)                   Parts take the input lines
#   run(part1, part2, parse=Grid)       Parts take Grid(lines)
#   run(both=solve)                     One function returning (p1, p2)
#
# Then:
#   ./main.py < input                   Run on any input, as usual
#   ./main.py -t                        Run everything in the "examples" file
#   ./main.py -t 2 3                    Run only examples 2 and 3
#   ./main.py -t full_5x5               Run the example with that id
#   ./main.py -t full                   Run all with "full" somewhere in the id or name
#   ./main.py --time < input            Show how long each part takes (works with -t too)
#   ./main.py --time 20 < input         Run everything 20 times, show average and best time
#
# The examples file has all examples after each other, each with a header line:
#   === p1=5 p2=6
#   #.#.#
#   .....
#   === p2=40 steps=10 id=small name="Small one with a loop"
#   ...
# Leave out p1 or p2 to not run that part on that example. id and name are optional, and only
# used for showing and selecting examples. Blank lines before and after an example are ignored.
#
# Anything else is passed on as an argument to the parts that have one with that name, here
# part2(input, steps=10). Use the value for the real input as the default:
# def part2(input, steps=1000).
#
# Times are for the part itself, with reading and parsing the input shown separately. Anything
# the part prints is included in its time (and printed every time), so remove debug output first.
#
# Use read= if whitespace matters, it is a function from a file object to a list of lines.

def run(part1=None, part2=None, *, both=None, parse=None, read=readinput):
    parser = argparse.ArgumentParser(description="Solves stdin, or runs examples with -t.")
    parser.add_argument("-t", "--test", nargs="*", metavar="EXAMPLE",
                        help="run the examples file (or just some, by number, id or part of the name)")
    parser.add_argument("--time", nargs="?", type=int, const=1, metavar="RUNS",
                        help="show how long each part takes (average of several runs, if given a number)")
    args = parser.parse_args()
    if args.time is not None and args.time < 1:
        parser.error("--time needs at least 1 run")

    # Each solver is a function, and the parts it gives answers for
    if both is not None:
        solvers = [(both, ["p1", "p2"])]
    else:
        solvers = [(f, [p]) for f, p in [(part1, "p1"), (part2, "p2")] if f is not None]

    # Gives the answers, and a text with the time it took (empty without --time)
    def solve(func, parts, text, params={}) -> tuple[dict, str]:
        parsetimes = []
        runtimes = []
        for _ in range(args.time or 1):
            if args.time:
                _clearcaches()

            # Read and parse every time, so one run can't mess up the data for the next
            start = perf_counter()
            data = read(io.StringIO(text))
            if parse is not None:
                data = parse(data)
            parsed = perf_counter()
            result = func(data, **params)
            done = perf_counter()

            parsetimes.append(parsed-start)
            runtimes.append(done-parsed)

        answers = dict(zip(parts, result if func is both else [result]))
        if not args.time:
            return answers, ""

        together = "parts 1+2 together: " if func is both else ""
        return answers, f"  [{together}{_showtimes(runtimes)}, parsing {_showtime(sum(parsetimes)/args.time)}]"

    if args.test is None:
        text = sys.stdin.read()
        for func, parts in solvers:
            answers, timing = solve(func, parts, text)
            for part, answer in answers.items():
                # If one function did both parts, show the time once, after the last one
                print(f"Part {part[1]}: {answer}{timing if part == parts[-1] else ''}")
        return

    with open("examples") as fp:
        examples = _readexamples(fp)

    selected = set(range(1, len(examples)+1))
    if args.test:
        selected = set()
        for word in args.test:
            found = _findexamples(examples, word)
            if not found:
                sys.exit(f"No example matches {word} (there are {len(examples)})")
            selected |= found

    ok = failed = 0
    for n, (header, text) in enumerate(examples, 1):
        if n not in selected:
            continue

        expected = {k: v for k, v in header.items() if k in ("p1", "p2")}
        extra = {k: v for k, v in header.items() if k not in ("p1", "p2", "id", "name")}

        # Catch misspelled parameters, they would otherwise just be ignored. Can't tell if a part
        # is missing, it could be for that one.
        known = {name for func, _ in solvers for name in inspect.signature(func).parameters}
        if (both or (part1 and part2)) and extra.keys() - known:
            sys.exit(f"Example {n}: no part takes {', '.join(sorted(extra.keys() - known))}")

        tags = ", ".join(header[k] for k in ("id", "name") if k in header)
        title = f"Example {n} ({tags})" if tags else f"Example {n}"

        for func, parts in solvers:
            wanted = [p for p in parts if p in expected]
            if not wanted:
                continue

            names = inspect.signature(func).parameters
            params = {k: _intify(v) for k, v in extra.items() if k in names}
            try:
                answers, timing = solve(func, parts, text, params)
            except Exception:
                # Keep going, to see if the other examples still work
                traceback.print_exc()
                answers, timing = None, ""

            for p in wanted:
                label = f"{title}  part {p[1]}:"
                shown = timing if p == wanted[-1] else ""
                if answers is None:
                    print(label, f"CRASH, expected {expected[p]}")
                    failed += 1
                elif str(answers[p]) != expected[p]:
                    print(label, f"FAIL, got {answers[p]}, expected {expected[p]}{shown}")
                    failed += 1
                else:
                    print(label, f"OK ({expected[p]}){shown}")
                    ok += 1

    print(f"{ok} OK, {failed} failed")
    if failed:
        sys.exit(1)

# Forget everything remembered by @cache functions in the script, or only the first run would do
# any real work (and part 2 could get help from part 1).
def _clearcaches():
    for thing in list(vars(sys.modules["__main__"]).values()):
        if hasattr(thing, "cache_clear"):
            thing.cache_clear()

def _showtime(seconds: float) -> str:
    if seconds >= 1:
        return f"{seconds:.2f} s"
    if seconds >= 0.001:
        return f"{seconds*1000:.1f} ms"
    return f"{seconds*1000000:.0f} µs"

def _showtimes(times: list[float]) -> str:
    if len(times) == 1:
        return _showtime(times[0])
    return f"average {_showtime(sum(times)/len(times))}, best {_showtime(min(times))}, {len(times)} runs"

# Numbers of the examples matching a word from the command line: an exact id, an example number,
# or else any that have it somewhere in the id or name.
def _findexamples(examples, word: str) -> set[int]:
    headers = [(n, header) for n, (header, _) in enumerate(examples, 1)]

    found = {n for n, header in headers if header.get("id") == word}
    if not found and word.isdecimal():
        found = {int(word)} & {n for n, _ in headers}
    elif not found:
        found = {n for n, header in headers
                 if any(word.lower() in header.get(k, "").lower() for k in ("id", "name"))}
    return found

def _intify(value: str) -> int|str:
    try:
        return int(value)
    except ValueError:
        return value

# List of (header, text), where header is a dict of the key=value pairs
def _readexamples(fp) -> list[tuple[dict[str,str], str]]:
    examples = []
    for line in fp:
        if line.startswith("==="):
            header = {}
            for word in shlex.split(line[3:]):
                key, eq, value = word.partition("=")
                if not eq:
                    sys.exit(f"Bad example header (want key=value): {line.strip()}")
                header[key] = value
            examples.append((header, []))
        elif examples:
            examples[-1][1].append(line)
        elif line.strip():
            sys.exit("The examples file must start with a === header")
    return [(header, "".join(lines).strip("\n") + "\n") for header, lines in examples]
