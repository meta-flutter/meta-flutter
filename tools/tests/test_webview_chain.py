# SPDX-License-Identifier: MIT
"""An app that reaches a webview package gets no recipe; there is no
production-ready webview yet."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import create_recipes  # noqa: E402


def _graph(monkeypatch, packages):
    out = 'Resolving dependencies...\n' + json.dumps(
        {'root': 'ws', 'packages': packages})
    monkeypatch.setattr(
        subprocess, 'run',
        lambda *a, **k: subprocess.CompletedProcess(a, 0, out, ''))


def _root(name, direct, dev=()):
    return {'name': name, 'kind': 'root', 'directDependencies': list(direct),
            'dependencies': list(direct) + list(dev)}


def _pkg(name, deps=()):
    return {'name': name, 'kind': 'transitive', 'dependencies': list(deps)}


def test_transitive_chain(monkeypatch):
    _graph(monkeypatch, [
        _root('auth_example', ['firebase_ui_auth']),
        _pkg('firebase_ui_auth', ['firebase_ui_oauth']),
        _pkg('firebase_ui_oauth', ['flutter_web_auth_2']),
        _pkg('flutter_web_auth_2', ['desktop_webview_window']),
        _pkg('desktop_webview_window')])
    assert create_recipes.webview_chain('.', 'auth_example') == [
        'auth_example', 'firebase_ui_auth', 'firebase_ui_oauth',
        'flutter_web_auth_2', 'desktop_webview_window']


def test_a_workspace_sibling_does_not_count(monkeypatch):
    """One lockfile for the workspace; only this member's graph matters."""
    _graph(monkeypatch, [
        _root('storage_example', ['firebase_ui_storage']),
        _root('auth_example', ['webview_flutter']),
        _pkg('firebase_ui_storage'),
        _pkg('webview_flutter')])
    assert create_recipes.webview_chain('.', 'storage_example') is None


def test_dev_dependencies_do_not_ship(monkeypatch):
    _graph(monkeypatch, [
        _root('app', ['flutter'], dev=['webview_flutter']),
        _pkg('flutter'), _pkg('webview_flutter')])
    assert create_recipes.webview_chain('.', 'app') is None


def test_names(monkeypatch):
    for name in ('webview_flutter', 'flutter_inappwebview', 'webview_cef',
                 'desktop_webview_window', 'easy_web_view'):
        assert create_recipes.WEBVIEW.search(name), name
    for name in ('web', 'flutter_web_plugins', 'url_launcher', 'webdriver'):
        assert not create_recipes.WEBVIEW.search(name), name
