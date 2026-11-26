"""
The converter makes exactly one promise: output is always one page. These tests
encode that promise. They render real PDFs, so they are slower than the parser
tests — that is the cost of testing the guarantee rather than a proxy for it.
"""
from pypdf import PdfReader

from md_to_pdf import parse_md, build_pdf, trim_to_one_page, SCALES


def page_count(path):
    return len(PdfReader(str(path)).pages)


def test_normal_resume_renders_one_page(sample_resume, tmp_path):
    out = tmp_path / 'out.pdf'
    build_pdf(parse_md(sample_resume), out)
    assert page_count(out) == 1


def test_normal_resume_needs_no_trimming(sample_resume, tmp_path):
    """A resume that already fits must keep all of its content."""
    _, trim_log = build_pdf(parse_md(sample_resume), tmp_path / 'out.pdf')
    assert trim_log == []


def test_absurdly_long_resume_still_renders_one_page(overlong_resume, tmp_path):
    """The guarantee itself: 10 projects, 60 bullets, and it still fits."""
    out = tmp_path / 'out.pdf'
    build_pdf(parse_md(overlong_resume), out)
    assert page_count(out) == 1


def test_overlong_resume_reports_what_it_removed(overlong_resume, tmp_path):
    _, trim_log = build_pdf(parse_md(overlong_resume), tmp_path / 'out.pdf')
    assert trim_log, "trimming must be reported, never silent"


def test_trimming_protects_the_first_project(overlong_resume):
    """Lowest-value content goes first; project 1 survives the cull."""
    sections = parse_md(overlong_resume)
    kept, _ = trim_to_one_page(sections, SCALES[0])
    assert any(s['group'] == 'proj_1' for s in kept)


def test_trimming_protects_education(overlong_resume):
    sections = parse_md(overlong_resume)
    kept, _ = trim_to_one_page(sections, SCALES[0])
    assert any(s['group'].startswith('edu_') for s in kept)


def test_trimming_keeps_the_work_experience_entry(overlong_resume):
    """The job entry survives even when nine projects' worth of content is cut."""
    sections = parse_md(overlong_resume)
    kept, _ = trim_to_one_page(sections, SCALES[0])
    headers = [s for s in kept if s['group'] == 'work_1' and s['type'] == 'entry_header']
    assert headers, "work experience header must never be trimmed"


def test_header_survives_the_worst_case(overlong_resume, tmp_path):
    """Name and contact details must never be trimmed away."""
    sections = parse_md(overlong_resume)
    kept, _ = trim_to_one_page(sections, SCALES[0])
    kinds = {s['type'] for s in kept}
    assert 'name' in kinds and 'contact' in kinds


def test_rendered_text_layer_is_extractable(sample_resume, tmp_path):
    """ATS reads the text layer — if it cannot be extracted, nothing else matters."""
    out = tmp_path / 'out.pdf'
    build_pdf(parse_md(sample_resume), out)
    text = PdfReader(str(out)).pages[0].extract_text()
    assert 'Jane Q. Public' in text
    assert 'jane@example.com' in text
