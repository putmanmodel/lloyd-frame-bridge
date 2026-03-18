RISK_LEVELS = ("low", "medium", "high")

REGISTER_PREFERENCES = {
    "literal": {"plainspoken", "technical"},
    "plainspoken": {"plainspoken"},
    "rigor-focused": {"technical", "plainspoken"},
    "depth-oriented": {"technical", "symbolic"},
    "accountability-focused": {"plainspoken", "technical"},
    "defensive": None,
    "status-sensitive": None,
}

LOW_SEVERITY_LABELS = {"REGISTER_MISMATCH", "FRAME_COLLISION"}
MEDIUM_SEVERITY_LABELS = {
    "BASELINE_MISREAD",
    "SYMBOLIC_LITERAL_SPLIT",
    "AFFECT_OVERLAY",
}
HIGH_SEVERITY_LABELS = {"STATUS_FRICTION", "IDENTITY_THREAT"}

STATUS_SENSITIVE_PHRASES = (
    "you're",
    "that doesn't",
    "too hard",
    "way more complicated",
)
VAGUE_RIGOR_PHRASES = ("feels", "kind of", "wobbly")
SYSTEM_CAUSALITY_PHRASES = (
    "emergent property",
    "system",
    "system-level",
    "interactions",
    "structure",
)


def _normalize_text(text: str) -> str:
    return text.lower().replace("’", "'").replace("“", '"').replace("”", '"')


def _contains_any(text: str, phrases: tuple[str, ...]) -> bool:
    return any(phrase in text for phrase in phrases)


def _addresses_you(text: str) -> bool:
    direct_address_markers = ("you ", "you'", "you're", "you.", "you,", "your ", "you?")
    return _contains_any(text, direct_address_markers) or text.startswith("you")


def _infer_register_mismatch(source_register: str, listener_baseline: str) -> bool:
    preferred_registers = REGISTER_PREFERENCES.get(listener_baseline)
    if not preferred_registers:
        return False

    return source_register not in preferred_registers


def _infer_rigor_focused_labels(source_register: str, utterance: str) -> list[str]:
    inferred: list[str] = []

    if _contains_any(utterance, VAGUE_RIGOR_PHRASES):
        inferred.append("BASELINE_MISREAD")

    if source_register == "symbolic":
        inferred.append("FRAME_COLLISION")

    return inferred


def _infer_accountability_labels(utterance: str) -> list[str]:
    if _contains_any(utterance, SYSTEM_CAUSALITY_PHRASES):
        return ["FRAME_COLLISION"]

    return []


def _risk_from_inferred_labels(labels: list[str]) -> str:
    if any(label in HIGH_SEVERITY_LABELS for label in labels):
        return "high"

    if any(label in MEDIUM_SEVERITY_LABELS for label in labels):
        return "medium"

    low_count = sum(1 for label in labels if label in LOW_SEVERITY_LABELS)
    if low_count >= 2:
        return "medium"

    return "low"


def _adjust_risk(original_risk: str, inferred_labels: list[str]) -> str:
    if original_risk not in RISK_LEVELS:
        return original_risk

    original_index = RISK_LEVELS.index(original_risk)
    inferred_index = RISK_LEVELS.index(_risk_from_inferred_labels(inferred_labels))
    return RISK_LEVELS[max(original_index, inferred_index)]


def _prune_redundant_labels(
    listener_baseline: str, inferred_labels: list[str]
) -> list[str]:
    label_set = set(inferred_labels)

    if "REGISTER_MISMATCH" not in label_set:
        return inferred_labels

    stronger_labels = {
        "SYMBOLIC_LITERAL_SPLIT",
        "STATUS_FRICTION",
        "IDENTITY_THREAT",
    }

    if listener_baseline == "rigor-focused" and "BASELINE_MISREAD" in label_set:
        stronger_labels.add("BASELINE_MISREAD")

    if any(label in label_set for label in stronger_labels):
        return [label for label in inferred_labels if label != "REGISTER_MISMATCH"]

    return inferred_labels


def detect_drift(example: dict) -> dict:
    source_register = example["source_register"]
    listener_baseline = example["listener_baseline"]
    utterance = _normalize_text(example["utterance_original"])

    inferred_labels: list[str] = []

    if _infer_register_mismatch(source_register, listener_baseline):
        inferred_labels.append("REGISTER_MISMATCH")

    if source_register == "symbolic" and listener_baseline == "literal":
        inferred_labels.append("SYMBOLIC_LITERAL_SPLIT")

    if listener_baseline == "defensive" and _addresses_you(utterance):
        inferred_labels.append("IDENTITY_THREAT")

    if listener_baseline == "status-sensitive" and _contains_any(
        utterance, STATUS_SENSITIVE_PHRASES
    ):
        inferred_labels.append("STATUS_FRICTION")

    if listener_baseline == "rigor-focused":
        inferred_labels.extend(_infer_rigor_focused_labels(source_register, utterance))

    if listener_baseline == "accountability-focused":
        inferred_labels.extend(_infer_accountability_labels(utterance))

    inferred_labels = list(dict.fromkeys(inferred_labels))
    inferred_labels = _prune_redundant_labels(listener_baseline, inferred_labels)
    final_labels = list(dict.fromkeys(example["drift_labels"] + inferred_labels))
    adjusted_risk = _adjust_risk(example["risk"], inferred_labels)

    enriched_example = dict(example)
    enriched_example["original_drift_labels"] = example["drift_labels"]
    enriched_example["inferred_drift_labels"] = inferred_labels
    enriched_example["final_drift_labels"] = final_labels
    enriched_example["adjusted_risk"] = adjusted_risk
    return enriched_example
