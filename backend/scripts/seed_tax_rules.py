"""
Seed default tax rules for CA, NY, TX so that report uploads create workflows.

Run once (from backend directory) after DB is set up:
    python scripts/seed_tax_rules.py

Uses DATABASE_URL from backend/.env (or taxflow/.env). Creates rules only if
none exist for that state, so safe to run multiple times.
"""

import asyncio
import sys
from pathlib import Path

_backend_root = Path(__file__).resolve().parent.parent
if str(_backend_root) not in sys.path:
    sys.path.insert(0, str(_backend_root))

try:
    from dotenv import load_dotenv
    for _p in (_backend_root / ".env", _backend_root.parent / ".env"):
        if _p.exists():
            load_dotenv(_p)
            break
except ImportError:
    pass

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import AsyncSessionLocal
from app.models import TaxRule


DEFAULT_RULES = [
    {"state": "CA", "tax_rate": 7.25, "nexus_threshold": 0, "filing_frequency": "quarterly",
     "portal_url": "demo_portals/california_portal.html", "active": True},
    {"state": "NY", "tax_rate": 8.875, "nexus_threshold": 0, "filing_frequency": "quarterly",
     "portal_url": "demo_portals/newyork_portal.html", "active": True},
    {"state": "TX", "tax_rate": 6.25, "nexus_threshold": 0, "filing_frequency": "monthly",
     "portal_url": "demo_portals/texas_portal.html", "active": True},
    {"state": "FL", "tax_rate": 6.0, "nexus_threshold": 0, "filing_frequency": "quarterly",
     "portal_url": "demo_portals/florida_portal.html", "active": True},
    {"state": "WA", "tax_rate": 6.5, "nexus_threshold": 0, "filing_frequency": "quarterly",
     "portal_url": "demo_portals/washington_portal.html", "active": True},
]


async def seed() -> None:
    async with AsyncSessionLocal() as db:
        for data in DEFAULT_RULES:
            existing = await db.execute(
                select(TaxRule).where(TaxRule.state == data["state"])
            )
            if existing.scalars().first() is not None:
                print(f"Tax rule for {data['state']} already exists, skipping.")
                continue
            rule = TaxRule(
                state=data["state"],
                tax_rate=data["tax_rate"],
                nexus_threshold=data["nexus_threshold"],
                filing_frequency=data["filing_frequency"],
                portal_url=data["portal_url"],
                active=data["active"],
            )
            db.add(rule)
            print(f"Created tax rule for {data['state']} (nexus_threshold={data['nexus_threshold']}).")
        await db.commit()
    print("Done. Upload a report with CA/NY/TX revenue to create workflows.")


def main() -> None:
    asyncio.run(seed())


if __name__ == "__main__":
    main()
