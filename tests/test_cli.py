"""
End-to-end tests for the command line entry point.

These cover the folder-hygiene rule added 2026-08-20: each job folder holds
exactly the markdown source and one PDF named after the candidate. Re-runs
overwrite that PDF instead of leaving a second, hand-renamed copy behind.
"""
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parent.parent / 'scripts' / 'md_to_pdf.py'


def run(md_path, out_dir, *extra):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(md_path), str(out_dir), *extra],
        capture_output=True, text=True,
    )


@pytest.fixture
def job_folder(tmp_path, sample_resume):
    folder = tmp_path / 'Acme_SoftwareEngineer'
    folder.mkdir()
    md = folder / 'Acme_SoftwareEngineer_resume.md'
    md.write_text(sample_resume)
    return folder, md


def test_pdf_is_named_after_the_candidate(job_folder):
    folder, md = job_folder
    result = run(md, folder)
    assert result.returncode == 0, result.stderr
    assert (folder / 'Jane Q. Public.pdf').exists()
    assert not (folder / 'Acme_SoftwareEngineer_resume.pdf').exists()


def test_folder_holds_exactly_the_source_and_one_pdf(job_folder):
    folder, md = job_folder
    run(md, folder)
    assert sorted(p.name for p in folder.iterdir()) == [
        'Acme_SoftwareEngineer_resume.md',
        'Jane Q. Public.pdf',
    ]


def test_rerunning_overwrites_rather_than_accumulating(job_folder):
    """The bug that produced three files in one folder must not come back."""
    folder, md = job_folder
    run(md, folder)
    run(md, folder)
    run(md, folder)
    assert len(list(folder.glob('*.pdf'))) == 1


def test_stale_slug_named_pdf_is_removed(job_folder):
    """A PDF left by the old naming convention gets cleaned up on the next run."""
    folder, md = job_folder
    legacy = folder / 'Acme_SoftwareEngineer_resume.pdf'
    legacy.write_bytes(b'%PDF-1.4 stale')
    result = run(md, folder)
    assert not legacy.exists()
    assert 'Removed superseded PDF' in result.stdout


def test_explicit_name_argument_is_honoured(job_folder):
    folder, md = job_folder
    run(md, folder, 'Custom Name.pdf')
    assert (folder / 'Custom Name.pdf').exists()


def test_missing_input_file_exits_nonzero(tmp_path):
    result = run(tmp_path / 'nope.md', tmp_path)
    assert result.returncode == 1
    assert 'not found' in result.stdout


def test_too_few_arguments_prints_usage(tmp_path):
    result = subprocess.run([sys.executable, str(SCRIPT)],
                            capture_output=True, text=True)
    assert result.returncode == 1
    assert 'Usage:' in result.stdout


def test_output_folder_is_created_if_missing(tmp_path, sample_resume):
    md = tmp_path / 'r.md'
    md.write_text(sample_resume)
    out = tmp_path / 'does' / 'not' / 'exist'
    result = run(md, out)
    assert result.returncode == 0, result.stderr
    assert (out / 'Jane Q. Public.pdf').exists()


def test_run_reports_the_one_page_confirmation(job_folder):
    folder, md = job_folder
    result = run(md, folder)
    assert '1 page confirmed' in result.stdout


# ── In-process runs ───────────────────────────────────────────────────────────
# The subprocess tests above prove the real command works, but coverage cannot
# see into a subprocess. These call main() directly so main() is measured too.

def test_main_in_process_writes_the_pdf(job_folder, monkeypatch, capsys):
    import md_to_pdf
    folder, md = job_folder
    monkeypatch.setattr(sys, 'argv', ['md_to_pdf.py', str(md), str(folder)])
    md_to_pdf.main()
    assert (folder / 'Jane Q. Public.pdf').exists()
    assert 'PDF created' in capsys.readouterr().out


def test_main_in_process_trims_and_logs(tmp_path, overlong_resume, monkeypatch, capsys):
    import md_to_pdf
    md = tmp_path / 'long.md'
    md.write_text(overlong_resume)
    monkeypatch.setattr(sys, 'argv', ['md_to_pdf.py', str(md), str(tmp_path)])
    md_to_pdf.main()
    assert 'Trimmed' in capsys.readouterr().out


def test_main_exits_when_the_input_is_missing(tmp_path, monkeypatch):
    import md_to_pdf
    monkeypatch.setattr(sys, 'argv',
                        ['md_to_pdf.py', str(tmp_path / 'nope.md'), str(tmp_path)])
    with pytest.raises(SystemExit) as exc:
        md_to_pdf.main()
    assert exc.value.code == 1
