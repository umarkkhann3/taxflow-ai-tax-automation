"""
Dynamic portal workflows using a strategy pattern and field mappings.

Fills tax forms from a structured payload; each portal loads its own mapping.
Skips fields not present on the portal. Logs every field filled for observability.
"""

import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from playwright.async_api import Page, async_playwright

from .portal_field_mappings import (
    CALIFORNIA_PORTAL_FIELDS,
    FLORIDA_PORTAL_FIELDS,
    NEWYORK_PORTAL_FIELDS,
    PORTAL_ACTIONS,
    TAX_PAYLOAD_FIELDS,
    TEXAS_PORTAL_FIELDS,
    WASHINGTON_PORTAL_FIELDS,
)

logger = logging.getLogger(__name__)

DEFAULT_RETRIES = 3
RETRY_DELAY_SECONDS = 1.0
FIELD_WAIT_TIMEOUT_MS = 10000

# Payload fields that are monetary/numeric and should be formatted to 2 decimal places
_NUMERIC_FIELDS = frozenset({
    "gross_sales", "taxable_sales", "exempt_sales",
    "shipping_total", "discount_total", "tax_due",
})


def _format_fill_value(field: str, value: Any) -> str:
    """Format value for form input; round floats to 2 decimal places to avoid 158.03912499999998."""
    if field in _NUMERIC_FIELDS and value is not None:
        try:
            n = float(value)
            return f"{n:.2f}"
        except (TypeError, ValueError):
            pass
    if value == "" or value is None:
        return ""
    return str(value).strip()


async def _wait_visible_and_fill(page: Page, selector: str, value: str) -> None:
    """Wait for selector to be visible and interactable, clear the field, then fill with value."""
    locator = page.locator(selector).first
    await locator.wait_for(state="visible", timeout=FIELD_WAIT_TIMEOUT_MS)
    await locator.focus()
    await locator.fill("")
    await locator.fill(str(value))


async def _wait_visible_and_select(page: Page, selector: str, label: str) -> None:
    """Wait for select to be visible then select option by label or value."""
    locator = page.locator(selector).first
    await locator.wait_for(state="visible", timeout=FIELD_WAIT_TIMEOUT_MS)
    try:
        await locator.select_option(label=label)
    except Exception:
        await locator.select_option(value=label)


async def _wait_visible_and_click(page: Page, selector: str) -> None:
    """Wait for selector to be visible and interactable, then click."""
    locator = page.locator(selector).first
    await locator.wait_for(state="visible", timeout=FIELD_WAIT_TIMEOUT_MS)
    await locator.click(timeout=5000)


async def _fill_from_mapping(
    page: Page,
    payload: dict[str, Any],
    field_mapping: dict[str, str],
    log_message: Any = None,
) -> None:
    """
    Dynamically fill form from payload using field_mapping.
    If a portal does not have a field in its mapping, skip it.
    Log every field filled. For filing_period use select_option when possible.
    """
    log_fn = log_message if callable(log_message) else logger.info
    for field in TAX_PAYLOAD_FIELDS:
        selector = field_mapping.get(field)
        if not selector:
            continue
        value = payload.get(field)
        if value is None:
            continue
        value_str = _format_fill_value(field, value)
        if value_str == "" and field not in ("taxpayer_name", "business_id", "city", "state", "zip", "filing_period"):
            value_str = "0.00"
        try:
            if await page.locator(selector).count() == 0:
                continue
        except Exception:
            continue
        try:
            if field == "filing_period":
                await _wait_visible_and_select(page, selector, value_str or "quarterly")
            else:
                await _wait_visible_and_fill(page, selector, value_str or str(value))
            log_fn(f"Filled {field} with value {value_str}")
        except Exception as e:
            logger.debug("Skip field %s (selector %s): %s", field, selector, e)


def _payload_from_legacy(revenue: float, tax_due: float, filing_period: str) -> dict[str, Any]:
    """Build a minimal payload from legacy (revenue, tax_due, filing_period) for backward compat."""
    return {
        "taxpayer_name": "TaxFlow Demo",
        "business_id": "",
        "filing_period": filing_period or "quarterly",
        "gross_sales": revenue,
        "taxable_sales": revenue,
        "exempt_sales": 0,
        "shipping_total": 0,
        "discount_total": 0,
        "tax_due": tax_due,
        "city": "",
        "state": "",
        "zip": "",
    }


def _resolve_portal_url(portal_url: str) -> str:
    """Resolve portal_url to a file:// or http(s):// URL."""
    url = (portal_url or "").strip()
    if url.startswith(("http://", "https://")):
        return url
    backend_root = Path(__file__).resolve().parent.parent.parent
    project_root = backend_root.parent
    path = (project_root / url).resolve()
    if not path.exists():
        raise FileNotFoundError(f"Portal not found: {path}")
    return path.as_uri()


