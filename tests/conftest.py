"""
Shared fixtures and import path setup.

`scripts/` is not a package, so put it on sys.path and import the module directly.
"""
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / 'scripts'))

import pytest  # noqa: E402


SAMPLE_RESUME = """# Jane Q. Public
555-0100 | jane@example.com | linkedin.com/in/jane | Dallas, TX

## Summary
Computer Science graduate and backend developer.

## Education

### The University of Texas at Dallas - Dallas, TX
**BS Computer Science** | Aug. 2024 - May 2026
Relevant Coursework: Database Systems, Operating Systems

### Dallas College - Dallas, TX
**AS Computer Science** | Oct. 2022 - Aug. 2024

## Projects

### First Project
**Python, FastAPI** | Jan. 2026 - May 2026
- Built the most relevant thing, serving 1,000 requests
- Second bullet of the first project

### Second Project
**Python, SQLite** | Sept. 2025 - Dec. 2025
- A bullet about the second project

### Third Project
**Java** | Nov. 2024 - Dec. 2024
- A bullet about the third project

### Fourth Project
**MIPS Assembly** | Nov. 2024 - Dec. 2024
- A bullet about the least relevant project

## Experience

### Example Training Co - Software Developer
**Full-Time** | Aug. 2026 - Present | Plano, TX
- Built REST API services in a 12-person team
- Added pull-request build checks

### United States Marine Corps - Military Police Officer
**Active Duty** | July 2018 - July 2022 | Somewhere
- Led a team and maintained 99%+ uptime

## Technical Skills
**Languages:** Python, Java, SQL
**Concepts:** Object-oriented programming, testing
"""


@pytest.fixture
def sample_resume():
    """A well-formed resume in the mandated section order."""
    return SAMPLE_RESUME


@pytest.fixture
def overlong_resume():
    """A resume far too long for one page — forces the trim loop to work."""
    head = (
        "# Jane Q. Public\n"
        "555-0100 | jane@example.com | linkedin.com/in/jane | Dallas, TX\n\n"
        "## Summary\n"
        + ("Verbose summary sentence that runs on at considerable length. " * 8)
        + "\n\n## Education\n\n"
        "### The University of Texas at Dallas - Dallas, TX\n"
        "**BS Computer Science** | Aug. 2024 - May 2026\n"
        "Relevant Coursework: " + ", ".join(f"Course Number {i}" for i in range(12)) + "\n\n"
        "## Projects\n\n"
    )
    projects = ""
    for p in range(10):
        projects += f"### Project Number {p}\n**Python, FastAPI, SQLite** | Jan. 2026 - May 2026\n"
        for b in range(6):
            projects += (
                f"- Bullet {b} of project {p}, written at enough length that it wraps "
                f"across more than one rendered line in the final PDF output\n"
            )
        projects += "\n"
    tail = (
        "## Experience\n\n"
        "### Example Training Co - Software Developer\n"
        "**Full-Time** | Aug. 2026 - Present | Plano, TX\n"
        + "".join(
            f"- Work bullet {i} describing software work at enough length to wrap\n"
            for i in range(5)
        )
        + "\n### United States Marine Corps - Military Police Officer\n"
        "**Active Duty** | July 2018 - July 2022 | Somewhere\n"
        + "".join(
            f"- Military bullet {i} describing responsibilities at some length\n"
            for i in range(6)
        )
        + "\n## Technical Skills\n"
        "**Languages:** " + ", ".join(f"Language{i}" for i in range(20)) + "\n"
        "**Concepts:** " + ", ".join(f"Concept{i}" for i in range(20)) + "\n"
    )
    return head + projects + tail
