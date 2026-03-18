import argparse

from detect_drift import detect_drift
from display_case import display_case
from load_examples import load_examples
from style_text import should_use_color


def main() -> None:
    parser = argparse.ArgumentParser(description="Display LLOYD Frame Bridge examples.")
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable ANSI color output.",
    )
    args = parser.parse_args()

    use_color = should_use_color(force_plain=args.no_color)
    examples = load_examples()

    for index, example in enumerate(examples):
        if index > 0:
            print()

        display_case(detect_drift(example), use_color=use_color)


if __name__ == "__main__":
    main()
