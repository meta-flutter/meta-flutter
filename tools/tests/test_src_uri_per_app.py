# SPDX-License-Identifier: MIT
"""src_files entries belong to one app; the repo's other apps get a plain
SRC_URI.  They used to get an opening quote and no closing one."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import create_recipes  # noqa: E402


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
        compiler_requires_network_list=None, src_folder='repo',
        src_files={'patched': ['data.txt']}, variables=None,
        patch_dir=str(tmp_path / 'patches'), pubvendor=False)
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
