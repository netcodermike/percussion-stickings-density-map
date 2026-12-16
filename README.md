# Percussion Stickings Density Map

Turn a written sticking pattern into hand balance, longest runs, and accent distribution per bar.

![Terminal capture from the bundled sample run](docs/demo.webp)

## Run

Use Python 3.11 or newer. The tools use only the Python standard library.

```sh
python app.py sample.json
python app.py sample.json --json
```

Set pattern to a string with bars separated by | and set steps_per_bar to the number of equally spaced steps per bar. R and L are accented strokes. Lowercase r and l are ordinary strokes. Use - for a rest. Whitespace and optional outside bar lines are accepted.

The report gives hand counts, accent positions, and stroke density by bar. Repeated strokes carry across bar lines and a rest ends a run. Positions use one-based bar and step numbers, with the first run winning a tie.

Run `python check.py` to verify the bundled sample and edge cases.

## Additional JSON output

Calculates accented strokes as a percentage of all played strokes, excluding rests. Look for `accent_pct` in the JSON report. Input files can include a UTF-8 byte order mark.
