"""Summarize hand balance, runs, and accents in a sticking exercise."""
import argparse
import json
from pathlib import Path


def analyze(payload):
    if not isinstance(payload, dict):
        raise ValueError("Expected an object containing pattern and steps_per_bar")
    pattern, size = payload.get("pattern"), payload.get("steps_per_bar")
    if type(size) is not int or not 1 <= size <= 64:
        raise ValueError("steps_per_bar must be an integer from 1 to 64")
    if not isinstance(pattern, str):
        raise ValueError("pattern must be a string")
    content = pattern.strip().removeprefix("|").removesuffix("|")
    bars = ["".join(bar.split()) for bar in content.split("|")]
    if not 1 <= len(bars) <= 500:
        raise ValueError("Use from 1 to 500 bars")
    counts = []
    totals = {"left": 0, "right": 0, "rests": 0, "accents": 0}
    longest = {"L": None, "R": None}
    current_hand, first_step, run = None, None, 0
    for number, bar in enumerate(bars, 1):
        if len(bar) != size or any(symbol not in "RrLl-" for symbol in bar):
            raise ValueError(f"Bar {number} needs {size} steps made from R, r, L, l, and -")
        record = {"bar": number, "left": 0, "right": 0, "rests": 0, "accents": 0, "accent_steps": []}
        for column, symbol in enumerate(bar, 1):
            if symbol == "-":
                record["rests"] += 1
                current_hand, first_step, run = None, None, 0
                continue
            hand = symbol.upper()
            record["left" if hand == "L" else "right"] += 1
            if symbol.isupper():
                record["accents"] += 1
                record["accent_steps"].append(column)
            if hand != current_hand:
                current_hand, first_step, run = hand, [number, column], 0
            run += 1
            best = longest[hand]
            if best is None or run > best["length"]:
                longest[hand] = {"length": run, "start": first_step, "end": [number, column]}
        for name in totals:
            totals[name] += record[name]
        record["stroke_density"] = round(1 - record["rests"] / size, 4)
        counts.append(record)
    played = totals["left"] + totals["right"]
    totals["right_pct"] = round(100 * totals["right"] / played, 2) if played else None
    return {"accent_pct": round(100 * totals["accents"] / played, 2) if played else None,
            "steps_per_bar": size, "bars": counts, "totals": totals, "longest_runs": longest}


def render(report):
    lines = [" BAR   LEFT   RIGHT   REST   ACCENTS    ACCENT STEPS"]
    for bar in report["bars"]:
        positions = ", ".join(str(step) for step in bar["accent_steps"]) or "-"
        lines.append(f"{bar['bar']:>4}  {bar['left']:>5}  {bar['right']:>6}  {bar['rests']:>5}"
                     f"  {bar['accents']:>8}    {positions}")
    totals = report["totals"]
    lines.append(f"Total strokes  L {totals['left']} | R {totals['right']} | {totals['accents']} accents")
    for hand, run in report["longest_runs"].items():
        if run:
            first, last = run["start"], run["end"]
            lines.append(f"{hand} longest run  {run['length']} strokes | {first[0]}.{first[1]} -> {last[0]}.{last[1]}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--json", action="store_true", help="write the full report as JSON")
    args = parser.parse_args()
    try:
        report = analyze(json.loads(args.file.read_text(encoding="utf-8-sig")))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2) if args.json else render(report))


if __name__ == "__main__":
    main()
