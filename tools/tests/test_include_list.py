# SPDX-License-Identifier: MIT
"""An "include" list names the only apps that get a recipe."""
import subprocess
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


def _app(repo, rel):
    d = repo / rel
    (d / 'lib').mkdir(parents=True)
    (d / 'lib' / 'main.dart').write_text('void main() {}\n')
    (d / 'pubspec.yaml').write_text(
        f'name: {rel.replace("/", "_")}\nversion: 1.0.0\n'
        'dependencies:\n  flutter:\n    sdk: flutter\n')


def _roll(tmp_path, include):
    repo = tmp_path / 'codelabs'
    for rel in ('namer/step_03', 'namer/step_08', 'other/step_01'):
        _app(repo, rel)
    git = ['git', '-C', str(repo), '-c', 'user.name=t', '-c', 'user.email=t@t']
    subprocess.run(['git', 'init', '-q', '-b', 'main', str(repo)], check=True)
    subprocess.run(git + ['remote', 'add', 'origin',
                          'https://github.com/flutter/codelabs.git'], check=True)
    subprocess.run(git + ['add', '-A'], check=True)
    subprocess.run(git + ['commit', '-qm', 'apps'], check=True)
    out = tmp_path / 'out'
    create_recipes.create_yocto_recipes(
        directory=str(repo), license_file='LICENSE', license_type='MIT',
        license_md5='0', author='a', recipe_folder='first-party',
        output_path=str(out), package_output_path=str(out),
        ignore_list=None, rdepends_list=None, output_path_override_list=None,
        src_folder=None, src_files=None,
        entry_files=None, variables=None, patch_dir=None,
        include_list=include)
    return sorted(p.name for p in out.rglob('*.bb')
                  if not p.name.startswith('packagegroup'))


def test_only_the_included_apps(tmp_path):
    names = _roll(tmp_path, ['namer/step_08'])
    assert len(names) == 1 and 'step-08' in names[0], names


def test_an_entry_that_names_nothing_fails(tmp_path):
    with pytest.raises(ValueError, match='namer/step_99'):
        _roll(tmp_path, ['namer/step_08', 'namer/step_99'])


def test_no_include_list_takes_every_app(tmp_path):
    assert len(_roll(tmp_path, None)) == 3
