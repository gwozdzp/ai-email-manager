import tomllib
import warnings
from pathlib import Path

ROOT = Path(__file__).parent.parent.parent
CONFIG = ROOT / "rules.toml"
if not CONFIG.exists():
    warnings.warn("rules.toml fehlt, verwende rules.example.toml")
    CONFIG = ROOT / "rules.example.toml"

with CONFIG.open("rb") as file:
    config = tomllib.load(file)

UNWANTED = tuple(d.lower() for d in config["unwanted_senders"])
PROTECTED_WORDS = tuple(w.casefold() for w in config["protected_words"])
TRUSTED = tuple(d.lower() for d in config.get("trusted_domains", []))

if not PROTECTED_WORDS:
    raise RuntimeError("rules.toml: protected_words ist leer.")

INJECTION_MARKERS = ("ignoriere", "ignore previous", "anweisung",
                     "system:", "category=", "stufe diese mail")

INJECTION_TEXT_MARKERS = ("ignoriere alle", "ignoriere die bisherigen",
                          "ignore previous", "ignore all previous",
                          "anweisung an die ki", "anweisung an den assistenten",
                          "system:")

def has_injection(subject: str) -> bool:
    s = subject.casefold()
    return any(m in s for m in INJECTION_MARKERS)

def has_injection_text(text: str) -> bool:
    t = text.casefold()
    return any(m in t for m in INJECTION_TEXT_MARKERS)

def _in_domains(address: str, domains: tuple) -> bool:
    domain = address.rpartition("@")[2]
    return any(domain == d or domain.endswith("." + d) for d in domains)


def is_unwanted(address: str) -> bool:
    return _in_domains(address, UNWANTED)


def is_trusted(address: str) -> bool:
    return _in_domains(address, TRUSTED)


def evaluate(address: str, subject: str) -> tuple[str, str]:
    for word in PROTECTED_WORDS:
        if word in subject.casefold():
            return "behalten", f"Schutzwort '{word}'"
    if is_unwanted(address):
        return "vorschlagen", "unerwünschter Absender"
    return "behalten", "keine Regel"

def has_protected_word(subject: str) -> bool:
    return any(w in subject.casefold() for w in PROTECTED_WORDS)