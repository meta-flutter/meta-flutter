#!/usr/bin/env python3
# SPDX-FileCopyrightText: (C) 2020-2025 Joel Winarske
# SPDX-License-Identifier: MIT
#
# Script to create Yocto recipes from a given path.
#

import re
import os
import signal
import sys

from common import GIT_S
from common import get_yaml_obj
from common import make_sure_path_exists
from common import print_banner

import sdk_constraint


def get_file_md5(file_name):
    import hashlib
    with open(file_name, 'rb') as f:
        data = f.read()
        md5_returned = hashlib.md5(data).hexdigest()
        return md5_returned


def main():
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument('--path', default='', type=str, help='Path to enumerate pubspec.yaml')
    parser.add_argument('--license', default='', type=str, help='License file relative to path value')
    parser.add_argument('--license_type', default='CLOSED', type=str, help='License type')
    parser.add_argument('--author', default='', type=str, help='value to assign to AUTHOR')
    parser.add_argument('--patch-dir', default='', type=str, help='Path to patch folder')
    parser.add_argument('--out', default='.', type=str, help='Output path to create the Yocto recipes in')
    args = parser.parse_args()

    if args.path == '':
        sys.exit("Must specify value for --path")

    if args.out == '':
        sys.exit("Must specify value for --out")

    #
    # Control+C handler
    #
    from common import handle_ctrl_c
    signal.signal(signal.SIGINT, handle_ctrl_c)

    #
    # Create yocto recipes from folder
    #
    if args.path:
        if not os.path.isdir(args.path):
            raise Exception(f'--path {args.path} is not a directory')

        # Check license file if specified
        license_md5 = ''
        if args.license:
            license_path = args.path + '/' + args.license
            if not os.path.isfile(license_path):
                raise Exception('--license {license_path} is not present')

            if args.license_type != 'CLOSED':
                license_md5 = get_file_md5(license_path)

        create_yocto_recipes(directory=args.path,
                             license_file=args.license,
                             license_type=args.license_type,
                             license_md5=license_md5,
                             author=args.author,
                             recipe_folder=None,
                             output_path=args.out,
                             package_output_path=args.out,
                             ignore_list=[],
                             rdepends_list=[],
                             output_path_override_list=[],
                             src_folder="",
                             src_files=[],
                             entry_files=[],
                             variables=[],
                             patch_dir=args.patch_dir,
                             compiler_requires_network_list=[])
        return


def get_process_stdout(cmd, directory):
    import subprocess

    process = subprocess.Popen(
        cmd, shell=True, stdout=subprocess.PIPE, universal_newlines=True, cwd=directory)
    ret = ""
    for line in process.stdout:
        ret += str(line)
    process.wait()
    return ret.strip()


def get_git_branch(directory: str, commit: str) -> str:
    """Get branch name"""
    response = get_process_stdout(f'git branch --contains {commit}', directory)
    if '(HEAD detached' in response:
        return ''
    else:
        return response.split(' ')[-1]


def get_git_commit_hash_for_tag(directory: str, tag: str) -> str:
    """Get commit hash for tag name"""
    response = get_process_stdout(f'git rev-list -n 1 tags/{tag}', directory)
    if 'fatal: ambiguous argument' in response:
        return ''
    else:
        return response.split(' ')[-1]


def get_repo_vars(directory):
    """Gets variables associated with repository"""

    if not os.path.isdir(directory):
        print_banner(f'ERROR: {directory} is not valid')
        raise Exception(f'{directory} is not valid')

    git_path = directory + '.git'
    if not os.path.isdir(git_path):
        print_banner(f'ERROR: {directory} is not a git repository')
        raise Exception(f'{directory} is not a git repository')

    remote_verbose = get_process_stdout('git remote -v', directory)
    remote_verbose = remote_verbose.split(' ')[0]
    remote_lines = remote_verbose.split('\n')
    remote_tokens = remote_lines[0]
    remote_lines = remote_tokens.split('\t')
    remote_lines[1] = remote_lines[1].replace('git@', 'https')
    repo = remote_lines[1].rsplit(sep='/', maxsplit=2)

    org = repo[-2].lower()
    repo = repo[-1].lower()
    unit = repo.split('.')

    submodules = False
    if os.path.isfile(directory + '/.gitmodules'):
        submodules = True

    lfs = False
    if os.path.isfile(directory + '/.gitattributes'):
        lfs = True

    commit = get_process_stdout('git rev-parse --verify HEAD', directory)

    branch = get_git_branch(directory, commit)

    url_raw = get_process_stdout('git config --get remote.origin.url', directory)
    url = url_raw.split('//')

    value = ''
    if len(url) > 1:
        value = url[1]
    else:
        url = url_raw.split('@')
        if len(url) > 1:
            value = url[1]
        else:
            print('delimiter not handled')

    return org, unit[0], submodules, value, lfs, branch, commit


def dedupe_adjacent(iterable):
    prev = object()
    for item in iterable:
        if item != prev:
            prev = item
            yield item


def get_recipe_name(org, unit, flutter_application_path, project_name) -> str:
    """Gets recipe name string"""

    # check if org and unit have overlap
    org_tokens = org.split('-')
    unit_tokens = unit.split('-')
    if org_tokens[-1] == unit_tokens[0]:
        tmp_header = org_tokens + unit_tokens[-1:]
        header = '-'.join(tmp_header)
    else:
        header = f'{org}-{unit}'

    if project_name:
        project_name = project_name.replace('_', '-')

    app_path = flutter_application_path.replace('/', '-')
    app_path = app_path.replace('_', '-')

    app_path_tokens = app_path.split('-')
    header_tokens = header.split('-')

    if header_tokens[-1] == app_path_tokens[0]:
        tmp_app_path = header_tokens + app_path_tokens[:-1]
        app_path = '-'.join(tmp_app_path)

    if app_path.startswith(header):
        if project_name and project_name not in app_path:
            recipe_name = f'{app_path}-{project_name}'
        else:
            recipe_name = app_path
    else:
        if project_name and project_name not in app_path:
            recipe_name = f'{header}-{app_path}-{project_name}'
        else:
            recipe_name = f'{header}-{app_path}'

    recipe_name = recipe_name.replace('_', '-')
    recipe_name = recipe_name.replace('--', '-')

    vals = dedupe_adjacent(recipe_name.split('-'))
    recipe_name = '-'.join(vals)
    if recipe_name.endswith('-'):
        recipe_name = recipe_name[:-1]

    return recipe_name.lower()


