import ast
import os
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / 'pasted_script.py').read_text(encoding='utf-8')
TREE = ast.parse(SOURCE)
NAMES = {'_safe_zip_members', '_find_project_entrypoint'}
NODES = [n for n in TREE.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name in NAMES]
NS = {'os': os, 're': __import__('re'), 'zipfile': zipfile}
exec(compile(ast.Module(body=NODES, type_ignores=[]), '<zip_helpers>', 'exec'), NS)


def test_nested_entrypoint_detection():
    with tempfile.TemporaryDirectory() as td:
        project = Path(td)
        (project / 'src').mkdir()
        (project / 'src' / 'app.py').write_text('print(1)', encoding='utf-8')
        (project / 'README.md').write_text('project', encoding='utf-8')
        rel, kind = NS['_find_project_entrypoint'](str(project))
        assert rel == os.path.join('src', 'app.py')
        assert kind == 'py'


def test_zip_traversal_is_rejected():
    with tempfile.TemporaryDirectory() as td:
        archive = Path(td) / 'bad.zip'
        target = Path(td) / 'out'
        target.mkdir()
        with zipfile.ZipFile(archive, 'w') as zf:
            zf.writestr('../escape.py', 'print(1)')
        with zipfile.ZipFile(archive) as zf:
            try:
                NS['_safe_zip_members'](zf, str(target))
            except zipfile.BadZipFile:
                pass
            else:
                raise AssertionError('ZIP traversal was not rejected')
        assert not (Path(td) / 'escape.py').exists()
