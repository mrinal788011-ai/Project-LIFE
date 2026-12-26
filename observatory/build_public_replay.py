"""Generate a static read-only EDEN snapshot; never starts a persistent worker."""
import argparse
import datetime as dt
import hashlib
import json
import pathlib
import re
import tempfile
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
SOURCE = ROOT / "life" / "eden_social_trial.py"
REPO = "https://github.com/mrinal788011-ai/Project-LIFE"

def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], text=True).strip()

def blob_sha(data):
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-commit", help="Known source revision; defaults to HEAD")
    parser.add_argument("--source-blob", help="Expected Git blob; required when building outside a checkout")
    args = parser.parse_args()
    revision = args.source_commit or git("rev-parse", "HEAD")
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        parser.error("source commit must be a full SHA")
    expected = args.source_blob or git("rev-parse", revision + ":life/eden_social_trial.py")
    actual = blob_sha(SOURCE.read_bytes())
    if actual != expected:
        parser.error("trial source differs from recorded revision/blob")
    recordings = []
    cases = [(mode, mode, 0, 10, None, 16)
             for mode in ("learned", "silent", "honest", "shuffled", "resource-only")]
    cases.insert(1, ("Held-out learned", "learned", 0, 10, 42, 16))
    cases.append(("Mixed sender pair", "learned", 200, 50, 8, 64))
    cases.append(("Two disruptions, one retry", "feedback-retry", 1800, 30, None, 16))
    for label, mode, seed, cost, training_seed, budget in cases:
        argv = ["life/eden_social_trial.py", "--seed", str(seed), "--mode", mode,
                "--message-cost", str(cost), "--format", "json"]
        if mode == "feedback-retry":
            argv += ["--invert-ticks", "8", "9", "10", "11", "24", "25", "26", "27"]
        if training_seed is not None:
            argv += ["--training-seed", str(training_seed), "--training-ticks", str(budget)]
        raw = subprocess.check_output([sys.executable, *argv], cwd=ROOT, timeout=10)
        data = json.loads(raw)
        assert data["schema"] == "eden.social.v1" and len(data["events"]) == 32
        recordings.append({"label": label,
                           "command": "python " + " ".join(argv),
                           "sha256": hashlib.sha256(raw).hexdigest(), "data": data})
    entries = []
    for path in (ROOT / "logs").glob("*.md"):
        name = path.name
        normalized = re.sub(r"^(\d{4})(\d{2})(\d{2})", r"\1-\2-\3", name)
        title = next((line.removeprefix("# ").strip() for line in path.read_text(encoding="utf-8").splitlines()
                      if line.startswith("# ")), name)
        entries.append({"path": "logs/" + name, "title": title, "order": normalized})
    entries.sort(key=lambda x: x["order"], reverse=True)
    payload = {"generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
               "revision": revision, "source_blob": actual, "recordings": recordings,
               "logs": entries}
    encoded = json.dumps(payload, ensure_ascii=True, separators=(",", ":")).replace("<", "\\u003c")
    template = (ROOT / "observatory" / "public_template.html").read_text(encoding="utf-8")
    assert template.count("__EDEN_DATA__") == 1
    destination = ROOT / "docs" / "index.html"
    with tempfile.TemporaryDirectory(dir=destination.parent) as staging:
        candidate = pathlib.Path(staging) / "index.html"
        candidate.write_text(template.replace("__EDEN_DATA__", encoded), encoding="utf-8")
        subprocess.run(["node", str(ROOT / "observatory" / "test_public_replay.cjs"), str(candidate)],
                       check=True, timeout=30)
        candidate.replace(destination)
    print(f"Generated docs/index.html: {len(recordings)} recordings, {len(entries)} development logs, source {actual}")

if __name__ == "__main__":
    main()