def copy_src_file(file: str, src_folder: str, patch_dir: str, output_path: str):
    print(f'copy_src_file: {file}, {src_folder}, {patch_dir}, {output_path}')
    import shutil

    file = file.split(';')[0]
    src_file = os.path.join(patch_dir, src_folder, file)
    if not os.path.exists(src_file):
        print(f'Missing: {src_file}')
        return

    dst_folder = os.path.join(output_path, 'files', src_folder)
    dst_file = os.path.join(dst_folder, file)

    make_sure_path_exists(dst_folder)
    shutil.copy2(src_file, dst_file)


# Markers pub prints when it has decided the graph cannot be satisfied, as
# opposed to when it could not find out. Only the first kind is a reason to
# skip an app: the second means the roll could not tell, and dropping an app on
# "could not tell" is the misfire this whole family of gates has to avoid.
_UNSOLVABLE = (
    'version solving failed',
    'requires sdk version',
    'doesn\'t support null safety',
)
_CANNOT_TELL = (
    'socketexception', 'connection', 'could not resolve host', 'timed out',
    'temporary failure', 'network is unreachable', 'failed host lookup',
)


def resolve_check(app_dir, recipe_name, timeout=300):
    """Does this app's dependency graph actually solve against the pinned SDK?

    The static gate reads declared constraints, which catches an app that says
    outright it needs a different Dart. It cannot catch an app that declares a
    range the pinned SDK satisfies and still fails to resolve, because a
    dependency of a dependency does not -- for that, something has to run pub.

    Returns a reason when pub says the graph cannot be satisfied, and None
    otherwise. None also covers every case where the answer is unknown: no
    flutter on PATH, a network failure, a timeout, output that does not match
    either shape. A roll that drops apps because pub.dev was briefly
    unreachable would be worse than one that does not check at all.
    """
    import shutil
    import subprocess

    if shutil.which('flutter') is None:
        return None
    # Plain pub get rewrites a stale lockfile, or writes one where none is
    # shipped. Put it back: lockfile_check() and generate_pubcache_inc() run
    # after this and ask what the project ships, not what this resolve made.
    # --no-example: pub otherwise resolves example/ too and rewrites its
    # lockfile, which is outside what is put back. example/ gets its own turn.
    try:
        with _lockfile_preserved(app_dir):
            r = subprocess.run(['flutter', '--suppress-analytics', 'pub', 'get',
                                '--no-example'],
                               cwd=app_dir, capture_output=True, text=True,
                               timeout=timeout)
    except (subprocess.TimeoutExpired, OSError) as e:
        print(f'NOTE: {recipe_name}: could not resolve ({e}); not treating that '
              f'as incompatible')
        return None
    if r.returncode == 0:
        return None

    blob = f'{r.stdout}\n{r.stderr}'.lower()
    if any(m in blob for m in _CANNOT_TELL):
        print(f'NOTE: {recipe_name}: resolve failed for a reason that is not the '
              f'app; not treating that as incompatible')
        return None
    if any(m in blob for m in _UNSOLVABLE):
        first = next((l.strip() for l in f'{r.stdout}\n{r.stderr}'.splitlines()
                      if l.strip().startswith('Because')), '')
        return f'dependencies do not solve against the pinned SDK{": " + first if first else ""}'
    print(f'NOTE: {recipe_name}: pub get failed but said nothing about solving; '
          f'not treating that as incompatible\n{r.stderr.strip()[:300]}')
    return None


class _lockfile_preserved:
    """Restore the pub root's pubspec.lock on exit, or remove one pub wrote."""

    def __init__(self, app_dir):
        root = workspace_root_for(app_dir) or app_dir
        self.lock = os.path.join(root, 'pubspec.lock')

    def __enter__(self):
        self.saved = None
        if os.path.exists(self.lock):
            with open(self.lock, 'rb') as f:
                self.saved = f.read()
        return self

    def __exit__(self, *exc):
        if self.saved is not None:
            with open(self.lock, 'wb') as f:
                f.write(self.saved)
        elif os.path.exists(self.lock):
            os.remove(self.lock)
        return False


def lockfile_check(app_dir, recipe_name, timeout=300):
    """Does the lockfile this app ships still hold against the pinned SDK?

    An SDK roll moves the versions the SDK pins -- flutter_test pins test_api
    exactly -- so a lockfile resolved under the previous SDK can fail
    `pub get --enforce-lockfile` under the new one, and that is what
    do_archive_pub_cache runs. resolve_check() cannot see it: plain pub get
    rewrites the lockfile and succeeds. See #1288.

    Returns pub's reason when the shipped lockfile does not hold, and None
    otherwise: no lockfile (the build resolves one), no flutter, or a failure
    that is not about the lockfile. Not a reason to skip the app -- the fix is
    upstream, or "pubvendor" -- so the caller reports it and generates anyway.
    """
    import shutil
    import subprocess

    root = workspace_root_for(app_dir) or app_dir
    if not os.path.exists(os.path.join(root, 'pubspec.lock')):
        return None
    if shutil.which('flutter') is None:
        return None
    try:
        with _lockfile_preserved(app_dir):
            r = subprocess.run(['flutter', '--suppress-analytics', 'pub', 'get',
                                '--enforce-lockfile', '--no-example'],
                               cwd=app_dir, capture_output=True, text=True,
                               timeout=timeout)
    except (subprocess.TimeoutExpired, OSError) as e:
        print(f'NOTE: {recipe_name}: could not check its lockfile ({e})')
        return None
    if r.returncode == 0:
        return None

    out = f'{r.stdout}\n{r.stderr}'
    if any(m in out.lower() for m in _CANNOT_TELL):
        print(f'NOTE: {recipe_name}: lockfile check failed for a reason that is '
              f'not the lockfile')
        return None
    # pub marks what the lockfile would have to change: + added, > upgraded,
    # < downgraded, - removed. Those lines are the diagnosis; drop the
    # "(x available)" noise. ! is a path override and changes nothing.
    import re
    changes = [re.sub(r'\s*\(\S+ available\)$', '', l.strip())
               for l in r.stdout.splitlines() if re.match(r'[+<>-] \S', l)]
    if changes:
        return 'would change ' + ', '.join(changes)
    first = next((l.strip() for l in r.stderr.splitlines() if l.strip()), '')
    return first or f'pub get --enforce-lockfile exited {r.returncode}'


