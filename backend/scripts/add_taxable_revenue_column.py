"""
One-time migration: add taxable_revenue column to workflows table.

Run from backend directory:
    python scripts/add_taxable_revenue_column.py

Uses DATABASE_URL from .env. Safe to run multiple times (IF NOT EXISTS).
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

from sqlalchemy import text
from app.db.database import engine


SQL = """
ALTER TABLE workflows
ADD COLUMN IF NOT EXISTS taxable_revenue DOUBLE PRECISION NOT NULL DEFAULT 0;
"""


async def main():
    async with engine.begin() as conn:
        await conn.execute(text(SQL))
    print("Column 'taxable_revenue' added to workflows (or already existed).")


if __name__ == "__main__":
    asyncio.run(main())
