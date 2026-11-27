"""Find secret candidates in source text, with the code context the scorer uses as its prompt."""
from __future__ import annotations

import re
from dataclasses import dataclass

CONTEXT_LINES = 20
QUOTED = re.compile(r"""(["'`])([^"'`\s\\]{8,200})\1""")
# Unquoted values in .env / YAML / INI under a secret-looking key; the newline closes them.
UNQUOTED = re.compile(r"""(?i)^\s*[\w.-]*(key|secret|token|pass|pwd|auth|cred)[\w.-]*\s*[:=]\s*([^\s"'`#]{8,200})\s*$""")


@dataclass
class Candidate:
    line: int        # 1-based
    text: str
    prefix: str      # up to CONTEXT_LINES lines before, through the opening delimiter
    closing: str     # closing quote, or "\n" for unquoted values


def mixed(s: str) -> bool:
    """Cheap prefilter before the model: at least two character classes and no path/URL shape."""
    classes = sum(bool(re.search(p, s)) for p in (r"[a-z]", r"[A-Z]", r"\d", r"[^\w]"))
    return classes >= 2 and not re.match(r"^(https?://|/|\./|\.\./)", s)


def extract(source: str) -> list[Candidate]:
    lines = source.splitlines(keepends=True)
    out = []
    for i, line in enumerate(lines):
        before = "".join(lines[max(0, i - CONTEXT_LINES): i])
        m = UNQUOTED.match(line.rstrip("\r\n"))
        if m:
            out.append(Candidate(i + 1, m.group(2), before + line[: m.start(2)], "\n"))
            continue
        for m in QUOTED.finditer(line):
            out.append(Candidate(i + 1, m.group(2), before + line[: m.start(2)], m.group(1)))
    return out