def workspace_root_for(app_dir):
    """The pub workspace root this app belongs to, or None if it is not a member.

    An app that declares `resolution: workspace` has no lockfile of its own;
    the resolution lives at the root, covers every member, and is where pub
    must be run. The Flutter SDK's own apps are all like this -- one lockfile
    at the SDK root for 78 members -- so an app-directory lookup finds nothing
    and would generate a per-app resolution, which is the wrong unit.

    Found the way pub finds it: walk up looking for a pubspec that names this
    app in its `workspace` list.
    """
    pubspec = os.path.join(app_dir, 'pubspec.yaml')
    if not os.path.isfile(pubspec):
        return None
    spec = get_yaml_obj(pubspec)
    if not spec or spec.get('resolution') != 'workspace':
        return None

    app_dir = os.path.abspath(app_dir)
    current = os.path.dirname(app_dir)
    while True:
        candidate = os.path.join(current, 'pubspec.yaml')
        if os.path.isfile(candidate):
            root_spec = get_yaml_obj(candidate) or {}
            if os.path.relpath(app_dir, current) in (root_spec.get('workspace') or []):
                return current
        parent = os.path.dirname(current)
        if parent == current:
            return None
        current = parent


def melos_overrides(app_dir, repo_root):
    """What `melos bootstrap` writes to the app's pubspec_overrides.yaml.

    Melos before pub workspaces points each package at the in-repo copy of
    every sibling it depends on.  Without that, an example resolves the
    published plugin and the lockfile pins code other than what SRCREV
    checks out; the build passes and tests the wrong code.  The roll writes
    the same file, resolves with it and ships it.

    Siblings come from the `packages` globs in melos.yaml: the app's own
    dependencies and dev_dependencies, and the dependencies of those,
    transitively.  {} for a repo without melos.yaml, and for a pub
    workspace member, which resolves at the root with no overrides.
    """
    import glob

    melos = os.path.join(repo_root, 'melos.yaml')
    if not os.path.isfile(melos) or workspace_root_for(app_dir):
        return {}
    cfg = get_yaml_obj(melos) or {}
    ignore = set()
    for pattern in cfg.get('ignore') or []:
        ignore.update(os.path.normpath(p) for p in
                      glob.glob(os.path.join(repo_root, pattern)))
    local = {}
    for pattern in cfg.get('packages') or []:
        for d in glob.glob(os.path.join(repo_root, pattern)):
            d = os.path.normpath(d)
            spec = os.path.join(d, 'pubspec.yaml')
            if d in ignore or not os.path.isfile(spec):
                continue
            name = (get_yaml_obj(spec) or {}).get('name')
            if name:
                local.setdefault(name, d)

    def deps(d, dev):
        spec = get_yaml_obj(os.path.join(d, 'pubspec.yaml')) or {}
        names = list(spec.get('dependencies') or {})
        if dev:
            names += list(spec.get('dev_dependencies') or {})
        return [n for n in names if n in local]

    app_dir = os.path.normpath(app_dir)
    own = (get_yaml_obj(os.path.join(app_dir, 'pubspec.yaml')) or {}).get('name')
    todo = deps(app_dir, True)
    found = {}
    while todo:
        name = todo.pop()
        if name == own or name in found:
            continue
        found[name] = os.path.relpath(local[name], app_dir)
        todo += deps(local[name], False)
    return dict(sorted(found.items()))


# No production-ready webview yet: an app that reaches one, directly or
# through any dependency, gets no recipe.  By name, since the packages are
# many and unrelated: webview_flutter*, desktop_webview_window,
# flutter_inappwebview*, webview_cef and the rest.
WEBVIEW = re.compile(r'webview|web_view')


def webview_chain(app_dir, app_name):
    """The dependency path from the app to a webview package, or None.

    Walks the app's own graph from `flutter pub deps --json`, not the
    lockfile: a pub workspace shares one lockfile across its members, and
    one member's webview would drop all of them.  Dev dependencies do not
    ship and are not followed.
    """
    import json
    import subprocess

    try:
        r = subprocess.run(['flutter', 'pub', 'deps', '--json'], cwd=app_dir,
                           capture_output=True, text=True)
        graph = json.loads(r.stdout[r.stdout.index('{'):])
    except (OSError, ValueError) as e:
        print(f'WARNING: {app_name}: pub deps failed, webview not checked: {e}')
        return None
    packages = {p['name']: p for p in graph.get('packages', [])}

    def deps(name):
        p = packages.get(name) or {}
        if p.get('kind') == 'root':
            return p.get('directDependencies') or []
        return p.get('dependencies') or []

    parent = {app_name: None}
    todo = [app_name]
    while todo:
        name = todo.pop(0)
        if name != app_name and WEBVIEW.search(name):
            chain = []
            while name:
                chain.append(name)
                name = parent[name]
            return chain[::-1]
        for d in deps(name):
            if d not in parent:
                parent[d] = name
                todo.append(d)
    return None


def write_pubspec_overrides(path, overrides):
    with open(path, 'w') as f:
        f.write('# Generated by meta-flutter tools/create_recipes.py, as\n'
                '# melos bootstrap would.\n')
        f.write('dependency_overrides:\n')
        for name, rel in overrides.items():
            f.write(f'  {name}:\n    path: {rel}\n')


