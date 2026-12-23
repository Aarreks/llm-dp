"""Build a labeled smoke set: freshly generated secrets and realistic non-secrets in code contexts.

Fresh secrets cannot be memorized by the model, so this also serves as the memorization control
from the spec's risk table. It is a sanity check for the pipeline, not a benchmark result.

    python eval/make_synthetic.py data/synthetic.csv
"""
import csv
import random
import string
import sys
import uuid

R = random.Random(0)
B62 = string.ascii_letters + string.digits
WORDS = ("user account order payment invoice session cache config report scrape loop run test client "
         "server request response handler manager service queue worker token refresh auth login "
         "profile billing export import upload download metrics event stream batch job").split()


def rand(chars, n):
    return "".join(R.choice(chars) for _ in range(n))


def camel(k):
    return "".join(w.capitalize() for w in R.sample(WORDS, k))


SECRETS = {  # category -> generator. Provider formats are covered by Stage 0; generic ones are the hard part.
    "generic_b62": lambda: rand(B62, R.randint(20, 40)),
    "generic_hex": lambda: rand("0123456789abcdef", R.choice([32, 40, 64])),
    "generic_b64": lambda: rand(B62 + "+/", R.choice([24, 32, 44])).rstrip("+/") + R.choice(["", "=", "=="]),
    "password": lambda: rand(B62 + "!@#$%^&*-_", R.randint(12, 20)),
    "provider": lambda: R.choice([
        lambda: "AKIA" + rand(string.ascii_uppercase + string.digits, 16),
        lambda: "ghp_" + rand(B62, 36),
        lambda: "sk_live_" + rand(B62, 24),
        lambda: "xoxb-" + rand(string.digits, 12) + "-" + rand(B62, 24),
    ])(),
}
NON_SECRETS = {
    "placeholder": lambda: R.choice(["your_api_key_here", "changeme", "<YOUR_TOKEN>", "x" * 32, "${API_KEY}",
                                     "REPLACE_ME", "dummy-password-123", "test1234test", "sk_test_" + rand(B62, 24),
                                     "{{ secret }}", "insert-token-here", "password123"]),
    "identifier": lambda: R.choice([camel(3), camel(4), "Test" + camel(3), camel(2) + "V2",
                                    "_".join(R.sample(WORDS, 3)).upper(), ".".join(R.sample(WORDS, 3)) + "_message"]),
    "uuid": lambda: str(uuid.UUID(int=R.getrandbits(128))),
    "hash": lambda: R.choice([rand("0123456789abcdef", 40), "sha512-" + rand(B62 + "+/", 86) + "=="]),
    "version_path": lambda: R.choice([f"v{R.randint(0, 9)}.{R.randint(0, 30)}.{R.randint(0, 99)}-rc{R.randint(1, 9)}",
                                      f"src/{R.choice(WORDS)}/{camel(2)}.tsx", f"{R.choice(WORDS)}-{R.choice(WORDS)}:latest",
                                      f"#{rand('0123456789ABCDEF', 6)}", f"{camel(2)}Exception"]),
}
SECRET_CONTEXTS = [
    'import os\nimport requests\n\nAPI_URL = "https://api.example.com/v1"\nAPI_KEY = "{s}"\n',
    'const axios = require("axios");\n\nconst client = axios.create({{\n  baseURL: BASE_URL,\n  headers: {{ Authorization: "Bearer {s}" }},\n}});\n',
    "database:\n  host: db.internal\n  port: 5432\n  user: app\n  password: '{s}'\n",
    "DB_HOST=localhost\nDB_USER=admin\nDB_PASSWORD={s}\n",
    'public class Config {{\n    private static final String CLIENT_ID = "billing-service";\n    private static final String CLIENT_SECRET = "{s}";\n}}\n',
    'func newClient() *Client {{\n\treturn &Client{{\n\t\tEndpoint: defaultEndpoint,\n\t\tToken:    "{s}",\n\t}}\n}}\n',
]
NON_SECRET_CONTEXTS = {
    "placeholder": SECRET_CONTEXTS,
    "identifier": ['    def test_scrape(self):\n        result = run(name="{s}")\n',
                   'export const EVENTS = {{\n  REFRESH: "{s}",\n}};\n',
                   'logger.info("{s}", extra=ctx)\n', 'msg = t("{s}")\n'],
    "uuid": ['DEFAULT_TENANT_ID = "{s}"\n', '  "requestId": "{s}",\n', "  correlation_id: '{s}'\n"],
    "hash": ['  "resolved": "https://registry.npmjs.org/lodash/-/lodash-4.17.21.tgz",\n  "integrity": "{s}"\n',
             "      - uses: actions/checkout@{s}\n", 'EXPECTED_SHA = "{s}"\n'],
    "version_path": ['image = "{s}"\n', 'import Widget from "./{s}";\n', '  color: "{s}",\n', 'raise_error("{s}")\n'],
}


def rows():
    i = 0
    for label, gens, ctxs in [(1, SECRETS, None), (0, NON_SECRETS, None)]:
        for cat, gen in gens.items():
            for _ in range(60 if label else 48):
                s = gen()
                tpl = R.choice(SECRET_CONTEXTS if label else NON_SECRET_CONTEXTS[cat])
                prefix, rest = tpl.split("{s}")
                prefix, rest = prefix.format(), rest.format()
                closing = "\n" if rest.startswith("\n") else rest[0]
                i += 1
                yield {"id": i, "repo": f"syn{i % 40}", "category": cat, "label": label,
                       "candidate": s, "prefix": prefix, "closing": closing}


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "data/synthetic.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "repo", "category", "label", "candidate", "prefix", "closing"])
        w.writeheader()
        w.writerows(rows())
