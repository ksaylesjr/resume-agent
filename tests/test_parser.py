"""
parse_md turns resume markdown into weighted sections. The weights encode the
2026-06-06 priority decision (see CLAUDE.md) and drive what gets trimmed when
content overflows one page — so they are worth pinning down.
"""
from md_to_pdf import parse_md


def find(sections, **match):
    return [s for s in sections if all(s.get(k) == v for k, v in match.items())]


def test_h1_becomes_the_name_section(sample_resume):
    sections = parse_md(sample_resume)
    assert sections[0]['type'] == 'name'
    assert sections[0]['text'] == 'Jane Q. Public'


def test_contact_line_follows_the_name(sample_resume):
    sections = parse_md(sample_resume)
    assert sections[1]['type'] == 'contact'
    assert 'jane@example.com' in sections[1]['text']


def test_header_and_section_titles_are_never_removable(sample_resume):
    for s in parse_md(sample_resume):
        if s['type'] in ('name', 'contact', 'section'):
            assert s['removable'] is False, f"{s['type']} must never be trimmed"


def test_education_entries_are_protected(sample_resume):
    """
    Education is the qualifying credential for a new grad, so the degree and
    school are never trimmed. The coursework line is a different matter — it is
    weight-2 filler that goes early (see the weight table in md_to_pdf.py).
    """
    edu = [s for s in parse_md(sample_resume) if s['group'].startswith('edu_')]
    assert edu, "expected education entries to be grouped separately"

    degrees = [s for s in edu if s['type'] in ('entry_header', 'entry_meta')]
    assert degrees
    assert all(s['removable'] is False for s in degrees)


def test_coursework_is_trimmable_but_the_degree_is_not(sample_resume):
    edu = [s for s in parse_md(sample_resume) if s['group'].startswith('edu_')]
    coursework = [s for s in edu if s['text'].startswith('Relevant Coursework')]
    assert coursework, "expected a coursework line in the fixture"
    assert all(s['removable'] is True for s in coursework)
    assert all(s['weight'] == 2 for s in coursework)


def test_military_entry_is_detected_by_keyword(sample_resume):
    military = find(parse_md(sample_resume), group='military')
    assert military, "Marine Corps entry should land in the 'military' group"
    assert any(s['type'] == 'entry_header' for s in military)


def test_first_project_bullets_outrank_fourth_project_bullets(sample_resume):
    sections = parse_md(sample_resume)
    first = find(sections, group='proj_1', type='bullet')
    fourth = find(sections, group='proj_4', type='bullet')
    assert first and fourth
    assert min(s['weight'] for s in first) > max(s['weight'] for s in fourth)


def test_top_two_projects_are_protected_and_later_ones_are_not(sample_resume):
    sections = parse_md(sample_resume)
    for group in ('proj_1', 'proj_2'):
        headers = find(sections, group=group, type='entry_header')
        assert all(h['removable'] is False for h in headers), f"{group} must survive"
    later = find(sections, group='proj_4', type='entry_header')
    assert all(h['removable'] is True for h in later)


def test_skills_lines_are_trimmed_before_project_bullets(sample_resume):
    """A self-reported skills list is low-trust — it goes first when space runs out."""
    sections = parse_md(sample_resume)
    skills = find(sections, group='sec_Technical Skills', type='text')
    proj1 = find(sections, group='proj_1', type='bullet')
    assert skills and proj1
    assert max(s['weight'] for s in skills) < min(b['weight'] for b in proj1)


def test_agent_notes_and_blockquotes_never_reach_the_pdf():
    md = (
        "# Jane Q. Public\n"
        "555-0100 | jane@example.com\n\n"
        "## Projects\n\n"
        "### A Project\n"
        "**Python** | 2026\n"
        "- A real bullet\n"
        "> AGENT NOTE — framing guidance that must not be rendered\n"
        "- AGENT NOTE inline should also be dropped\n"
    )
    texts = [s['text'] for s in parse_md(md)]
    assert 'A real bullet' in texts
    assert not any('AGENT NOTE' in t for t in texts)


def test_master_resume_banner_is_stripped():
    md = "# DO NOT SUBMIT THIS FILE DIRECTLY.\n# Jane Q. Public\n555-0100 | j@e.com\n"
    assert not any('DO NOT SUBMIT' in s['text'] for s in parse_md(md))


def test_work_experience_entry_is_not_counted_as_a_project(sample_resume):
    """
    A non-military job under ## Experience gets its own 'work_' group. Before this
    tier existed, any ### after the projects became "project 5" — weight 1, and the
    first thing deleted when the page ran long.
    """
    sections = parse_md(sample_resume)
    work = find(sections, group='work_1')
    assert work, "the job under ## Experience should land in group 'work_1'"
    assert not find(sections, group='proj_5'), "a job must never be numbered as a project"
    assert {s['type'] for s in work} == {'entry_header', 'entry_meta', 'bullet'}


def test_work_experience_header_and_meta_are_protected(sample_resume):
    work = find(parse_md(sample_resume), group='work_1')
    assert work, "expected a 'work_1' group"
    for s in work:
        if s['type'] in ('entry_header', 'entry_meta'):
            assert s['removable'] is False
            assert s['weight'] == 6


def test_work_bullets_trim_after_military_and_before_project_two(sample_resume):
    sections = parse_md(sample_resume)
    work_bullets = find(sections, group='work_1', type='bullet')
    mil_bullets = find(sections, group='military', type='bullet')
    p2_bullets = find(sections, group='proj_2', type='bullet')
    assert work_bullets and mil_bullets and p2_bullets
    assert all(w['weight'] > m['weight'] for w in work_bullets for m in mil_bullets)
    assert all(w['weight'] < p['weight'] for w in work_bullets for p in p2_bullets)


def test_military_entry_after_a_job_still_lands_in_military_group(sample_resume):
    """Experience ordering must not matter: the Marine Corps entry stays 'military'."""
    sections = parse_md(sample_resume)
    mil = find(sections, group='military')
    assert any(s['type'] == 'entry_header' for s in mil)
    assert not any('Marine' in s['text'] for s in find(sections, group='work_1'))