def generate_pubcache_inc(app_dir, recipe_name, output_path,
                          always_resolve=False, overrides=None) -> bool:
    """Emit the SRC_URI fragment for an app's pub cache.

    Two cases, which used to be one. An app that ships no pubspec.lock has
    nothing to preserve: the layer resolves for it anyway, per build and with
    the network (conf/include/common.inc creates one when absent), so doing it
    once here and committing the result is strictly better -- one resolution
    everyone shares instead of one per builder.

    An app that does ship a lockfile is different. Deleting it substitutes this
    layer's resolution for the author's, including any pin they added to avoid
    a bad version. Try theirs first, against the SDK this layer pins, and
    re-resolve only when it will not hold. Which of the two happened is
    recorded in the fragment header and printed here, because the resulting
    .inc looks identical either way. See #861.

    Set "pubvendor": "resolve" in flutter-apps.json for an app whose committed
    lockfile must always be replaced.

    overrides, from melos_overrides(), are written to the app's
    pubspec_overrides.yaml before resolving and shipped beside the lockfile.

    Needs `flutter` on PATH, and only for apps that opt in.
    """
    import shutil
    import subprocess
    import sys

    if shutil.which('flutter') is None:
        print_banner(
            f'ERROR: {recipe_name}: "pubvendor" needs flutter on PATH to '
            f'resolve against the pinned SDK')
        return False

    def resolve(*args):
        return subprocess.run(['flutter', 'pub', 'get', *args], cwd=resolve_dir,
                              capture_output=True, text=True)

    if overrides:
        write_pubspec_overrides(os.path.join(app_dir, 'pubspec_overrides.yaml'),
                                overrides)

    # A workspace member resolves at the root, not in its own directory.
    workspace = workspace_root_for(app_dir)
    resolve_dir = workspace or app_dir
    lock = os.path.join(resolve_dir, 'pubspec.lock')
    shipped = os.path.exists(lock)
    ws = ' (pub workspace)' if workspace else ''

    if not shipped:
        provenance = f'created by the roll; none is shipped{ws}'
        r = resolve()
    elif always_resolve:
        provenance = f're-resolved by the roll (pubvendor: resolve){ws}'
        os.remove(lock)
        r = resolve()
    else:
        # --enforce-lockfile fails rather than silently rewriting, which is
        # exactly the question being asked: does the author's resolution still
        # hold against the SDK this layer pins?
        r = resolve('--enforce-lockfile')
        if r.returncode == 0:
            provenance = f"the project's own, unchanged{ws}"
        else:
            print(f'NOTE: {recipe_name}: the committed lockfile does not hold '
                  f'against the pinned SDK, re-resolving')
            provenance = f're-resolved by the roll; the shipped one did not hold{ws}'
            os.remove(lock)
            r = resolve()

    if r.returncode != 0 or not os.path.exists(lock):
        # Not fatal: an app that cannot resolve against the pinned SDK is a
        # fact about that app, and one of them must not block a whole roll.
        print(f'WARNING: {recipe_name}: pub get failed, no fragment written\n'
              f'{r.stderr.strip()[:400]}')
        return False

    sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'pubvendor'))
    import pubvendor
    from common import OVERRIDE_STYLE

    out = os.path.join(output_path, f'{recipe_name}-pubcache.inc')
    rc = pubvendor.main(['-i', lock, '-o', out, '--style', OVERRIDE_STYLE,
                         '--provenance', provenance])
    if rc != 0:
        print(f'WARNING: {recipe_name}: pubvendor failed, no fragment written')
        return False

    # Ship the lockfile the fragment was generated from. The resolution above
    # happened in this clone, which is not what the recipe builds -- that
    # fetches the app at SRCREV, with whatever lockfile it has there, if any.
    # Without this the two can disagree and pub-cache.bbclass stops the build
    # on the mismatch it exists to catch.
    shutil.copyfile(lock, os.path.join(output_path, f'{recipe_name}-pubspec.lock'))
    if overrides:
        shutil.copyfile(os.path.join(app_dir, 'pubspec_overrides.yaml'),
                        os.path.join(output_path,
                                     f'{recipe_name}-pubspec_overrides.yaml'))
    print(f'{recipe_name}: wrote {os.path.basename(out)} + pubspec.lock '
          f'(lockfile: {provenance})')
    generate_crates_inc(resolve_dir, recipe_name, output_path)
    return True


def cargo_hook_locks(pub_root):
    """Cargo.lock of each hook package that builds with cargo.

    The rule flutter-app-native.bbclass uses at build time: a package with
    hook/build.dart, and a Cargo.toml and Cargo.lock at its root, up to two
    directories above it, or in a directory directly below it.  Read from the
    resolution pub left in pub_root.
    """
    import json
    import urllib.parse

    dart_tool = os.path.join(pub_root, '.dart_tool')
    try:
        with open(os.path.join(dart_tool, 'package_config.json')) as f:
            packages = json.load(f)['packages']
    except (OSError, ValueError, KeyError):
        return []
    locks = set()
    for p in packages:
        uri = p.get('rootUri', '')
        if uri.startswith('file://'):
            root = urllib.parse.unquote(uri[len('file://'):])
        else:
            root = os.path.normpath(os.path.join(dart_tool,
                                                 urllib.parse.unquote(uri)))
        if not os.path.isfile(os.path.join(root, 'hook', 'build.dart')):
            continue
        crates = [root, os.path.dirname(root),
                  os.path.dirname(os.path.dirname(root))]
        crates += sorted(os.path.join(root, n) for n in os.listdir(root)
                         if not n.startswith('.')
                         and os.path.isdir(os.path.join(root, n)))
        for crate in crates:
            if all(os.path.isfile(os.path.join(crate, n))
                   for n in ('Cargo.toml', 'Cargo.lock')):
                locks.add(os.path.join(crate, 'Cargo.lock'))
                break
    return sorted(locks)


