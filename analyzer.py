"""Password strength analyzer: entropy estimate plus common-weakness checks."""
from dataclasses import dataclass, field
import math
import string

COMMON_PASSWORDS = {
    "password", "123456", "123456789", "qwerty", "abc123", "letmein",
    "admin", "welcome", "iloveyou", "monkey", "dragon", "football",
    "password1", "111111", "12345678", "passw0rd",
}
KEYBOARD_RUNS = ("qwerty", "asdf", "zxcv", "1234", "abcd")


@dataclass
class Result:
    entropy_bits: float
    score: int  # 0 (very weak) to 4 (strong)
    label: str
    issues: list = field(default_factory=list)


def _pool_size(password: str) -> int:
    pool = 0
    if any(c in string.ascii_lowercase for c in password):
        pool += 26
    if any(c in string.ascii_uppercase for c in password):
        pool += 26
    if any(c in string.digits for c in password):
        pool += 10
    if any(c in string.punctuation for c in password):
        pool += len(string.punctuation)
    if any(c not in string.printable for c in password):
        pool += 100
    return pool


def entropy_bits(password: str) -> float:
    """Upper-bound entropy estimate: length * log2(character pool size)."""
    if not password:
        return 0.0
    return len(password) * math.log2(_pool_size(password))


def find_issues(password: str) -> list:
    issues = []
    lowered = password.lower()
    if len(password) < 8:
        issues.append("shorter than 8 characters")
    if lowered in COMMON_PASSWORDS:
        issues.append("appears in common password list")
    if any(run in lowered for run in KEYBOARD_RUNS):
        issues.append("contains a keyboard or sequential run")
    if len(set(password)) <= max(1, len(password) // 3):
        issues.append("too many repeated characters")
    return issues


def analyze(password: str) -> Result:
    bits = entropy_bits(password)
    issues = find_issues(password)
    if bits < 28:
        score = 0
    elif bits < 36:
        score = 1
    elif bits < 60:
        score = 2
    elif bits < 80:
        score = 3
    else:
        score = 4
    if issues:
        score = max(0, score - len(issues))
    labels = ["very weak", "weak", "fair", "good", "strong"]
    return Result(round(bits, 1), score, labels[score], issues)