def get_portal_automation(portal_url: str) -> "BasePortalAutomation":
    """Factory: detect portal from URL and return the appropriate automation strategy."""
    u = (portal_url or "").lower()
    if "texas" in u or "texas_portal" in u:
        return TexasPortalAutomation(portal_url)
    if "newyork" in u or "new_york" in u or "newyork_portal" in u:
        return NewYorkPortalAutomation(portal_url)
    if "florida" in u or "florida_portal" in u:
        return FloridaPortalAutomation(portal_url)
    if "washington" in u or "washington_portal" in u:
        return WashingtonPortalAutomation(portal_url)
    return CaliforniaPortalAutomation(portal_url)


class BasePortalAutomation(ABC):
    """Base class for portal-specific automation. Subclasses implement each step and load their mapping."""

    def __init__(self, portal_url: str) -> None:
        self.portal_url = portal_url
        self.resolved_url = _resolve_portal_url(portal_url)
        self.portal_key = "california"

    @abstractmethod
    def _get_field_mapping(self) -> dict[str, str]:
        """Return this portal's field -> selector mapping."""
        pass

    @abstractmethod
    async def login(self, page: Page) -> None:
        pass

    @abstractmethod
    async def navigate_to_filing(self, page: Page) -> None:
        pass

    @abstractmethod
    async def fill_tax_form(self, page: Page, payload: dict[str, Any]) -> None:
        """Fill form from payload using this portal's mapping. Log each field filled."""
        pass

    @abstractmethod
    async def submit_filing(self, page: Page) -> None:
        pass

    @abstractmethod
    async def validate_confirmation(self, page: Page) -> dict[str, Any]:
        pass

    async def run(
        self,
        payload: dict[str, Any] | None = None,
        revenue: float | None = None,
        tax_due: float | None = None,
        filing_period: str = "quarterly",
        headless: bool = False,
        log_callback: Any = None,
    ) -> dict[str, Any]:
        """
        Execute the full workflow with retry.
        If payload is provided, use it; else build from revenue, tax_due, filing_period.
        """
        if payload is None:
            payload = _payload_from_legacy(
                float(revenue or 0),
                float(tax_due or 0),
                filing_period or "quarterly",
            )
        last_error: Exception | None = None
        for attempt in range(DEFAULT_RETRIES):
            try:
                async with async_playwright() as p:
                    browser = await p.chromium.launch(headless=headless)
                    try:
                        page = await browser.new_page()
                        await page.goto(
                            self.resolved_url,
                            wait_until="domcontentloaded",
                            timeout=15000,
                        )
                        await self.login(page)
                        await self.navigate_to_filing(page)
                        await self.fill_tax_form(page, payload)
                        await self.submit_filing(page)
                        result = await self.validate_confirmation(page)
                        confirmation_number = result.get("confirmation_number", "")
                        success = result.get("success", False)
                        return {
                            "status": "success" if success else "failed",
                            "confirmation_number": confirmation_number.strip(),
                            "portal": self.portal_key,
                            "timestamp": datetime.now(timezone.utc).isoformat(),
                        }
                    finally:
                        await browser.close()
            except Exception as e:
                last_error = e
                if attempt < DEFAULT_RETRIES - 1:
                    import asyncio
                    await asyncio.sleep(RETRY_DELAY_SECONDS)
                continue
        return {
            "status": "failed",
            "confirmation_number": "",
            "portal": self.portal_key,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "error": str(last_error) if last_error else "Unknown error after retries",
        }


class CaliforniaPortalAutomation(BasePortalAutomation):
    """Simple vertical form; dynamic fill from mapping."""

    def __init__(self, portal_url: str) -> None:
        super().__init__(portal_url)
        self.portal_key = "california"

    def _get_field_mapping(self) -> dict[str, str]:
        return CALIFORNIA_PORTAL_FIELDS

    async def login(self, page: Page) -> None:
        pass

    async def navigate_to_filing(self, page: Page) -> None:
        pass

    async def fill_tax_form(self, page: Page, payload: dict[str, Any]) -> None:
        await _fill_from_mapping(page, payload, self._get_field_mapping())

    async def submit_filing(self, page: Page) -> None:
        await _wait_visible_and_click(page, PORTAL_ACTIONS["california"]["submit"])

    async def validate_confirmation(self, page: Page) -> dict[str, Any]:
        act = PORTAL_ACTIONS["california"]
        await page.wait_for_selector(act["confirmation_text"], state="visible", timeout=10000)
        text = await page.locator(act["confirmation_text"]).first.text_content()
        success = bool(text and "success" in (text or "").lower())
        conf_id = (await page.locator(act["confirmation_id"]).first.text_content()) or ""
        return {"success": success, "confirmation_number": conf_id}


