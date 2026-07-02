from __future__ import annotations

import argparse
import sys

from converter_app.conversion import ConversionError, convert_file
from converter_app.ui import run_ui


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Konwersja plikow miedzy formatami JSON, YAML i XML.",
        usage="%(prog)s pathFile1.x pathFile2.y",
    )
    parser.add_argument("input", nargs="?", help="Sciezka do pliku wejsciowego")
    parser.add_argument("output", nargs="?", help="Sciezka do pliku wyjsciowego")
    parser.add_argument(
        "--ui",
        action="store_true",
        help="Uruchamia graficzny interfejs uzytkownika (Tkinter)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.ui:
        run_ui()
        return 0

    if not args.input or not args.output:
        parser.print_help()
        return 2

    try:
        convert_file(args.input, args.output)
        print(f"Konwersja zakonczona. Zapisano plik: {args.output}")
        return 0
    except ConversionError as exc:
        print(f"Blad: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
