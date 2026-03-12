from pathlib import Path

from playwright.sync_api import sync_playwright


class PortalSubmissionResult:
    def __init__(self, success: bool, message: str) -> None:
        self.success = success
        self.message = message


def submit_filing(portal_path: str, revenue: float, tax_due: float) -> PortalSubmissionResult:
    """
    Simple synchronous Playwright automation against local demo portals.
    """
    html_path = Path(portal_path).resolve()
    if not html_path.exists():
        return PortalSubmissionResult(False, f"Portal not found at {html_path}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()
        page.goto(html_path.as_uri())

        page.fill("#revenue_field", str(revenue))
        page.fill("#tax_field", str(tax_due))
        page.click("#submit_btn")

        page.wait_for_timeout(1000)

        if "confirmation" in page.url.lower():
            browser.close()
            return PortalSubmissionResult(True, "Confirmation page reached")

        browser.close()
        return PortalSubmissionResult(False, "Confirmation page not detected")

