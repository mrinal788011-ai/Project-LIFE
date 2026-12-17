"""Offline Chromium acceptance check. Requires Playwright and system Chromium."""
import shutil
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def main():
    snapshot = Path(__file__).resolve().parents[1] / "docs" / "index.html"
    with sync_playwright() as api:
        browser = api.chromium.launch(executable_path=shutil.which("chromium"))
        page = browser.new_page()
        page.context.set_offline(True)
        page.goto(snapshot.as_uri())
        recording = page.locator("#recording")
        recording.focus()
        recording.press("End")
        expect(recording.locator("option:checked")).to_have_text("Mixed sender pair")
        timeline = page.locator("#timeline")
        timeline.focus()
        for key, index, sender in (("Home", 0, "Adam"), ("ArrowRight", 1, "Eve"),
                                   ("End", 31, "Eve"), ("ArrowRight", 31, "Eve"),
                                   ("ArrowLeft", 30, "Adam"), ("Home", 0, "Adam")):
            timeline.press(key)
            expect(timeline).to_have_value(str(index))
            expect(page.locator("#prior")).to_contain_text(sender)
            expect(page.locator('#ticks [aria-current="step"]')).to_have_count(1)
            expect(page.locator("#ticks button").nth(index)).to_have_attribute("aria-current", "step")
        print("PASS: offline keyboard selection, six timeline checks and sender inspection", browser.version)
        browser.close()


if __name__ == "__main__":
    main()
