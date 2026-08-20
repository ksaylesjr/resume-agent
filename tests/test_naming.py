"""
The output PDF is named after the candidate, not the job slug, so the file a
recruiter receives carries the name and re-runs overwrite it cleanly.
"""
from md_to_pdf import parse_md, pdf_stem_from


def stem_for(name_line):
    sections = parse_md(f"# {name_line}\n555-0100 | j@example.com\n")
    return pdf_stem_from(sections, fallback_stem='Company_Role_resume')


def test_stem_comes_from_the_h1_not_the_markdown_filename():
    assert stem_for('Jane Q. Public') == 'Jane Q. Public'


def test_trailing_period_is_stripped():
    """Regression: "Kenya Sayles Jr." must not produce "Kenya Sayles Jr..pdf"."""
    assert stem_for('Kenya Sayles Jr.') == 'Kenya Sayles Jr'


def test_path_separators_are_sanitised():
    assert '/' not in stem_for('Jane / Public')
    assert '\\' not in stem_for('Jane \\ Public')
    assert ':' not in stem_for('Jane : Public')


def test_explicit_name_wins_over_the_h1():
    sections = parse_md("# Jane Q. Public\n555-0100 | j@example.com\n")
    assert pdf_stem_from(sections, 'fallback', explicit='Custom Name') == 'Custom Name'


def test_explicit_name_does_not_double_the_extension():
    sections = parse_md("# Jane Q. Public\n555-0100 | j@example.com\n")
    assert pdf_stem_from(sections, 'fallback', explicit='Custom.pdf') == 'Custom'


def test_falls_back_to_the_markdown_stem_when_there_is_no_name():
    assert pdf_stem_from([], fallback_stem='Company_Role_resume') == 'Company_Role_resume'
