# SPDX-License-Identifier: MIT
"""variables entries belong to one app; the repo's other apps get none.
They used to stop the roll with a TypeError."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import create_recipes  # noqa: E402


def _recipe(tmp_path, rel):
    repo = tmp_path / 'repo'
    app = repo / rel
    app.mkdir(parents=True, exist_ok=True)
    (app / 'pubspec.yaml').write_text(f'name: {rel}\nversion: 1.0.0\n')
    out = tmp_path / 'out' / rel
    create_recipes.create_recipe(
        directory=str(repo), pubspec_yaml=str(app / 'pubspec.yaml'),
        flutter_application_path=rel,
        org='o', unit='u', submodules=False,
        url='https://example.invalid/x.git', lfs=False, branch='main',
        commit='deadbeef',
        license_file=None, license_type='CLOSED', license_md5='',
        author='x', recipe_folder='third-party', output_path=str(out),
        rdepends_list=None, output_path_override_list=None,
        compiler_requires_network_list=None, src_folder=None,
        src_files=None, variables={'set': ['FOO = "1"']},
        patch_dir=None, pubvendor=False)
    (bb,) = out.rglob('*.bb')
    return bb.read_text()


def test_the_app_with_entries_gets_them(tmp_path):
    assert 'FOO = "1"' in _recipe(tmp_path, 'set')


def test_the_app_without_entries_gets_none(tmp_path):
    assert 'FOO' not in _recipe(tmp_path, 'unset')