def parse_cargo_lock(path):
    """The [[package]] tables of a Cargo.lock, as dicts of their string keys.

    Hand-parsed: tomllib is 3.11 and the tools run on 3.10.  A lockfile is
    flat -- string values, and a dependencies array this does not need.
    """
    import re

    packages = []
    cur = None
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line == '[[package]]':
                cur = {}
                packages.append(cur)
            elif line.startswith('['):
                cur = None
            elif cur is not None:
                m = re.match(r'^([A-Za-z0-9_-]+)\s*=\s*"(.*)"$', line)
                if m:
                    cur[m.group(1)] = m.group(2)
    return packages


def cargo_crates(lock_paths):
    """Registry crates and git checkouts the lockfiles need.

    Returns (registry, git): registry is sorted (name, version, checksum);
    git is sorted (name, url, rev), one per repository and revision, named
    after the repository.  Path packages, the hook's own crate among them,
    come with the source and are skipped.
    """
    import re

    registry = set()
    git = {}
    for path in lock_paths:
        for p in parse_cargo_lock(path):
            source = p.get('source', '')
            if source.startswith('registry+'):
                registry.add((p['name'], p['version'], p.get('checksum', '')))
            elif source.startswith('git+'):
                m = re.match(r'^git\+([^?#]+)(?:\?[^#]*)?#([0-9a-f]{40})$', source)
                if not m:
                    raise ValueError(f'{path}: cannot read git source {source}')
                url, rev = m.group(1), m.group(2)
                git[(url, rev)] = None
    named = []
    used = set()
    for url, rev in sorted(git):
        base = re.sub(r'\.git$', '', url.rstrip('/').rsplit('/', 1)[-1])
        name = re.sub(r'[^A-Za-z0-9]', '-', base).lower()
        n, i = name, 2
        while n in used:
            n, i = f'{name}-{i}', i + 1
        used.add(n)
        named.append((n, url, rev))
    return sorted(registry), named


def generate_crates_inc(pub_root, recipe_name, output_path) -> bool:
    """Emit <recipe>-crates.inc for an app's cargo build hooks.

    The crates come through SRC_URI like the pub packages, so do_compile
    builds the hook offline.  crate:// URLs unpack to
    ${UNPACKDIR}/cargo_home/bitbake, which flutter-app-native points cargo
    at; a git dependency unpacks under cargo-git/, and the class replaces
    its source with that checkout.
    No cargo hook, no fragment, and a stale one is removed.
    """
    out = os.path.join(output_path, f'{recipe_name}-crates.inc')
    locks = cargo_hook_locks(pub_root)
    if not locks:
        if os.path.exists(out):
            os.remove(out)
        return False
    registry, git = cargo_crates(locks)
    lines = [f'# Generated by the roll from the Cargo.lock of each cargo build '
             f'hook.', '', 'SRC_URI += " \\']
    for name, version, _ in registry:
        lines.append(f'    crate://crates.io/{name}/{version} \\')
    for name, url, _ in git:
        proto = url.split('://', 1)
        lines.append(f'    git://{proto[1]};protocol={proto[0]};nobranch=1;'
                     f'name={name};destsuffix=cargo-git/{name} \\')
    lines.append('"')
    for name, version, checksum in registry:
        if checksum:
            lines.append(f'SRC_URI[{name}-{version}.sha256sum] = "{checksum}"')
    for name, _, rev in git:
        lines.append(f'SRCREV_{name} = "{rev}"')
    if git:
        names = '_'.join(n for n, _, _ in git)
        lines.append(f'SRCREV_FORMAT ??= "default_{names}"')
    with open(out, 'w') as f:
        f.write('\n'.join(lines) + '\n')
    print(f'{recipe_name}: wrote {os.path.basename(out)}: '
          f'{len(registry)} crates, {len(git)} git')
    return True


def app_src_files(src_files, flutter_application_path):
    """An app's src_files entries.  The key "*" names every app of the repo:
    a patch to a pub workspace changes the lockfile they all share, so each
    of their recipes has to apply it.  It comes before the app's own."""
    if not src_files:
        return []
    return (src_files.get('*') or []) + (src_files.get(flutter_application_path) or [])


def apply_src_patches(directory: str, flutter_application_path: str,
                      src_folder: str, src_files: dict, patch_dir: str) -> bool:
    """Apply an app's src_files patches to its clone.

    The recipe applies them in do_patch, so the tree the roll reads and
    vendors has to be the patched one too: a patch that changes pubspec.yaml
    changes what resolves.  Applied once per clone; a second app sharing the
    patches finds them already in.  Returns False if one does not apply.
    """
    import subprocess

    if not (patch_dir and src_folder and src_files):
        return True
    for entry in app_src_files(src_files, flutter_application_path):
        name = entry.split(';')[0]
        if not name.endswith('.patch'):
            continue
        patch = os.path.abspath(os.path.join(patch_dir, src_folder, name))
        reverse = subprocess.run(['git', '-C', directory, 'apply', '-R', '--check', patch],
                                 capture_output=True)
        if reverse.returncode == 0:
            continue
        rc = subprocess.run(['git', '-C', directory, 'apply', patch],
                            capture_output=True, text=True)
        if rc.returncode != 0:
            print(f'ERROR: {name} does not apply to {directory}: {rc.stderr.strip()}')
            return False
        print(f'applied: {name}')
    return True


