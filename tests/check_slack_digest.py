"""Build the Slack digest without sending it.

Runs slack_digest.py unchanged, with requests.post replaced by a stub that
records the payload, so no webhook is ever called. Checks the message for the
committed icp_profile.json and for a different company name.

Run from the repository root after GTM_Intel.py has written out/:
    python tests/check_slack_digest.py
"""
import json
import os
import runpy
import shutil
import tempfile
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "slack_digest.py"


class _FakeResponse:
    def raise_for_status(self):
        pass


def build_message(workdir: Path) -> str:
    """Run slack_digest.py in workdir and return the text it would post."""
    sent = []

    def fake_post(url, **kwargs):
        sent.append(kwargs["json"])
        return _FakeResponse()

    real_post = requests.post
    old_cwd = os.getcwd()
    old_hook = os.environ.get("SLACK_WEBHOOK_URL")
    requests.post = fake_post
    os.environ["SLACK_WEBHOOK_URL"] = "https://hooks.slack.invalid/ci-dry-run"
    try:
        os.chdir(workdir)
        runpy.run_path(str(SCRIPT), run_name="__main__")
    finally:
        os.chdir(old_cwd)
        requests.post = real_post
        if old_hook is None:
            os.environ.pop("SLACK_WEBHOOK_URL", None)
        else:
            os.environ["SLACK_WEBHOOK_URL"] = old_hook

    assert len(sent) == 1, f"expected one post, got {len(sent)}"
    return sent[0]["text"]


def check(text: str, company: str) -> None:
    lines = text.split("\n")
    expected = f":newspaper: *GTM Intel — {company} (daily)*"
    assert lines[0] == expected, f"header {lines[0]!r} != {expected!r}"
    assert any(l.startswith("_Top categories:_ ") for l in lines), "no top-categories line"
    bullets = [l for l in lines if l.startswith("• ")]
    assert 1 <= len(bullets) <= 3, f"expected 1-3 signal bullets, got {len(bullets)}"


# 1. The committed profile ("Revolut (Global)") keeps the original header.
text = build_message(ROOT)
check(text, "Revolut")
print(text)

# 2. Another company in icp_profile.json changes the header.
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    shutil.copytree(ROOT / "out", tmp / "out")
    profile = json.loads((ROOT / "icp_profile.json").read_text(encoding="utf-8"))
    profile["company"] = "Acme Corp (EMEA)"
    (tmp / "icp_profile.json").write_text(json.dumps(profile), encoding="utf-8")
    check(build_message(tmp), "Acme Corp")

print("\nSlack digest dry run OK: header follows icp_profile.json; nothing was sent.")
