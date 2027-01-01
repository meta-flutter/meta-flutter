# SPDX-License-Identifier: MIT
"""melos_overrides() stands in for melos bootstrap.

Without the overrides an example resolves the published plugin, and the
lockfile pins code other than what SRCREV checks out.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import create_recipes  # noqa: E402


def _pkg(root, rel, name, deps=(), dev=()):
    d = root / rel
    d.mkdir(parents=True, exist_ok=True)
    text = f'name: {name}\n'
    if deps:
        text += 'dependencies:\n' + ''.join(f'  {n}: any\n' for n in deps)
    if dev:
        text += 'dev_dependencies:\n' + ''.join(f'  {n}: any\n' for n in dev)
    (d / 'pubspec.yaml').write_text(text)
    return d


def _repo(tmp_path):
    (tmp_path / 'melos.yaml').write_text(
        'name: repo\npackages:\n  - packages/*\n  - packages/*/*\n'
        'ignore:\n  - packages/skip\n')
    _pkg(tmp_path, 'packages/battery', 'battery',
         deps=['battery_platform', 'meta'])
    _pkg(tmp_path, 'packages/battery_platform', 'battery_platform',
         deps=['plugin_base'], dev=['test_helpers'])
    _pkg(tmp_path, 'packages/plugin_base', 'plugin_base')
    _pkg(tmp_path, 'packages/test_helpers', 'test_helpers')
    _pkg(tmp_path, 'packages/skip', 'skipped')
    return _pkg(tmp_path, 'packages/battery/example', 'battery_example',
                deps=['battery', 'flutter', 'skipped'], dev=['test_helpers'])


def test_siblings_transitively_but_not_their_dev_dependencies(tmp_path):
    app = _repo(tmp_path)
    assert create_recipes.melos_overrides(str(app), str(tmp_path)) == {
        'battery': '..',
        'battery_platform': '../../battery_platform',
        'plugin_base': '../../plugin_base',
        'test_helpers': '../../test_helpers',
    }


def test_no_melos_no_overrides(tmp_path):
    app = _repo(tmp_path)
    (tmp_path / 'melos.yaml').unlink()
    assert create_recipes.melos_overrides(str(app), str(tmp_path)) == {}


def test_a_workspace_member_has_none(tmp_path):
    app = _repo(tmp_path)
    (app / 'pubspec.yaml').write_text(
        'name: battery_example\nresolution: workspace\n'
        'dependencies:\n  battery: any\n')
    (tmp_path / 'pubspec.yaml').write_text(
        'name: root\nworkspace:\n  - packages/battery/example\n')
    assert create_recipes.melos_overrides(str(app), str(tmp_path)) == {}


def test_the_file_pub_reads(tmp_path):
    out = tmp_path / 'pubspec_overrides.yaml'
    create_recipes.write_pubspec_overrides(str(out), {'a': '../a', 'b': '..'})
    spec = create_recipes.get_yaml_obj(str(out))
    assert spec['dependency_overrides'] == {'a': {'path': '../a'},
                                            'b': {'path': '..'}}
