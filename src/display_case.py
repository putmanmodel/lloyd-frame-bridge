from textwrap import fill

from style_text import color_risk, colorize, CYAN, MAGENTA


LINE_WIDTH = 88
INDENT = "  "
REWRITE_REGISTERS = ("plainspoken", "symbolic", "technical")
CASE_SEPARATOR = "=" * LINE_WIDTH
SECTION_SEPARATOR = "-" * LINE_WIDTH
REWRITE_LABEL_WIDTH = max(len(register) for register in REWRITE_REGISTERS)


def _format_block(label: str, value: str) -> str:
    wrapped = fill(
        str(value),
        width=LINE_WIDTH,
        initial_indent=f"{label}: ",
        subsequent_indent=" " * (len(label) + 2),
    )
    return wrapped


def _format_list(label: str, values: list[str]) -> str:
    rendered = ", ".join(values) if values else "None"
    return _format_block(label, rendered)


def _format_section_header(title: str, use_color: bool) -> str:
    return colorize(title, color=MAGENTA, bold=True, enabled=use_color)


def _format_rewrites(rewrites: dict[str, str], use_color: bool) -> str:
    lines = [_format_section_header("[Rewrites]", use_color), SECTION_SEPARATOR]

    for register in REWRITE_REGISTERS:
        if register not in rewrites:
            continue

        lines.append(
            fill(
                rewrites[register],
                width=LINE_WIDTH,
                initial_indent=f"{INDENT}{register.ljust(REWRITE_LABEL_WIDTH)} | ",
                subsequent_indent=f"{INDENT}{' ' * REWRITE_LABEL_WIDTH} | ",
            )
        )

    for register, rewrite in rewrites.items():
        if register in REWRITE_REGISTERS:
            continue

        label_width = max(REWRITE_LABEL_WIDTH, len(register))
        lines.append(
            fill(
                rewrite,
                width=LINE_WIDTH,
                initial_indent=f"{INDENT}{register.ljust(label_width)} | ",
                subsequent_indent=f"{INDENT}{' ' * label_width} | ",
            )
        )

    return "\n".join(lines)


def format_case(example: dict, use_color: bool = False) -> str:
    risk_text = color_risk(example["adjusted_risk"].upper(), example["adjusted_risk"], use_color)
    final_labels = colorize(
        ", ".join(example["final_drift_labels"]) if example["final_drift_labels"] else "None",
        bold=True,
        enabled=use_color,
    )

    sections = [
        colorize(CASE_SEPARATOR, color=CYAN, enabled=use_color),
        colorize(f"Case {example['id']}  |  Risk: {risk_text}", color=CYAN, bold=True, enabled=use_color),
        colorize(CASE_SEPARATOR, color=CYAN, enabled=use_color),
        _format_section_header("[Summary]", use_color),
        SECTION_SEPARATOR,
        fill(example["summary"], width=LINE_WIDTH),
        SECTION_SEPARATOR,
        _format_section_header("[Original]", use_color),
        SECTION_SEPARATOR,
        _format_block("Original utterance", example["utterance_original"]),
        _format_block("Source register", example["source_register"]),
        _format_block("Listener baseline", example["listener_baseline"]),
        _format_block("Likely misread", example["likely_misread"]),
        SECTION_SEPARATOR,
        _format_section_header("[Interpretation Drift]", use_color),
        SECTION_SEPARATOR,
        _format_list("Original labels", example["original_drift_labels"]),
        _format_list("Inferred labels", example["inferred_drift_labels"]),
        _format_block("Final labels", final_labels),
        _format_block("Adjusted risk", example["adjusted_risk"]),
        _format_block("Rationale", example["rationale"]),
        SECTION_SEPARATOR,
        _format_rewrites(example["rewrites"], use_color),
    ]
    return "\n".join(sections)


def display_case(example: dict, use_color: bool = False) -> None:
    print(format_case(example, use_color=use_color))
