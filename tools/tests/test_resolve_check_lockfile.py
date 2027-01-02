# SPDX-License-Identifier: MIT
"""resolve_check() leaves the lockfile as it found it.

Plain pub get rewrites a lockfile, or writes one where none is shipped.
generate_pubcache_inc() runs after the check and asks what the project
ships, not what the check's resolve made.
"""
import os
import stat
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import create_recipes  # noqa: E402

@pytest.fixture
def flutter(tmp_path, monkeypatch):
    """A fake `flutter` that logs its args and may write pubspec.lock."""
    bin_dir = tmp_path / 'bin'
    bin_dir.mkdir()
    shim = bin_dir / 'flutter'
    log = tmp_path / 'calls'

    def program(stdout='', stderr='', rc=0, writes_lock=False):
        write = 'echo rewritten > pubspec.lock\n' if writes_lock else ''
        shim.write_text(
            '#!/bin/sh\n'
            f'echo "$*" >> {log}\n'
            f'{write}'
            f'cat <<\'OUT\'\n{stdout}\nOUT\n'
            f'cat >&2 <<\'ERR\'\n{stderr}\nERR\n'
            f'exit {rc}\n')
        shim.chmod(shim.stat().st_mode | stat.S_IEXEC)
        return log
    monkeypatch.setenv('PATH', str(bin_dir), prepend=os.pathsep)
    return program


@pytest.fixture
def app(tmp_path):
    d = tmp_path / 'app'
    d.mkdir()
    (d / 'pubspec.yaml').write_text('name: app\n')
    return d


def test_resolve_check_restores_a_lockfile_pub_rewrote(app, flutter):
    (app / 'pubspec.lock').write_text('original\n')
    flutter(rc=0, writes_lock=True)
    assert create_recipes.resolve_check(str(app), 'app') is None
    assert (app / 'pubspec.lock').read_text() == 'original\n'


def test_resolve_check_removes_a_lockfile_pub_created(app, flutter):
    # Left behind, generate_pubcache_inc() would take it for the project's
    # own and record it as such.
    flutter(rc=0, writes_lock=True)
    assert create_recipes.resolve_check(str(app), 'app') is None
    assert not (app / 'pubspec.lock').exists()
