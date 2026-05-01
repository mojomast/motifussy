from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .analysis import analyze_phrase
from .io import load_phrase, sample_phrase, save_phrase
from .render import rehearsal_card, render_csv, render_json, render_text


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="motif", description="Laban Movement Analysis for home choreography phrase practice")
    sub = parser.add_subparsers(dest="command")

    sample = sub.add_parser("sample", help="write or print a sample phrase")
    sample.add_argument("--kind", choices=["flat", "balanced", "tender"], default="flat")
    sample.add_argument("--output", "-o", help="write sample phrase to .json or .csv")
    sample.add_argument("--format", choices=["json", "csv"], default="json", help="print format when --output is omitted")

    analyze = sub.add_parser("analyze", help="analyze a phrase JSON/CSV file")
    analyze.add_argument("path", help="phrase file (.json or .csv)")
    analyze.add_argument("--format", choices=["text", "json", "csv"], default="text")
    analyze.add_argument("--output", "-o", help="write report to file")

    card = sub.add_parser("card", help="print a rehearsal card")
    card.add_argument("path", help="phrase file (.json or .csv)")
    card.add_argument("--output", "-o")

    explain = sub.add_parser("explain", help="explain effort actions and input fields")
    explain.add_argument("topic", nargs="?", default="actions", choices=["actions", "fields", "feelings"])

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cmd = args.command or "demo"
    try:
        if cmd == "demo":
            phrase = sample_phrase("flat")
            report = analyze_phrase(phrase)
            sys.stdout.write(render_text(report))
            return 0
        if cmd == "sample":
            phrase = sample_phrase(args.kind)
            if args.output:
                save_phrase(phrase, args.output)
                print(f"Wrote {args.kind} sample phrase to {args.output}")
            elif args.format == "csv":
                sys.stdout.write(render_csv(phrase))
            else:
                import json
                sys.stdout.write(json.dumps(phrase.to_dict(), indent=2) + "\n")
            return 0
        if cmd == "analyze":
            phrase = load_phrase(args.path)
            report = analyze_phrase(phrase)
            if args.format == "json":
                output = render_json(report)
            elif args.format == "csv":
                output = render_csv(phrase)
            else:
                output = render_text(report)
            _emit(output, args.output)
            return 0
        if cmd == "card":
            output = rehearsal_card(analyze_phrase(load_phrase(args.path)))
            _emit(output, args.output)
            return 0
        if cmd == "explain":
            print(_explain(args.topic))
            return 0
        parser.print_help()
        return 0
    except Exception as exc:  # deliberate CLI boundary
        print(f"motif: error: {exc}", file=sys.stderr)
        return 2


def _emit(text: str, output: str | None) -> None:
    if output:
        Path(output).write_text(text)
        print(f"Wrote {output}")
    else:
        sys.stdout.write(text)


def _explain(topic: str) -> str:
    if topic == "fields":
        return """Beat fields:
- weight: strong or light
- time: sudden or sustained
- space: direct or indirect
- flow: bound or free
- level: low, middle, high
- reach: near, mid, far
- initiation: body part that begins the action
- recovery: none, settle, rebound, suspension, breath
"""
    if topic == "feelings":
        return """Feeling hints:
- open/triumphant/wild usually need at least one far-reach gesture.
- tender/gentle/intimate often benefit from light, sustained, indirect, or free qualities.
- urgent/frantic/fierce usually need a sudden or bound interruption.
Deliberate contrast is allowed; Motif flags likely mismatches, not rules you must obey.
"""
    return """Eight effort actions:
- punch: strong + sudden + direct
- glide: light + sustained + direct
- dab: light + sudden + direct
- float: light + sustained + indirect
- slash: strong + sudden + indirect
- press: strong + sustained + direct
- flick: light + sudden + indirect
- wring: strong + sustained + indirect
"""


if __name__ == "__main__":
    raise SystemExit(main())
