"""Sales report upload and persistence."""

import uuid
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession

from ..models import SalesReport

# Backend root: app/services -> app -> backend
_BACKEND_ROOT = Path(__file__).resolve().parent.parent.parent
REPORTS_DIR = _BACKEND_ROOT / "data" / "reports"


class ReportService:
    """Save uploaded CSV files and store report metadata in the database."""

    @staticmethod
    def _ensure_reports_dir() -> Path:
        """Create data/reports if it does not exist."""
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        return REPORTS_DIR

    @staticmethod
    def _unique_filename(original_filename: str) -> str:
        """Generate a unique filename preserving extension."""
        suffix = Path(original_filename).suffix or ".csv"
        return f"{uuid.uuid4().hex}{suffix}"

    @classmethod
    async def create_report(cls, db: AsyncSession, file) -> SalesReport:
        """
        Save uploaded file to data/reports/ and insert a record in sales_reports.
        Returns the created SalesReport instance.
        """
        cls._ensure_reports_dir()
        unique_name = cls._unique_filename(file.filename or "report.csv")
        save_path = REPORTS_DIR / unique_name

        content = await file.read()
        if not content:
            raise ValueError("Uploaded file is empty")
        try:
            save_path.write_bytes(content)
        except OSError as e:
            raise RuntimeError(
                f"Cannot write to {save_path}. Check directory permissions."
            ) from e

        report = SalesReport(file_name=unique_name)
        db.add(report)
        await db.commit()
        await db.refresh(report)
        return report