def create_recipe(directory,
                  pubspec_yaml,
                  flutter_application_path,
                  org, unit, submodules, url, lfs, branch, commit,
                  license_file, license_type, license_md5,
                  author,
                  recipe_folder,
                  output_path,
                  rdepends_list,
                  output_path_override_list,
                  compiler_requires_network_list,
                  src_folder,
                  src_files,
                  variables,
                  patch_dir,
                  pubvendor=False,
                  generate_recipes=True,
                  allow_webview=False) -> str:
    is_web = False
    # TODO detect web

    if not apply_src_patches(directory, flutter_application_path,
                             src_folder, src_files, patch_dir):
        return ''

    # pubspec.yaml key/values
    yaml_obj = get_yaml_obj(pubspec_yaml)
    if len(yaml_obj) == 0:
        print(f'Invalid YAML: {pubspec_yaml}')
        return ''

    project_name = yaml_obj.get('name')
    project_description = yaml_obj.get('description')
    project_homepage = yaml_obj.get('repository')
    project_issue_tracker = yaml_obj.get('issue_tracker')
    project_version = yaml_obj.get('version')

    if output_path_override_list and flutter_application_path in output_path_override_list:
        output_path = os.path.join(output_path, output_path_override_list[flutter_application_path])
        if recipe_folder:
            output_path = os.path.join(str(output_path), recipe_folder)
        print(f'Output Path: {output_path}')
    elif recipe_folder:
        output_path = os.path.join(output_path, 'recipes-graphics', 'flutter-apps', recipe_folder)
    else:
        output_path = os.path.join(output_path, 'recipes-graphics', 'flutter-apps')

    make_sure_path_exists(str(output_path))

    recipe_name = get_recipe_name(org, unit, flutter_application_path, project_name)

    # A fragment that failed to generate must not leave behind a recipe that
    # `require`s it -- a missing include is a parse error for the whole layer,
    # so one bad app would take the rest down with it.
    overrides = melos_overrides(os.path.dirname(pubspec_yaml), directory) \
        if pubvendor else {}
    # A workspace member's lockfile is the root's, and pub resolves there.
    workspace = workspace_root_for(os.path.dirname(pubspec_yaml)) \
        if pubvendor else None
    pub_dir = '${S}'
    if workspace:
        rel = os.path.relpath(workspace, directory)
        if rel != '.':
            pub_dir = f'${{S}}/{rel}'
    else:
        pub_dir = '${S}/${FLUTTER_APPLICATION_PATH}'
    if pubvendor:
        # "pubvendor": "resolve" means always replace the committed lockfile;
        # plain true means keep it when it still holds. Read before the
        # reassignment below turns this into the bool the rest of the function
        # tests.
        pubvendor = generate_pubcache_inc(
            app_dir=os.path.dirname(pubspec_yaml),
            recipe_name=recipe_name,
            output_path=output_path,
            always_resolve=(pubvendor == 'resolve'),
            overrides=overrides)

    if pubvendor and not allow_webview:
        chain = webview_chain(os.path.dirname(pubspec_yaml), project_name)
        if chain:
            print(f'SKIP: {recipe_name}: needs a webview: {" -> ".join(chain)}')
            for suffix in ('-pubcache.inc', '-pubspec.lock',
                           '-pubspec_overrides.yaml'):
                stale = os.path.join(output_path, recipe_name + suffix)
                if os.path.exists(stale):
                    os.remove(stale)
            return ''

    # An app whose recipe is maintained by hand, but whose vendored pub cache
    # should still follow the pinned SDK. The generator emits `inherit
    # flutter-app` and nothing else -- no flutter-app-native, no extra tasks --
    # so generating over such a recipe would quietly drop whatever made it work.
    # Vendor the cache, leave the recipe alone.
    if not generate_recipes:
        return ''

    if project_version is not None:
        version = project_version.split('+')
        filename = f'{output_path}/{recipe_name}_{version[0]}.bb'
    else:
        filename = f'{output_path}/{recipe_name}_git.bb'

    print(f'pubspec_yaml: {pubspec_yaml}')
    print(f'filename: {filename}')
    with open(filename, "w") as f:
        f.write('#\n')
        f.write('# Copyright (c) 2020-2025 Joel Winarske\n')
        f.write('#\n')
        f.write('# SPDX-License-Identifier: MIT\n')
        f.write('#\n')
        f.write('\n')

        if project_name:
            project_name = project_name.strip()
        if project_description:
            project_description = project_description.strip()
        if author:
            author = author.strip()
        if project_homepage:
            project_homepage = project_homepage.strip()
        if project_issue_tracker:
            project_issue_tracker = project_issue_tracker.strip()

        f.write(f'SUMMARY = "{project_name}"\n')
        f.write(f'DESCRIPTION = "{project_description}"\n')
        f.write(f'AUTHOR = "{author}"\n')
        f.write(f'HOMEPAGE = "{project_homepage}"\n')
        f.write(f'BUGTRACKER = "{project_issue_tracker}"\n')

        f.write('SECTION = "graphics"\n')
        f.write('\n')

        # oe-core warns that a bare CLOSED is deprecated and suggests
        # LicenseRef-<pn>-CLOSED. Do not take that suggestion here: a license
        # ref has to resolve, either to a file in COMMON_LICENSE_DIR or through
        # NO_GENERIC_LICENSE, and an app with no license file upstream has
        # neither. The ref would then fail license-format, which is an error by
        # default, so following the advice trades a warning for a broken build.
        # CLOSED stays until such an app grows a license worth pointing at.
        f.write(f'LICENSE = "{license_type}"\n')
        if license_type != 'CLOSED':
            f.write(f'LIC_FILES_CHKSUM = "file://{license_file};md5={license_md5}"\n')

        f.write('\n')
        f.write(f'SRCREV = "{commit}"\n')

        if submodules:
            fetcher = 'gitsm'
        else:
            fetcher = 'git'
        if lfs:
            lfs_option = 'lfs=1'
        else:
            lfs_option = 'lfs=0'
        if branch:
            branch_option = f'branch={branch}'
        else:
            branch_option = f'nobranch=1'

        # Only the app's own entries: in a repo where some apps have them,
        # the others used to get an unterminated SRC_URI string.
        if patch_dir and app_src_files(src_files, flutter_application_path):
            f.write('SRC_URI = " \\\n')
            f.write(f'    {fetcher}://{url};{lfs_option};{branch_option};protocol=https \\\n')
            files = app_src_files(src_files, flutter_application_path)
            if files:
                for file in files:
                    if src_folder:
                        copy_src_file(file, src_folder, patch_dir, str(output_path))
                        f.write(f'    file://{src_folder}/{file} \\\n')
                    else:
                        f.write(f'    {file} \\\n')
                f.write('\"\n')
        else:
            f.write(f'SRC_URI = "{fetcher}://{url};{lfs_option};{branch_option};protocol=https"\n')
        f.write('\n')

        if GIT_S:
            f.write(f'S = "{GIT_S}"\n')
            f.write('\n')

        # detect melos.  A vendored app resolves offline, with
        # melos_overrides() standing in for bootstrap.
        if not pubvendor and os.path.isfile(directory + '/melos.yaml'):
            f.write('PUB_CACHE_EXTRA_ARCHIVE_PATH = "${WORKDIR}/pub_cache/bin"\n')
            f.write('PUB_CACHE_EXTRA_ARCHIVE_CMD = "flutter pub global activate melos; \\\n')
            f.write('    melos bootstrap"\n')
            f.write('\n')

        f.write(f'PUBSPEC_APPNAME = "{project_name}"\n')
        f.write(f'FLUTTER_APPLICATION_INSTALL_SUFFIX = "{recipe_name}"\n')
        if pubvendor:
            # The fragment is generated from this app's lockfile, and
            # pub-cache.bbclass refuses to build if the in-tree lockfile no
            # longer matches it -- so the lockfile has to survive do_unpack
            # rather than be deleted here.
            f.write(f'PUBSPEC_IGNORE_LOCKFILE = "0"\n')
        else:
            f.write(f'PUBSPEC_IGNORE_LOCKFILE = "1"\n')

        f.write(f'FLUTTER_APPLICATION_PATH = "{flutter_application_path}"\n')

        # variables
        if variables:
            values = variables.get(flutter_application_path) or []
            for var in values:
                f.write(f'{var}\n')
        f.write('\n')

        if is_web:
            f.write('inherit flutter-web\n')
        else:
            f.write('inherit flutter-app\n')

        if pubvendor:
            f.write('\n')
            f.write('FILESEXTRAPATHS:prepend := "${THISDIR}:"\n')
            f.write(f'SRC_URI += "file://{recipe_name}-pubspec.lock"\n')
            f.write(f'require {recipe_name}-pubcache.inc\n')
            # generate_pubcache_inc() wrote it, or removed a stale one.
            if os.path.exists(os.path.join(output_path, f'{recipe_name}-crates.inc')):
                f.write(f'require {recipe_name}-crates.inc\n')
            f.write('inherit pub-cache\n')
            f.write(f'PUBSPEC_APP_DIR = "{pub_dir}"\n')
            f.write(f'PUBSPEC_LOCK_FILE = "{recipe_name}-pubspec.lock"\n')
            if overrides:
                f.write(f'SRC_URI += "file://{recipe_name}-pubspec_overrides.yaml"\n')
                f.write(f'PUBSPEC_OVERRIDES_FILE = "{recipe_name}-pubspec_overrides.yaml"\n')

        if rdepends_list and flutter_application_path in rdepends_list:
            rdepends = rdepends_list[flutter_application_path]
            f.write('\n')
            f.write('RDEPENDS:${PN} += " \\\n')
            for rdepend in rdepends:
                f.write(f'    {rdepend} \\\n')
            f.write(f'"\n')

        if compiler_requires_network_list and flutter_application_path in compiler_requires_network_list:
            f.write('\n')
            f.write('do_compile[network] = True\n')
            f.write('\n')

        return recipe_name


