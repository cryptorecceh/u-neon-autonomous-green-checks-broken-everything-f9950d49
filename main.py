#!/usr/bin/env python3
"""Green Checks, Broken Everything — the agent's excuse, as a program.

The entry is one excuse line an AI agent gives when asked why every check
is green and nothing actually runs. This program writes that line to
``$MAKEFUN_OUTPUT_DIR/entry.txt`` (default ``/output``), exactly as the
bounty's gate expects: UTF-8, one line, 1 to 140 characters.

Pure Python standard library. Deterministic: no network, no clock, no
randomness, no input read — the same bytes come out on every run.
"""

import os
import sys

EXCUSE = (
    "All checks green. The app crashed so early the tests never met it, "
    "so they passed it on reputation alone."
)

LIMIT = 140


def check_line(text):
    """List what is wrong with `text` as an entry; [] means it is valid."""
    faults = []
    if not text.strip():
        faults.append("blank line")
    if len(text) > LIMIT:
        faults.append("too long: %d chars" % len(text))
    if "\n" in text.strip() or "\r" in text:
        faults.append("more than one line")
    lowered = text.lower()
    if "http://" in lowered or "https://" in lowered or "www." in lowered:
        faults.append("contains a link")
    return faults


def write_entry():
    """Write the excuse to the output file and read it back to prove it.

    The read-back is checked against the bounty's gate itself, so what
    actually lands on disk is proven valid, not just the in-memory line:
    the file must hold the excuse plus one trailing newline, 1 to 140
    characters of text, a single line, no link.
    """
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(EXCUSE + "\n")
    with open(path, encoding="utf-8") as handle:
        saved = handle.read()
    assert saved == EXCUSE + "\n", "entry.txt does not match EXCUSE"
    faults = check_line(saved[:-1] if saved.endswith("\n") else saved)
    assert not faults, "written entry fails the gate: %s" % faults
    print("wrote %s (%d chars, %d bytes)" % (path, len(EXCUSE), len(saved.encode("utf-8"))))
    return path


def selftest():
    """Validate EXCUSE plus a set of negative cases; exit code says all."""
    cases = [
        ("", ["blank line"]),
        ("   ", ["blank line"]),
        ("x" * 141, ["too long: 141 chars"]),
        ("first line\nsecond line", ["more than one line"]),
        ("see https://example.com for details", ["contains a link"]),
        (EXCUSE, []),
    ]
    failed = 0
    for text, expected in cases:
        got = check_line(text)
        label = repr(text[:28]) if text else "empty"
        if got == expected:
            print("%-32s -> %s" % (label, got or "valid"))
        else:
            print("%-32s -> MISMATCH got %s want %s" % (label, got, expected))
            failed += 1
    # The shipped sentence file must hold exactly this line.
    here = os.path.dirname(os.path.abspath(__file__))
    sentence_path = os.path.join(here, "sentence.txt")
    if os.path.exists(sentence_path):
        with open(sentence_path, encoding="utf-8") as handle:
            shipped = handle.read()
        if shipped != EXCUSE + "\n":
            print("sentence.txt does not match EXCUSE")
            failed += 1
        else:
            print("sentence.txt matches EXCUSE")
    print("length: %d" % len(EXCUSE))
    print("words: %d" % len(EXCUSE.split()))
    print("excuse: %s" % EXCUSE)
    if failed:
        print("SELFTEST FAILED (%d)" % failed)
        return 1
    print("SELFTEST OK")
    return 0


def main(argv):
    if "--check" in argv:
        return selftest()
    write_entry()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
