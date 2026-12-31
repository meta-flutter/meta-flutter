# SPDX-License-Identifier: MIT
"""A vendored workspace member runs pub at the workspace root."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import create_recipes  # noqa: E402


def _app(d, name, member):
    (d / 'lib').mkdir(parents=True)
    (d / 'lib' / 'main.dart').write_text('void main() {}\n')
    ws = 'resolution: workspace\n' if member else ''
    (d / 'pubspec.yaml').write_text(
        f'name: {name}\nversion: 1.0.0\n{ws}'
        'dependencies:\n  flutter:\n    sdk: flutter\n')


def _recipes(tmp_path, monkeypatch):
    repo = tmp_path / 'samples'
    repo.mkdir()
    (repo / 'pubspec.yaml').write_text(
        'name: _\nworkspace:\n  - member\n')
    _app(repo / 'member', 'member', True)
    _app(repo / 'alone', 'alone', False)
    git = ['git', '-C', str(repo), '-c', 'user.name=t', '-c', 'user.email=t@t']
    subprocess.run(['git', 'init', '-q', '-b', 'main', str(repo)], check=True)
    subprocess.run(git + ['remote', 'add', 'origin',
                          'https://github.com/flutter/samples.git'], check=True)
    subprocess.run(git + ['add', '-A'], check=True)
    subprocess.run(git + ['commit', '-qm', 'apps'], check=True)
    monkeypatch.setattr(create_recipes, 'generate_pubcache_inc',
                        lambda *a, **k: True)
    out = tmp_path / 'out'
    create_recipes.create_yocto_recipes(
        directory=str(repo), license_file='LICENSE', license_type='MIT',
        license_md5='0', author='a', recipe_folder='first-party',
        output_path=str(out), package_output_path=str(out),
        ignore_list=None, rdepends_list=None, output_path_override_list=None,
        compiler_requires_network_list=None, src_folder=None, src_files=None,
        entry_files=None, variables=None, patch_dir=None, pubvendor=True)
    return {p.name: p.read_text() for p in out.rglob('*.bb')}


def _pub_dir(text):
    return next(l for l in text.splitlines() if l.startswith('PUBSPEC_APP_DIR'))


def test_member_at_the_root(tmp_path, monkeypatch):
    r = _recipes(tmp_path, monkeypatch)
    member = next(t for n, t in r.items() if 'member' in n)
    assert _pub_dir(member) == 'PUBSPEC_APP_DIR = "${S}"'


def test_standalone_app_in_its_own_dir(tmp_path, monkeypatch):
    r = _recipes(tmp_path, monkeypatch)
    alone = next(t for n, t in r.items() if 'alone' in n)
    assert _pub_dir(alone) == 'PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"'
