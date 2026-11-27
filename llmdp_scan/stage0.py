"""Stage 0: decide without the model. Known provider formats flag; placeholders reject."""
from __future__ import annotations

import re

PROVIDERS = {
    "aws_access_key": r"(AKIA|ASIA)[0-9A-Z]{16}",
    "github_token": r"(ghp|gho|ghu|ghs|ghr)_[0-9A-Za-z]{36}|github_pat_[0-9A-Za-z_]{82}",
    "gitlab_token": r"glpat-[0-9A-Za-z_-]{20}",
    "slack_token": r"xox[abprs]-[0-9A-Za-z-]{10,}",
    "stripe_live": r"(sk|rk)_live_[0-9A-Za-z]{24,}",
    "google_api_key": r"AIza[0-9A-Za-z_-]{35}",
    "openai_key": r"sk-(proj-)?[0-9A-Za-z_-]{40,}",
    "anthropic_key": r"sk-ant-[0-9A-Za-z_-]{80,}",
    "sendgrid_key": r"SG\.[0-9A-Za-z_-]{22}\.[0-9A-Za-z_-]{43}",
    "twilio_key": r"SK[0-9a-f]{32}",
    "npm_token": r"npm_[0-9A-Za-z]{36}",
    "private_key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*",
    "jwt": r"eyJ[0-9A-Za-z_-]{10,}\.eyJ[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,}",
}
_PROVIDERS = [(name, re.compile(p, re.S)) for name, p in PROVIDERS.items()]

PLACEHOLDER_WORDS = {
    "changeme", "change_me", "replaceme", "replace_me", "password", "secret", "token", "apikey",
    "api_key", "example", "sample", "dummy", "placeholder", "redacted", "removed", "null", "none",
    "undefined", "todo", "fixme", "notset", "not_set", "default", "letmein", "hunter2",
}
_PLACEHOLDER = re.compile(
    r"""^(
        (.)\2{5,}                                  # xxxxxx, 000000, ******
      | <[^<>]+> | \[[^\[\]]+\] | \$\{[^}]+\} | \$[A-Z_]{3,} | \{\{.+\}\} | %\(?\w*\)?s   # templates
      | .*(your|my|insert|enter|put|replace)[_ -]?.*(here|key|token|secret|password).*
      | .*(_test_|_example|example_|-example|test-key|fake|dummy|sample|placeholder).*
    )$""",
    re.I | re.X,
)


def stage0(s: str) -> tuple[str, str] | None:
    """('flag', provider) | ('skip', 'placeholder') | None when the model must decide."""
    for name, rx in _PROVIDERS:
        if rx.fullmatch(s):
            return "flag", name
    if s.lower().strip("_-.") in PLACEHOLDER_WORDS or _PLACEHOLDER.match(s):
        return "skip", "placeholder"
    return None
