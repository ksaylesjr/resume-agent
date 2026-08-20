"""md_to_rl converts markdown inline markup to the tags ReportLab understands."""
from md_to_pdf import md_to_rl


def test_bold_becomes_a_bold_tag():
    assert md_to_rl('**Python**') == '<b>Python</b>'


def test_italic_becomes_an_italic_tag():
    assert md_to_rl('*Solo*') == '<i>Solo</i>'


def test_inline_code_markers_are_dropped():
    assert md_to_rl('`pytest`') == 'pytest'


def test_links_keep_the_label_and_drop_the_url():
    assert md_to_rl('[my site](https://example.com)') == 'my site'


def test_plain_text_is_untouched():
    assert md_to_rl('Built a REST API') == 'Built a REST API'
