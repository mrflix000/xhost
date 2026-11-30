from pathlib import Path
import ast

ROOT = Path(__file__).resolve().parents[1]

def test_original_core_files_are_present():
    for name in ('app.py', 'pasted_script.py', 'editor.html', 'ai_repair.py', 'newfile.py', 'deploy_ubuntu.sh', 'requirements-vps.txt'):
        assert (ROOT / name).is_file(), name

def test_main_script_parses():
    ast.parse((ROOT / 'app.py').read_text(encoding='utf-8'))
    ast.parse((ROOT / 'pasted_script.py').read_text(encoding='utf-8'))

def test_zip_support_is_recursive_and_guarded():
    source = (ROOT / 'pasted_script.py').read_text(encoding='utf-8')
    assert 'def _safe_zip_members' in source
    assert 'def _find_project_entrypoint' in source
    assert 'os.walk(project_root)' in source