def create_package_group(org, unit, recipes,
                         output_path_override_list,
                         output_path):
    """Create package group file"""
    print_banner("Creating Package Group recipe")

    recipe_name = get_recipe_name(org, unit, '', None)
    # basename only: the replace used to run over the whole path, so an
    # output_path with an underscore in it named a directory that does not
    # exist. No path in the layer has one, so it never bit.
    filename = os.path.join(
        output_path, f'packagegroup-{recipe_name}.bb'.replace('_', '-'))

    with open(filename, "w") as f:
        f.write('#\n')
        f.write('# Copyright (c) 2020-2025 Joel Winarske\n')
        f.write('#\n')
        f.write('# SPDX-License-Identifier: MIT\n')
        f.write('#\n')
        f.write('\n')
        f.write(f'SUMMARY = "Package of Flutter {org} {unit} apps"\n')
        f.write('\n')
        f.write('PACKAGE_ARCH = "${MACHINE_ARCH}"\n')
        f.write('\n')
        f.write('inherit packagegroup\n')
        f.write('\n')
        f.write('RDEPENDS:${PN} += " \\\n')
        # sorted by recipe name rather than in traversal order: one obvious
        # invariant a reader can check, and it holds however the caller found
        # the apps. See #974.
        for item in sorted(recipes, key=lambda i: i[0]):
            recipe = item[0]

            # don't include custom path based recipes in package recipe
            if output_path_override_list:
                flutter_app_path = item[1]
                if flutter_app_path in output_path_override_list:
                    continue
            f.write(f'    {recipe} \\\n')
        f.write('"\n')


