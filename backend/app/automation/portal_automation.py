"""
Portal tax filing automation using Playwright (async).

Delegates to portal_runner with structured payload; preserves API for workflow_runner.
Install browser binaries (required once per environment): playwright install
"""

from .portal_runner import get_portal_automation


class PortalAutomation:
    """Browser automation for submitting tax filings. Uses portal_runner with payload."""

    @staticmethod
    async def submit_tax_filing(
        portal_url: str,
        payload: dict | None = None,
        revenue: float | None = None,
        tax_due: float | None = None,
        filing_period: str = "quarterly",
    ) -> dict:
        """
        Run portal workflow. If payload is provided, use it for dynamic form fill.
        Otherwise use revenue, tax_due, filing_period (legacy).
        Returns { success, confirmation_id } for workflow_runner.
        """
        automation = get_portal_automation(portal_url)
        result = await automation.run(
            payload=payload,
            revenue=revenue,
            tax_due=tax_due,
            filing_period=filing_period,
            headless=False,
        )
        return {
            "success": result.get("status") == "success",
            "confirmation_id": result.get("confirmation_number", ""),
        }
