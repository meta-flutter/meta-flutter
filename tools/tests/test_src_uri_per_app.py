# SPDX-License-Identifier: MIT
"""src_files entries belong to one app; the repo's other apps get a plain
SRC_URI.  They used to get an opening quote and no closing one."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import create_recipes  # noqa: E402


@pytest.fixture(autouse=True)
def _vendored(monkeypatch):
    # The recipe text is what is tested; every app is vendored, and the
    # fragment needs pub, so stand it in.
    monkeypatch.setattr(create_recipes, 'generate_pubcache_inc',
                        lambda *a, **k: True)


def _recipe(tmp_path, rel):
    repo = tmp_path / 'repo'
    app = repo / rel
    app.mkdir(parents=True, exist_ok=True)
    (app / 'pubspec.yaml').write_text(f'name: {rel.replace("/", "_")}\n'
                                      'version: 1.0.0\n')
    patches = tmp_path / 'patches' / 'repo'
    patches.mkdir(parents=True, exist_ok=True)
    (patches / 'data.txt').write_text('')
    out = tmp_path / 'out' / rel.replace('/', '_')
    create_recipes.create_recipe(
        directory=str(repo), pubspec_yaml=str(app / 'pubspec.yaml'),
        flutter_application_path=rel,
        org='o', unit='u', submodules=False,
        url='https://example.invalid/x.git', lfs=False, branch='main',
        commit='deadbeef',
        license_file=None, license_type='CLOSED', license_md5='',
        author='x', recipe_folder='third-party', output_path=str(out),
        rdepends_list=None, output_path_override_list=None,
        src_folder='repo',
        src_files={'patched': ['data.txt']}, variables=None,
        patch_dir=str(tmp_path / 'patches'))
    (bb,) = out.rglob('*.bb')
    return bb.read_text()


def test_the_app_without_entries_gets_a_plain_src_uri(tmp_path):
    text = _recipe(tmp_path, 'plain')
    line = next(ln for ln in text.splitlines() if ln.startswith('SRC_URI'))
    assert line.count('"') == 2, line


def test_the_app_with_entries_lists_them(tmp_path):
    text = _recipe(tmp_path, 'patched')
    assert 'file://repo/data.txt' in text
    start = text.index('SRC_URI = "')
    assert text.index('"\n', start + len('SRC_URI = "')) > text.index('data.txt')


def test_the_star_key_reaches_every_app(tmp_path):
    repo = tmp_path / 'repo'
    for rel in ('one', 'two'):
        (repo / rel).mkdir(parents=True)
        (repo / rel / 'pubspec.yaml').write_text(f'name: {rel}\nversion: 1.0.0\n')
    patches = tmp_path / 'patches' / 'repo'
    patches.mkdir(parents=True)
    (patches / 'all.txt').write_text('')
    (patches / 'own.txt').write_text('')
    texts = {}
    for rel in ('one', 'two'):
        out = tmp_path / 'out' / rel
        create_recipes.create_recipe(
            directory=str(repo), pubspec_yaml=str(repo / rel / 'pubspec.yaml'),
            flutter_application_path=rel,
            org='o', unit='u', submodules=False,
            url='https://example.invalid/x.git', lfs=False, branch='main',
            commit='deadbeef',
            license_file=None, license_type='CLOSED', license_md5='',
            author='x', recipe_folder='third-party', output_path=str(out),
            rdepends_list=None, output_path_override_list=None,
            src_folder='repo',
            src_files={'*': ['all.txt'], 'two': ['own.txt']}, variables=None,
            patch_dir=str(tmp_path / 'patches'))
        (bb,) = out.rglob('*.bb')
        texts[rel] = bb.read_text()
    assert 'file://repo/all.txt' in texts['one']
    assert 'own.txt' not in texts['one']
    assert texts['two'].index('all.txt') < texts['two'].index('own.txt')
