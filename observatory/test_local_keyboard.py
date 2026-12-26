"""Inspect a real finite recording in the offline local viewer."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from playwright.sync_api import expect, sync_playwright


def main():
    root = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as directory, sync_playwright() as api:
        recording = Path(directory) / "replay.json"
        with recording.open("wb") as output:
            subprocess.run([sys.executable, "-m", "life.finite_demo", "--reset"],
                           cwd=root, stdout=output, check=True, timeout=10)
        data = json.loads(recording.read_bytes())
        browser = api.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"))
        page = browser.new_page()
        page.context.set_offline(True)
        page.goto((root / "observatory/index.html").as_uri())
        picker = page.get_by_label("Open local replay")
        picker.set_input_files(recording)
        timeline = page.get_by_label("Inspect tick")
        expect(timeline).to_be_enabled()
        timeline.focus()
        for key, index in (("Home", 0), ("ArrowRight", 1), ("End", 31),
                           ("ArrowRight", 31), ("ArrowLeft", 30), ("Home", 0)):
            timeline.press(key)
            expect(timeline).to_have_value(str(index))
            event = data["events"][index]
            assert json.loads(page.locator("#event").text_content()) == event
            msg = event["sent"]
            report = f"reported {msg['kind']} in cell {msg['cell']}" if msg else "stayed silent"
            expect(page.locator("#decision")).to_contain_text(f"{event['sender']} {report}")
        data["checkpoint"]["seed"] += 1
        picker.set_input_files({"name": "invalid.json", "mimeType": "application/json",
                                "buffer": json.dumps(data).encode()})
        expect(timeline).to_be_disabled()
        expect(page.locator("#decision")).to_be_empty()
        print("PASS: offline file selection, six keyboard positions, reports and invalid replacement",
              browser.version)
        browser.close()


if __name__ == "__main__":
    main()
