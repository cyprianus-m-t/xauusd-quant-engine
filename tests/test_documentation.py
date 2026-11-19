
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

REPORT = (
    ROOT / "docs" / "historical_data_quality_report.md"
)

REQUIRED_SECTIONS = [
    "# Historical Data Quality and Integrity Report",
    "## 1. Project Overview",
    "## 2. Historical Data Collection",
    "## 3. Timestamp Normalization",
    "## 4. Broker Trading Sessions",
    "## 5. Intraday Gap Investigation",
    "## 6. Low-Activity Candle Investigation",
    "## 7. Automated Quality Validation",
    "## 8. Generated Audit Reports",
    "## 9. Conclusion",
]


def test_report_exists():

    assert REPORT.exists()


def test_report_is_not_empty():

    assert REPORT.stat().st_size > 0


def test_required_sections_exist():

    content = REPORT.read_text(encoding="utf-8")

    for section in REQUIRED_SECTIONS:
        assert section in content, (
            f"Missing report section: {section}"
        )


def test_report_contains_validation_results():

    content = REPORT.read_text(encoding="utf-8")

    assert "19 passed" in content
    assert "164,810" in content
    assert "1,432" in content
    assert "14 distinct timestamps" in content
