# SPDX-License-Identifier: MIT
"""A shipped lockfile the new SDK invalidates is found at roll time.

An SDK roll moves versions the SDK pins, so a lockfile resolved under the
previous SDK fails `pub get --enforce-lockfile`, which is what
do_archive_pub_cache runs. Plain pub get rewrites the lockfile and succeeds,
so resolve_check() alone passed these apps. See #1288.

Both checks must also leave the lockfile as they found it:
generate_pubcache_inc() runs after them and asks what the project ships.
"""
import os
import stat
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import create_recipes  # noqa: E402

# pub's output for firebase_ffi's example at c205ef08 under Flutter 3.50.2,
# trimmed.
STALE_STDOUT = '''Resolving dependencies...
Downloading packages...
  cbor 6.5.1 (6.5.4 available)
! firebase_ffi 0.1.1 from path ../packages/firebase_ffi (overridden in ./pubspec_overrides.yaml)
+ listen 1.0.1
> meta 1.19.0 (was 1.18.3)
> test_api 0.7.14 (was 0.7.12) (0.7.16 available)
> vector_math 2.4.4 (was 2.4.0)
Would change 4 dependencies.'''
STALE_STDERR = '''Unable to satisfy `pubspec.yaml` using `pubspec.lock`.

To update `pubspec.lock` run `flutter pub get` without
`--enforce-lockfile`.
Failed to update packages.'''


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


def test_no_lockfile_is_not_checked(app, flutter):
    log = flutter(rc=65)
    assert create_recipes.lockfile_check(str(app), 'app') is None
    assert not log.exists()


def test_a_lockfile_that_holds_is_not_reported(app, flutter):
    (app / 'pubspec.lock').write_text('original\n')
    log = flutter(rc=0)
    assert create_recipes.lockfile_check(str(app), 'app') is None
    assert '--enforce-lockfile --no-example' in log.read_text()


def test_a_stale_lockfile_reports_what_would_change(app, flutter):
    (app / 'pubspec.lock').write_text('original\n')
    flutter(stdout=STALE_STDOUT, stderr=STALE_STDERR, rc=65)
    r = create_recipes.lockfile_check(str(app), 'app')
    assert r == ('would change + listen 1.0.1, > meta 1.19.0 (was 1.18.3), '
                 '> test_api 0.7.14 (was 0.7.12), '
                 '> vector_math 2.4.4 (was 2.4.0)')


def test_a_stale_lockfile_without_change_lines_says_why(app, flutter):
    (app / 'pubspec.lock').write_text('original\n')
    flutter(stderr=STALE_STDERR, rc=65)
    r = create_recipes.lockfile_check(str(app), 'app')
    assert r == 'Unable to satisfy `pubspec.yaml` using `pubspec.lock`.'


def test_a_network_failure_is_not_a_stale_lockfile(app, flutter):
    (app / 'pubspec.lock').write_text('original\n')
    flutter(stderr='SocketException: Failed host lookup: pub.dev', rc=69)
    assert create_recipes.lockfile_check(str(app), 'app') is None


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


def test_lockfile_check_leaves_the_lockfile_alone(app, flutter):
    (app / 'pubspec.lock').write_text('original\n')
    flutter(stdout=STALE_STDOUT, stderr=STALE_STDERR, rc=65, writes_lock=True)
    create_recipes.lockfile_check(str(app), 'app')
    assert (app / 'pubspec.lock').read_text() == 'original\n'


def test_a_workspace_member_is_checked_at_the_root(tmp_path, flutter):
    root = tmp_path / 'ws'
    member = root / 'apps' / 'a'
    member.mkdir(parents=True)
    (root / 'pubspec.yaml').write_text('name: ws\nworkspace:\n  - apps/a\n')
    (member / 'pubspec.yaml').write_text('name: a\nresolution: workspace\n')
    (root / 'pubspec.lock').write_text('original\n')
    flutter(stdout=STALE_STDOUT, stderr=STALE_STDERR, rc=65)
    assert create_recipes.lockfile_check(str(member), 'a') is not None
    assert (root / 'pubspec.lock').read_text() == 'original\n'
