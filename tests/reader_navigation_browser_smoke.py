"""Real Chromium smoke: member identity persists across HTML anchor navigation."""
import re
from playwright.sync_api import sync_playwright, expect


def run():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(
            headless=True, args=["--no-sandbox", "--disable-dev-shm-usage"]
        )
        try:
            page = browser.new_page()
            page.goto("http://127.0.0.1:8515/?page=briefings",
                      wait_until="domcontentloaded", timeout=60000)
            expect(page.get_by_text("READER PAGE: briefings")).to_be_visible(
                timeout=30000
            )
            before = page.get_by_text(re.compile(r"MEMBER SESSION: [0-9a-f-]{36}"))
            expect(before).to_be_visible()
            identity = before.inner_text().split(": ", 1)[1]
            for target_id, route in [
                ("smoke-briefing-a", "briefing"),
                ("smoke-catalog", "briefings"),
                ("smoke-briefing-b", "briefing"),
                ("smoke-renewal-record", "briefing"),
                ("smoke-library", "readers"),
                ("smoke-advisory-account", "advisory-access"),
                ("smoke-branded-advisory", "advisory-access"),
                ("smoke-rollout-public", "advisory-rollout"),
                ("smoke-branded-home", "home"),
            ]:
                page.locator("#" + target_id).click()
                expect(page.get_by_text("READER PAGE: " + route)).to_be_visible(
                    timeout=20000
                )
                if target_id == "smoke-renewal-record":
                    expect(page.get_by_text("WORKSHEET ROUTE: 1")).to_be_visible()
                now = page.get_by_text(re.compile(r"MEMBER SESSION: [0-9a-f-]{36}"))
                expect(now).to_have_text("MEMBER SESSION: " + identity)
                print(target_id, route, "session retained")
            for width in (1280, 820, 390):
                page.set_viewport_size({"width":width,"height":900})
                for target, route, view in (
                    ("studio","work-value-loop",""),("learn","work-value-loop","learn"),
                    ("approach","work-value-loop","approach"),("assess","work-value-demo","assess"),
                    ("handbook","work-value-demo","guide"),("case","work-value-demo",""),
                    ("workspace","readers",""),("workspace-home","readers","home"),
                ):
                    page.locator("#smoke-"+target).click()
                    expect(page.get_by_text("READER PAGE: "+route,exact=True)).to_be_visible(timeout=20000)
                    expect(page.get_by_text("STUDIO VIEW: "+(view or "(none)"),exact=True)).to_be_visible(timeout=20000)
                    expect(page.get_by_text("MEMBER SESSION: "+identity,exact=True)).to_be_visible()
                    if target=="workspace":
                        expect(page.get_by_text("DRAFT: Synthetic round-trip",exact=True)).to_be_visible()
                # Cancelling departure from an editor must retain its route.
                page.once("dialog",lambda d:d.dismiss())
                page.locator("#smoke-studio").click()
                expect(page.get_by_text("Synthetic editor marker",exact=True)).to_be_visible()
                page.once("dialog",lambda d:d.accept())
                page.locator("#smoke-studio").click()
                expect(page.get_by_text("READER PAGE: work-value-loop",exact=True)).to_be_visible(timeout=20000)
                for target in ("newsletter","presence","cv"):
                    page.locator("#smoke-"+target).click()
                    expect(page.get_by_text("READER PAGE: "+target,exact=True)).to_be_visible(timeout=20000)
                    expect(page.get_by_text("MEMBER SESSION: "+identity,exact=True)).to_be_visible()
                print("Studio round trips retained session at width",width)
        finally:
            browser.close()


if __name__ == "__main__":
    run()
