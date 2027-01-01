# SPDX-License-Identifier: MIT
"""apply_src_patches() patches the clone before the roll reads it.

The recipe applies src_files patches in do_patch.  A patch that changes
pubspec.yaml changes what resolves, so the lockfile and fragment have to be
generated from the patched tree, not upstream's.
"""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import create_recipes  # noqa: E402

PATCH = """\
--- a/pubspec.yaml
+++ b/pubspec.yaml
@@ -1,2 +1,2 @@
 name: app
-version: 1.0.0
+version: 2.0.0
"""


def _setup(tmp_path, patch=PATCH):
    repo = tmp_path / 'repo'
    repo.mkdir()
    (repo / 'pubspec.yaml').write_text('name: app\nversion: 1.0.0\n')
    subprocess.run(['git', 'init', '-q', str(repo)], check=True)
    patches = tmp_path / 'patches' / 'app'
    patches.mkdir(parents=True)
    (patches / '0001-bump.patch').write_text(patch)
    return repo, tmp_path / 'patches'


def _apply(repo, patch_dir, files):
    return create_recipes.apply_src_patches(
        str(repo), '', 'app', {'': files}, str(patch_dir))


def test_applies(tmp_path):
    repo, patch_dir = _setup(tmp_path)
    assert _apply(repo, patch_dir, ['0001-bump.patch'])
    assert 'version: 2.0.0' in (repo / 'pubspec.yaml').read_text()


def test_second_app_finds_it_applied(tmp_path):
    repo, patch_dir = _setup(tmp_path)
    assert _apply(repo, patch_dir, ['0001-bump.patch'])
    assert _apply(repo, patch_dir, ['0001-bump.patch'])
    assert 'version: 2.0.0' in (repo / 'pubspec.yaml').read_text()


def test_not_applying_is_reported(tmp_path):
    repo, patch_dir = _setup(tmp_path, PATCH.replace('1.0.0', '9.9.9'))
    assert not _apply(repo, patch_dir, ['0001-bump.patch'])
    assert 'version: 1.0.0' in (repo / 'pubspec.yaml').read_text()


def test_non_patch_files_are_left_alone(tmp_path):
    repo, patch_dir = _setup(tmp_path)
    assert _apply(repo, patch_dir, ['google-services.json'])
    assert 'version: 1.0.0' in (repo / 'pubspec.yaml').read_text()


def test_relative_patch_dir(tmp_path, monkeypatch):
    # The roll passes ./tools/patches; git -C must not resolve it from the clone.
    repo, _ = _setup(tmp_path)
    monkeypatch.chdir(tmp_path)
    assert _apply(repo, 'patches', ['0001-bump.patch'])
    assert 'version: 2.0.0' in (repo / 'pubspec.yaml').read_text()


def test_nothing_to_do(tmp_path):
    repo, _ = _setup(tmp_path)
    assert create_recipes.apply_src_patches(str(repo), '', None, None, None)
