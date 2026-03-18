import sys


RESET = "\033[0m"
BOLD = "\033[1m"
CYAN = "\033[36m"
MAGENTA = "\033[35m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
RED = "\033[31m"

RISK_COLORS = {
    "low": GREEN,
    "medium": YELLOW,
    "high": RED,
}


def should_use_color(force_plain: bool = False) -> bool:
    if force_plain:
        return False

    return sys.stdout.isatty()


def colorize(text: str, color: str = "", bold: bool = False, enabled: bool = False) -> str:
    if not enabled:
        return text

    prefix = ""
    if bold:
        prefix += BOLD
    if color:
        prefix += color

    return f"{prefix}{text}{RESET}"


def color_risk(text: str, risk: str, enabled: bool = False) -> str:
    return colorize(text, color=RISK_COLORS.get(risk.lower(), ""), enabled=enabled)