class TexasPortalAutomation(BasePortalAutomation):
    """Multi-step wizard; dynamic fill on step 3."""

    def __init__(self, portal_url: str) -> None:
        super().__init__(portal_url)
        self.portal_key = "texas"

    def _get_field_mapping(self) -> dict[str, str]:
        return TEXAS_PORTAL_FIELDS

    async def login(self, page: Page) -> None:
        try:
            if await page.locator("#username").count() > 0:
                await _wait_visible_and_fill(page, "#username", "demo")
            if await page.locator("#password").count() > 0:
                await _wait_visible_and_fill(page, "#password", "demo")
            if await page.locator("#login_button").count() > 0:
                await _wait_visible_and_click(page, "#login_button")
        except Exception:
            pass
        await _wait_visible_and_click(page, "#step1_next")

    async def navigate_to_filing(self, page: Page) -> None:
        await _wait_visible_and_click(page, "#step2_next")

    async def fill_tax_form(self, page: Page, payload: dict[str, Any]) -> None:
        await _fill_from_mapping(page, payload, self._get_field_mapping())

    async def submit_filing(self, page: Page) -> None:
        await _wait_visible_and_click(page, PORTAL_ACTIONS["texas"]["submit"])

    async def validate_confirmation(self, page: Page) -> dict[str, Any]:
        act = PORTAL_ACTIONS["texas"]
        await page.wait_for_selector(act["confirmation_text"], state="visible", timeout=10000)
        text = await page.locator(act["confirmation_text"]).first.text_content()
        success = bool(text and "success" in (text or "").lower())
        conf_id = (await page.locator(act["confirmation_id"]).first.text_content()) or ""
        return {"success": success, "confirmation_number": conf_id}


class NewYorkPortalAutomation(BasePortalAutomation):
    """Dashboard with sidebar; dynamic fill after navigating to file form."""

    def __init__(self, portal_url: str) -> None:
        super().__init__(portal_url)
        self.portal_key = "newyork"

    def _get_field_mapping(self) -> dict[str, str]:
        return NEWYORK_PORTAL_FIELDS

    async def login(self, page: Page) -> None:
        pass

    async def navigate_to_filing(self, page: Page) -> None:
        await _wait_visible_and_click(page, 'a[data-page="file"]')

    async def fill_tax_form(self, page: Page, payload: dict[str, Any]) -> None:
        await _fill_from_mapping(page, payload, self._get_field_mapping())

    async def submit_filing(self, page: Page) -> None:
        await _wait_visible_and_click(page, PORTAL_ACTIONS["newyork"]["submit"])

    async def validate_confirmation(self, page: Page) -> dict[str, Any]:
        act = PORTAL_ACTIONS["newyork"]
        await page.wait_for_selector(act["confirmation_text"], state="visible", timeout=10000)
        conf_id = (await page.locator(act["confirmation_id"]).first.text_content()) or ""
        return {"success": True, "confirmation_number": conf_id}


class FloridaPortalAutomation(BasePortalAutomation):
    """Government table-style form; dynamic fill from mapping."""

    def __init__(self, portal_url: str) -> None:
        super().__init__(portal_url)
        self.portal_key = "florida"

    def _get_field_mapping(self) -> dict[str, str]:
        return FLORIDA_PORTAL_FIELDS

    async def login(self, page: Page) -> None:
        pass

    async def navigate_to_filing(self, page: Page) -> None:
        pass

    async def fill_tax_form(self, page: Page, payload: dict[str, Any]) -> None:
        await _fill_from_mapping(page, payload, self._get_field_mapping())

    async def submit_filing(self, page: Page) -> None:
        await _wait_visible_and_click(page, PORTAL_ACTIONS["florida"]["submit"])

    async def validate_confirmation(self, page: Page) -> dict[str, Any]:
        act = PORTAL_ACTIONS["florida"]
        await page.wait_for_selector(act["confirmation_text"], state="visible", timeout=10000)
        conf_id = (await page.locator(act["confirmation_id"]).first.text_content()) or ""
        return {"success": True, "confirmation_number": conf_id}


class WashingtonPortalAutomation(BasePortalAutomation):
    """Dynamic form; use JS helper to set all fields from payload and enable submit."""

    def __init__(self, portal_url: str) -> None:
        super().__init__(portal_url)
        self.portal_key = "washington"

    def _get_field_mapping(self) -> dict[str, str]:
        return WASHINGTON_PORTAL_FIELDS

    async def login(self, page: Page) -> None:
        pass

    async def navigate_to_filing(self, page: Page) -> None:
        pass

    async def fill_tax_form(self, page: Page, payload: dict[str, Any]) -> None:
        await page.locator("#wa_taxpayer_name").wait_for(state="visible", timeout=FIELD_WAIT_TIMEOUT_MS)
        formatted = {k: _format_fill_value(k, v) if v is not None else "" for k, v in payload.items()}
        await page.evaluate(
            """(p) => {
                if (window.enableWashingtonTaxFields) {
                    window.enableWashingtonTaxFields(p);
                }
            }""",
            formatted,
        )
        for field in TAX_PAYLOAD_FIELDS:
            val = formatted.get(field)
            if val is not None and val != "":
                logger.info("Filled %s with value %s", field, val)

    async def submit_filing(self, page: Page) -> None:
        await _wait_visible_and_click(page, PORTAL_ACTIONS["washington"]["submit"])

    async def validate_confirmation(self, page: Page) -> dict[str, Any]:
        act = PORTAL_ACTIONS["washington"]
        await page.wait_for_selector(act["confirmation_text"], state="visible", timeout=10000)
        conf_id = (await page.locator(act["confirmation_id"]).first.text_content()) or ""
        return {"success": True, "confirmation_number": conf_id}