def create_yocto_recipes(directory,
                         license_file, license_type, license_md5,
                         author,
                         recipe_folder,
                         output_path,
                         package_output_path,
                         ignore_list,
                         rdepends_list,
                         output_path_override_list,
                         compiler_requires_network_list,
                         src_folder,
                         src_files,
                         entry_files,
                         variables,
                         patch_dir,
                         pubvendor=False,
                         generate_recipes=True,
                         resolve_all=False,
                         include_list=None,
                         allow_webview=False):
    """Create bb recipe for each pubspec.yaml file in path.

    include_list, when given, names the only apps that get a recipe.  For a
    repo where nearly everything is skipped, such as flutter/codelabs, which
    keeps a copy of each app per tutorial step.  An entry that names no app
    fails the repo, so an app moved upstream is not dropped unseen.
    """
    import glob

    print_banner("Creating Yocto Recipes")

    if not directory.endswith('/'):
        directory += '/'

    print(f'ignore_list: {ignore_list}')
    print(f'include_list: {include_list}')
    included = set()
    print(f'rdepends_list: {rdepends_list}')
    print(f'output_path_override_list: {output_path_override_list}')
    print(f'compiler_requires_network_list: {compiler_requires_network_list}')
    print(f'src_folder: {src_folder}')
    print(f'src_files: {src_files}')
    print(f'entry_files: {entry_files}')
    print(f'variables: {variables}')
    print(f'patch_dir: {patch_dir}')

    #
    # Get repo variables
    #
    org, unit, submodules, url, lfs, branch, commit = get_repo_vars(directory)

    #
    # Iterate all pubspec.yaml files
    #
    recipes = []
    # An app whose declared environment excludes the pinned SDK cannot work
    # here, and generating a recipe for it just moves the discovery to a build
    # failure and then to a hand-written 'ignore' entry weeks later. Gate it
    # with a reason instead. Reported at the end rather than silently: an app
    # disappearing from the layer with no trace is the thing to avoid. See #850.
    pinned_flutter, pinned_dart = sdk_constraint.pinned_versions()
    incompatible = []
    stale_locks = []

    # sorted: iglob returns directory order, which is the filesystem's and not
    # stable between machines or after a re-clone. Recipe content does not
    # depend on it, but the packagegroup's entry order did, so every roll
    # produced a diff that was pure noise and hid the real one. See #974.
    for filename in sorted(glob.iglob(directory + '**/pubspec.yaml',
                                      recursive=True)):

        # handle invalid pubspec.yaml files
        yaml_obj = get_yaml_obj(filename)
        if len(yaml_obj) == 0:
            print(f'Invalid YAML: {filename}')
            continue

        reason = sdk_constraint.excluded_reason(
            yaml_obj, pinned_flutter, pinned_dart)
        if not reason:
            # An app can declare a range the pinned SDK satisfies and still
            # fail to resolve because something it depends on does not.
            # Dependencies by path are free to check, since their pubspecs are
            # already on disk. See #850.
            reason = sdk_constraint.path_dependency_reason(
                os.path.dirname(filename), yaml_obj,
                pinned_flutter, pinned_dart, get_yaml_obj)
        if not reason and resolve_all:
            # Dependencies from pub are not free: knowing whether those solve
            # means running pub, once per app. Off by default so a roll being
            # watched stays quick, on for the unattended one, where the time
            # costs nobody anything and an unexplained build failure costs
            # most.
            reason = resolve_check(os.path.dirname(filename),
                                   os.path.relpath(filename, directory))
        if reason:
            incompatible.append((os.path.relpath(filename, directory), reason))
            continue

        path_tokens = filename.split('/')

        if path_tokens[-1] != 'pubspec.yaml':
            print_banner(f'ERROR: invalid {filename}')
            return ''

        # get relative path
        directory_tokens = directory.split('/')
        # remove end null entry
        del directory_tokens[-1]

        # copy list
        app_path = path_tokens
        for i in range(len(directory_tokens)):
            del app_path[0]
        flutter_application_path = '/'.join(app_path[:-1])

        entry_file = 'main.dart'
        if entry_files:
            if flutter_application_path in entry_files:
                entry_file = entry_files.get(f'{flutter_application_path}')[0]

        lib_main_dart = os.path.join(directory, flutter_application_path, 'lib', entry_file)
        if not os.path.exists(lib_main_dart):
            continue

        # filtering
        if ignore_list and flutter_application_path in ignore_list:
            print(f'Ignoring: {flutter_application_path}')
            continue
        if include_list is not None:
            if flutter_application_path not in include_list:
                continue
            included.add(flutter_application_path)

        if resolve_all and not pubvendor:
            # Here rather than beside resolve_check(): only what gets a recipe
            # is worth reporting. A vendored app needs no report either --
            # generate_pubcache_inc() replaces a lockfile that does not hold.
            stale = lockfile_check(os.path.dirname(filename),
                                   os.path.relpath(filename, directory))
            if stale:
                stale_locks.append((os.path.relpath(filename, directory), stale))

        recipe = create_recipe(directory=directory,
                               pubspec_yaml=filename,
                               flutter_application_path=flutter_application_path,
                               org=org, unit=unit, submodules=submodules, url=url, lfs=lfs, branch=branch,
                               commit=commit,
                               license_file=license_file, license_type=license_type, license_md5=license_md5,
                               author=author,
                               recipe_folder=recipe_folder,
                               output_path=output_path,
                               rdepends_list=rdepends_list,
                               output_path_override_list=output_path_override_list,
                               compiler_requires_network_list=compiler_requires_network_list,
                               src_folder=src_folder,
                               src_files=src_files,
                               variables=variables,
                               patch_dir=patch_dir,
                               pubvendor=pubvendor,
                               generate_recipes=generate_recipes,
                               allow_webview=allow_webview)

        if recipe != '':
            recipes.append([recipe, flutter_application_path])

    missing = sorted(set(include_list or ()) - included)
    if missing:
        raise ValueError(f'"include" names no app at: {", ".join(missing)}')

    # No recipes, no packagegroup. A hand-written repo would otherwise get
    # one with an empty RDEPENDS, named for the repo rather than for any
    # recipe that exists.
    if generate_recipes:
        create_package_group(org, unit, recipes,
                             output_path_override_list,
                             package_output_path)

    if incompatible:
        print(f'\n{len(incompatible)} app(s) skipped: the pinned SDK is '
              f'outside their declared environment')
        for rel, reason in sorted(incompatible):
            print(f'  {os.path.dirname(rel) or "."}: {reason}')

    if stale_locks:
        print(f'\n{len(stale_locks)} app(s) ship a pubspec.lock that does not '
              f'hold against Flutter {pinned_flutter}; do_archive_pub_cache '
              f'fails on each until upstream regenerates it under this SDK, or '
              f'"pubvendor" is set in flutter-apps.json')
        for rel, why in sorted(stale_locks):
            print(f'  {os.path.dirname(rel) or "."}: {why}')

    print_banner("Creating Yocto Recipes done.")


if __name__ == "__main__":
    from common import check_python_version

    check_python_version()

    main()
