# Copyright (c) 2023 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

DEPENDS += " \
    ca-certificates-native \
    flutter-sdk-native \
    unzip-native \
    "

FLUTTER_APPLICATION_PATH ??= ""

# Directory pub resolves from, relative to S. Defaults to the application, which
# is where a standalone package resolves. A pub workspace member resolves from
# the workspace root instead -- its own directory has no lockfile and pub
# refuses to operate there -- so such a recipe points this at the root and
# leaves FLUTTER_APPLICATION_PATH on the member.
FLUTTER_PUB_ROOT ??= "${FLUTTER_APPLICATION_PATH}"
FLUTTER_PREBUILD_CMD ??= ""

PUB_CACHE_EXTRA_ARCHIVE_CMD ??= ""
PUB_CACHE_EXTRA_ARCHIVE_PATH ??= ""

APP_AOT_EXTRA ??= ""
APP_AOT_ENTRY_FILE ??= "main.dart"
APP_GEN_SNAPSHOT_FLAGS ??= ""
APP_CONFIG ??= ""

FLUTTER_APP_RUNTIME_MODES ?= "release"

FLUTTER_APPLICATION_INSTALL_PREFIX ??= "${datadir}/flutter"
FLUTTER_APPLICATION_INSTALL_SUFFIX ??= "${PUBSPEC_APPNAME}"
FLUTTER_INSTALL_DIR = "${FLUTTER_APPLICATION_INSTALL_PREFIX}/${FLUTTER_APPLICATION_INSTALL_SUFFIX}"

# Where build_app keeps each runtime mode's output for do_install.
FLUTTER_APP_MODES_DIR = "${WORKDIR}/flutter-app-modes"

PUB_CACHE = "${WORKDIR}/pub_cache"
PUB_CACHE_ARCHIVE = ""

PUBSPEC_IGNORE_LOCKFILE ??= "0"

FLUTTER_SDK = "${STAGING_DIR_NATIVE}/usr/share/flutter/sdk"

# The flutter tool re-runs `pub get` on a package whose package_config.json does
# not look newer than the pubspec beside it. That resolve carries no --offline,
# so in a task with no network it hangs until something kills it.
#
# flutter-sdk stamps the staged SDK so the resolution wins that comparison, but
# the stamp cannot be relied on to arrive: mtimes are part of a task's output
# hash only for do_package (see include_timestamps in oe/sstatesig.py), so an
# mtime-only change to the SDK's do_install produces an identical output hash,
# hash equivalence calls the task equivalent, and a builder with warm sstate
# restores the object built before the stamp existed.
#
# So stamp it again here, on the way in, where it always runs.
python flutter_stamp_sdk_resolution() {
    import os

    sdk_root = d.getVar('FLUTTER_SDK')
    if not sdk_root or not os.path.isdir(sdk_root):
        return

    def restamp(path, when):
        # STAGING_DIR_NATIVE is hardlinked from the sysroot-components tree, so
        # utime() here would also move the mtime of a file shared with every
        # other recipe staging this SDK. Break the link first.
        try:
            if os.stat(path).st_nlink > 1:
                tmp = path + '.stamp.tmp'
                with open(path, 'rb') as src, open(tmp, 'wb') as dst:
                    dst.write(src.read())
                os.chmod(tmp, os.stat(path).st_mode & 0o7777)
                os.replace(tmp, path)
            os.utime(path, (when, when))
        except OSError as e:
            bb.warn('could not stamp %s: %s' % (path, e))
            return False
        return True

    stamped = 0
    for root, dirs, files in os.walk(sdk_root):
        if 'package_config.json' not in files:
            continue

        cfg = os.path.join(root, 'package_config.json')
        pubspecs = [os.path.join(root, os.pardir, n)
                    for n in ('pubspec.yaml', 'pubspec.lock')]
        pubspecs = [p for p in pubspecs if os.path.isfile(p)]
        if not pubspecs:
            continue

        newest = max(os.stat(p).st_mtime for p in pubspecs)
        if os.stat(cfg).st_mtime > newest:
            continue

        when = newest + 2
        if restamp(cfg, when):
            stamped += 1
        graph = os.path.join(root, 'package_graph.json')
        if os.path.isfile(graph):
            restamp(graph, when)

    if stamped:
        bb.note('stamped %d package_config.json file(s) in the staged SDK '
                'as newer than their pubspec' % stamped)
}
do_prepare_recipe_sysroot[postfuncs] += "flutter_stamp_sdk_resolution"

require conf/include/clang-utils.inc

python () {
    d.setVar('FLUTTER_SDK_VERSION', get_flutter_sdk_version(d))
}

def getstatusoutput(cmd, cwd, env):
    from subprocess import check_output, CalledProcessError, STDOUT

    try:
        bb.note(f'env: {env}')

        data = check_output(cmd, shell=True, universal_newlines=True, stderr=STDOUT, cwd=cwd, env=env)
        status = 0
    except CalledProcessError as ex:
        data = ex.output
        status = ex.returncode
    if data[-1:] == '\n':
        data = data[:-1]
    return status, data

def run_command(d, cmd, cwd, env):
    import subprocess
    import re

    # replace all consecutive whitespace characters (tabs, newlines etc.) with a single space
    cmd = re.sub(r'\s{2,}', ' ', cmd)

    bb.note(f'Running [{cmd}] in {cwd}')
    (retval, output) = getstatusoutput(cmd, cwd, env)

    formatted_output = '\n  ' + output.replace('\n','\n  ')
    bb.note(f'Output:{formatted_output}')

    if retval:
        # bb.note() reaches only the task's log.do_* file on the builder. CI does
        # not collect those, so a failure here has been arriving as a bare exit
        # code with the diagnosis left behind on the machine -- 'flutter pub get
        # --enforce-lockfile failed: 65' says nothing about which constraint pub
        # objected to. Repeat the tail at error level so the reason travels with
        # the failure. Tail rather than the whole capture because these commands
        # are run with -v and the full output is thousands of lines; the failure
        # is at the end, and the complete text is still in the task log for
        # anyone on the builder. Raise FLUTTER_CMD_FAIL_LOG_LINES if the tail
        # cuts something off.
        limit = int(d.getVar('FLUTTER_CMD_FAIL_LOG_LINES') or 100)
        tail = output.splitlines()[-limit:] if output else []
        if tail:
            elided = '' if len(tail) == len(output.splitlines()) else \
                f' (last {len(tail)}; see log.do_* for the rest)'
            bb.error(f'Output of failed command{elided}:\n  ' + '\n  '.join(tail))
        bb.fatal(f'{cmd} failed: {retval}')

def md5_update_from_dir(directory, hash):
    from pathlib import Path
    assert Path(directory).is_dir()
    for path in sorted(Path(directory).iterdir(), key=lambda p: str(p).lower()):
        hash.update(path.name.encode())
        if path.is_file():
            with open(path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash.update(chunk)
        elif path.is_dir():
            hash = md5_update_from_dir(path, hash)
    return hash

def md5_dir(directory):
    import hashlib
    return md5_update_from_dir(directory, hashlib.md5()).hexdigest()

def get_pub_cache_archive_name(d, app_root):
    """
    Returns unique pub cache archive name
    """
    app_root_md5 = md5_dir(app_root)
    # Vendored crates follow the Cargo.lock files in the source, which a
    # path dependency can keep outside app_root.
    if d.getVar('FLUTTER_NATIVE_CARGO') == '1':
        import hashlib
        h = hashlib.md5(app_root_md5.encode())
        locks = []
        for root, dirs, files in os.walk(d.getVar('S')):
            dirs[:] = [x for x in dirs if not x.startswith('.')]
            if 'Cargo.lock' in files:
                locks.append(os.path.join(root, 'Cargo.lock'))
        for lock in sorted(locks):
            with open(lock, 'rb') as f:
                h.update(f.read())
        app_root_md5 = h.hexdigest()
    pn = d.getVar('PN')
    flutter_sdk_tag = d.getVar('FLUTTER_SDK_TAG')
    pub_cache_archive = f'flutter-pub-cache-{pn}-{app_root_md5}-{flutter_sdk_tag}.tar.bz2'

    workspace = d.getVar('WORKDIR')
    file = os.path.join(workspace, 'PUB_CACHE_ARCHIVE')
    with open(file, 'w+') as f:
        f.write(pub_cache_archive)

    return pub_cache_archive

def flutter_registered_plugins(plugins_json, platform='linux'):
    """
    Returns the plugins listed for platform that need a plugin registrant
    """
    import json
    import re

    if not os.path.isfile(plugins_json):
        return []
    with open(plugins_json, 'r') as f:
        plugins = json.load(f).get('plugins', {}).get(platform, [])

    # flutter build writes dart_plugin_registrant.dart only when a plugin
    # has a dartPluginClass, on any platform, and deletes it otherwise. A
    # plugin made with `flutter create --template=plugin_ffi` has none, as
    # it is loaded through dart:ffi, but it is still listed. Counting every
    # listed plugin would fail an app whose plugins are all like that.
    #
    # The pubspec is searched for the key rather than parsed, so no YAML
    # parser is needed on the build host. A plugin whose pubspec cannot be
    # read is counted, which keeps the check as strict as it was.
    dart_class = re.compile(r'^[^#\n]*\bdartPluginClass\s*:', re.MULTILINE)
    registered = []
    for p in plugins:
        try:
            with open(os.path.join(p['path'], 'pubspec.yaml'), 'r') as f:
                if not dart_class.search(f.read()):
                    continue
        except (KeyError, OSError, UnicodeDecodeError):
            pass
        registered.append(p['name'])
    return registered

def flutter_rooted_package_config(src, dst, root, scheme):
    """
    Writes src to dst with every package root under root renamed to
    scheme:///<path relative to root>
    """
    import json
    import pathlib
    import urllib.parse

    with open(src, 'r') as f:
        config = json.load(f)

    # rootUri is absolute or relative to the config file.
    base = pathlib.Path(os.path.abspath(src)).as_uri()
    for p in config.get('packages', []):
        uri = urllib.parse.urlparse(urllib.parse.urljoin(base, p['rootUri']))
        if uri.scheme != 'file':
            continue
        rel = os.path.relpath(urllib.parse.unquote(uri.path), root)
        if rel == '..' or rel.startswith('../'):
            continue
        rel = '' if rel == '.' else urllib.parse.quote(rel) + '/'
        p['rootUri'] = f'{scheme}:///{rel}'

    with open(dst, 'w') as f:
        json.dump(config, f, indent=2)

def get_archive_pub_cache_environment(d, pub_cache, flutter_sdk):
    """
    Returns environment to use with archive pub caching
    """
    PUB_CACHE_EXPORT_VARS = [
        'HOME', 'PATH',
        'HTTP_PROXY', 'http_proxy',
        'HTTPS_PROXY', 'https_proxy',
        'FTP_PROXY', 'ftp_proxy',
        'FTPS_PROXY', 'ftps_proxy',
        'NO_PROXY', 'no_proxy',
        'ALL_PROXY', 'all_proxy',
        'GIT_PROXY_COMMAND',
        'GIT_SSH',
        'GIT_SSH_COMMAND',
        'GIT_SSL_CAINFO',
        'GIT_SMART_HTTP',
        'SSH_AUTH_SOCK', 'SSH_AGENT_PID',
        'SOCKS5_USER', 'SOCKS5_PASSWD',
        'DBUS_SESSION_BUS_ADDRESS',
        'P4CONFIG',
        'SSL_CERT_FILE',
        'NODE_EXTRA_CA_CERTS',
        'AWS_PROFILE',
        'AWS_ACCESS_KEY_ID',
        'AWS_SECRET_ACCESS_KEY',
        'AWS_ROLE_ARN',
        'AWS_WEB_IDENTITY_TOKEN_FILE',
        'AWS_DEFAULT_REGION',
        'AWS_SESSION_TOKEN',
        'GIT_CACHE_PATH',
        'REMOTE_CONTAINERS_IPC',
        'SSL_CERT_DIR'
        ]
    newenv = {}
    origenv = os.environ
    for name in PUB_CACHE_EXPORT_VARS:
        value = d.getVar(name)
        if not value and origenv:
            value = origenv.get(name)
        if value:
            newenv[name] = value

    # clean existing pub-cache, populate from the flutter-sdk-native pub-cache
    newenv['PUB_CACHE'] = pub_cache

    # required for dart: https://github.com/dart-lang/sdk/issues/41560
    newenv['HOME'] = d.getVar("WORKDIR")

    # required for flutter: https://github.com/flutter/flutter/issues/59430
    newenv['XDG_CONFIG_HOME'] = d.getVar("WORKDIR")

    path = origenv.get('PATH')
    newenv['PATH'] = f'{path}:{flutter_sdk}/bin:{pub_cache}/bin'

    return newenv

#
# Archive Pub Cache
#

addtask archive_pub_cache before restore_pub_cache after do_patch
do_archive_pub_cache[network] = "1"
do_archive_pub_cache[dirs] = "${WORKDIR} ${DL_DIR}"
do_archive_pub_cache[depends] += " \
    flutter-sdk-native:do_populate_sysroot \
    pbzip2-native:do_populate_sysroot \
    tar-native:do_populate_sysroot \
    "
python do_archive_pub_cache() {

    import errno
    import multiprocessing
    import shutil
    from bb.fetch2 import FetchError

    app_root = os.path.join(d.getVar("S"), d.getVar("FLUTTER_APPLICATION_PATH"))
    # pub runs here; for a workspace member this is the workspace root rather
    # than the application. The cache is still keyed on the application, since
    # that identifies what is being built -- one pub root can host several.
    pub_root = os.path.join(d.getVar("S"), d.getVar("FLUTTER_PUB_ROOT"))

    # Skipping needs two things to be true, and the original code checked only
    # the first: the marker has to name what this WORKDIR already built, and
    # that archive has to still be there.
    #
    # Trusting the marker alone was the bug in #653. It records a name from an
    # earlier build, so a bumped SRCREV returned here before the md5 of the new
    # source was ever computed, and the app then built against the previous
    # run's pub cache. Recomputing the name first is what detects that.
    #
    # Trusting the archive alone is wrong the other way. DL_DIR outlives
    # WORKDIR -- it is a shared, persistent mount in CI, while rm_work and
    # cleansstate wipe WORKDIR every build -- so the archive is routinely
    # present when this recipe has done no work at all. Returning there skips
    # the pub cache population below, and do_compile then fails on
    # "flutter config --no-analytics". The name carries PN, the source md5 and
    # the SDK tag but no architecture, so one machine populating DL_DIR was
    # enough to break the rest.
    marker = os.path.join(d.getVar('WORKDIR'), 'PUB_CACHE_ARCHIVE')
    previous = None
    if os.path.exists(marker):
        with open(marker, 'r') as f:
            previous = f.read().strip()

    # Writes the marker as a side effect, so it has to come after the read.
    localfile = get_pub_cache_archive_name(d, app_root)
    localpath = os.path.join(d.getVar("DL_DIR"), localfile)

    # localpath, not the bare name: the original resolved against the cwd and
    # only worked because do_archive_pub_cache[dirs] leaves bitbake in DL_DIR.
    if previous == localfile and os.path.exists(localpath):
        bb.note(f'pub cache already archived for this source: {localfile}')
        return

    pub_cache = d.getVar("PUB_CACHE")
    flutter_sdk = os.path.join(d.getVar("STAGING_DATADIR_NATIVE"), 'flutter/sdk')
    flutter_sdk_pub_cache = os.path.join(flutter_sdk, '.pub-cache')

    shutil.rmtree(pub_cache, ignore_errors=True)
    shutil.copytree(flutter_sdk_pub_cache, pub_cache)

    env = get_archive_pub_cache_environment(d, pub_cache, flutter_sdk)
    bb.note(f'archive_pub_cache_environment: {env}')

    #
    # Remove pubspec.lock file if present
    #
    if d.getVar("PUBSPEC_IGNORE_LOCKFILE") == "1":
        pubspec_lock = os.path.join(pub_root, 'pubspec.lock')
        if os.path.exists(pubspec_lock):
            bb.note('Deleting the pubspec.lock due to PUBSPEC_IGNORE_LOCKFILE = "1"')
            run_command(d, 'rm -rf pubspec.lock', pub_root, env)
        else:
            bb.note('The pubspec.lock file is not present')

    #
    # App hook to include something in archive
    #
    pub_cache_extra_archive_cmd = d.getVar("PUB_CACHE_EXTRA_ARCHIVE_CMD")
    pub_cache_extra_archive_path = d.getVar("PUB_CACHE_EXTRA_ARCHIVE_PATH")
    if len(pub_cache_extra_archive_cmd):
        newenv = env
        if len(pub_cache_extra_archive_path):
            path = newenv['PATH']
            newenv['PATH'] = f'{path}:{pub_cache_extra_archive_path}'
        bb.note(f'Running [{pub_cache_extra_archive_cmd}] in {app_root} with env: {newenv}')
        run_command(d, pub_cache_extra_archive_cmd, app_root, newenv)

    #
    # go online to fetch, then mark offline
    #
    run_command(d, 'flutter config --no-analytics', pub_root, env)
    run_command(d, 'flutter config --no-cli-animations', pub_root, env)
    run_command(d, 'flutter clean', pub_root, env)

    # if no pubspec.lock, create it
    pubspec_lock = os.path.join(pub_root, 'pubspec.lock')
    if not os.path.exists(pubspec_lock):
        run_command(d, 'dart pub --suppress-analytics --directory . get', pub_root, env)

    run_command(d, 'flutter pub get --enforce-lockfile', pub_root, env)
    run_command(d, 'flutter pub get --enforce-lockfile --no-example --offline', pub_root, env)

    # flutter-app-native with FLUTTER_NATIVE_CARGO: the crates of cargo hooks,
    # while there is network.
    if d.getVar('FLUTTER_NATIVE_CARGO') == '1':
        flutter_cargo_vendor(d, pub_root, env)

    # The resolution artifacts (.dart_tool and friends) are written where pub
    # ran, which for a workspace member is the root rather than the member.
    cp_cmd = f'mkdir -p {pub_cache}/.project | true; cp -rT . {pub_cache}/.project/ | true;'
    run_command(d, cp_cmd, pub_root, env)

    bb_number_threads = d.getVar("BB_NUMBER_THREADS", multiprocessing.cpu_count()).strip()
    pack_cmd = f'tar -I \"pbzip2 -p{bb_number_threads}\" -cf {localpath} ./'
    run_command(d, pack_cmd, pub_cache, env)

    if not os.path.exists(localpath):
        raise FetchError(f'The fetch command returned success for pub cache, but {localpath} does not exist?!', localpath)

    if os.path.getsize(localpath) == 0:
        os.remove(localpath)
        raise FetchError(f'The fetch of {localpath} resulted in a zero size file?! Deleting and failing since this is not right.', localpath)
}

#
# Restore Pub Cache
#

addtask restore_pub_cache before do_configure after do_archive_pub_cache
do_restore_pub_cache[dirs] = "${WORKDIR} ${DL_DIR}"
do_restore_pub_cache[depends] += " \
    pbzip2-native:do_populate_sysroot \
    tar-native:do_populate_sysroot \
    "
python do_restore_pub_cache() {

    import multiprocessing
    import shutil
    import subprocess
    from   bb.fetch2 import UnpackError

    app_root = os.path.join(d.getVar("S"), d.getVar("FLUTTER_APPLICATION_PATH"))
    # Mirrors the archive side: the resolution tree goes back where pub ran.
    pub_root = os.path.join(d.getVar("S"), d.getVar("FLUTTER_PUB_ROOT"))

    workspace = d.getVar('WORKDIR')
    file = os.path.join(workspace, 'PUB_CACHE_ARCHIVE')
    localfile = ''
    with open(file, 'r') as f:
        localfile = f.read()
        if not localfile:
            assert False
    localpath = os.path.join(d.getVar("DL_DIR"), localfile)

    bb_number_threads = d.getVar("BB_NUMBER_THREADS", multiprocessing.cpu_count()).strip()
    cmd = f'pbzip2 -dc -p{bb_number_threads} {localpath} | tar x --no-same-owner -f -'
    unpackdir = d.getVar("PUB_CACHE")
    shutil.rmtree(unpackdir, ignore_errors=True)
    bb.utils.mkdirhier(unpackdir)
    path = d.getVar('PATH')
    if path: cmd = f'PATH=\"{path}\" {cmd}'
    bb.note(f'Running [{cmd}] in {unpackdir}')
    ret = subprocess.call(cmd, shell=True, cwd=unpackdir)

    if ret != 0:
        raise UnpackError(f'Unpack command {cmd} failed with return value {ret}', localpath)

    # restore flutter pub get artifacts
    cmd = \
        f'mv .project/.dart_tool {pub_root}/ | true; ' \
        f'mv .project/.packages {pub_root}/ | true; ' \
        f'mv .project/.dart_tool {pub_root}/ | true; ' \
        f'mv .project/.flutter-plugins {pub_root}/ | true; ' \
        f'mv .project/.flutter-plugins-dependencies {pub_root}/ | true; ' \
        f'mv .project/.metadata {pub_root}/ | true; ' \
        f'mv .project/.packages {pub_root}/ | true; ' \
        f'mv .project/pubspec.lock {pub_root}/ | true; ' \
        'rm -rf .project'
    bb.note(f'Running [{cmd}] in {unpackdir}')
    ret = subprocess.call(cmd, shell=True, cwd=unpackdir)

    if ret != 0:
        raise UnpackError(f'Restore .dart_tool command {cmd} failed with return value {ret}', localpath)
}


#
# clean pub cache archive
#
python do_cleanall_append() {

    workspace = d.getVar('WORKDIR')
    file = os.path.join(workspace, 'PUB_CACHE_ARCHIVE')
    if not os.path.exists(file):
        return
    
    localfile = ''
    with open(file, 'r') as f:
        localfile = f.read()
        if not localfile:
            assert False

    localpath = os.path.join(d.getVar("DL_DIR"), localfile)

    bb.note(f'Removing [{localpath}]')

    try:
        os.remove(localpath)
    except OSError:
        pass
}

#
# Compile
#
python do_compile() {

    pubspec_yaml_appname = get_pubspec_yaml_appname(d)
    pubspec_appname = d.getVar("PUBSPEC_APPNAME")
    if pubspec_appname != pubspec_yaml_appname:
        bb.fatal("Set PUBSPEC_APPNAME to match name value in pubspec.yaml")

    flutter_sdk = d.getVar('FLUTTER_SDK')

    env = os.environ
    env['PATH'] = f'{flutter_sdk}/bin:{d.getVar("PATH")}'
    env['PUB_CACHE'] = d.getVar('PUB_CACHE')

    staging_dir_target = d.getVar('STAGING_DIR_TARGET')
    env['PKG_CONFIG_PATH'] = f'{staging_dir_target}/usr/lib/pkgconfig:{staging_dir_target}/usr/share/pkgconfig:{d.getVar("PKG_CONFIG_PATH")}'

    workdir = d.getVar("WORKDIR")
    # required for flutter: https://github.com/flutter/flutter/issues/59430
    env['XDG_CONFIG_HOME'] = f'{workdir}'

    bb.note(f'{env}')

    source_dir = d.getVar('S')
    flutter_application_path = d.getVar('FLUTTER_APPLICATION_PATH')
    source_root = os.path.join(source_dir, flutter_application_path)
    cmd = d.getVar('FLUTTER_PREBUILD_CMD')
    if cmd != '':
        run_command(d, cmd, source_root, env)

    run_command(d, 'flutter config --no-analytics', source_root, env)
    run_command(d, 'flutter config --no-cli-animations', source_root, env)

    # --enforce-lockfile needs a lockfile, and pub's complaint about not having
    # one arrives here rather than at the task that was supposed to supply it.
    # do_archive_pub_cache writes pubspec.lock as a side effect of resolving,
    # but only when it actually resolves: with the archive already in DL_DIR it
    # returns early, and do_restore_pub_cache has to put the lockfile back out
    # of the archive's .project/. Name that here so the next occurrence is one
    # line to read instead of a three-task trail.
    # Either location counts. A third-party app keeps its lockfile beside its
    # pubspec, but an SDK app is a pub workspace member and resolves against the
    # workspace root's -- conf/include/flutter-sdk-app.inc copies that one in
    # through SDK_WORKSPACE_PATHS and no per-member lockfile exists.
    if not any(os.path.exists(os.path.join(root, 'pubspec.lock'))
               for root in (source_root, source_dir)):
        bb.fatal('neither %s nor the workspace root %s has a pubspec.lock, so '
                 'flutter pub get --enforce-lockfile cannot run. It comes either '
                 'from do_archive_pub_cache resolving, or from '
                 'do_restore_pub_cache restoring .project/pubspec.lock out of %s.'
                 % (source_root, source_dir,
                    d.getVar('PUB_CACHE_ARCHIVE') or 'the pub cache archive'))

    run_command(d, 'flutter pub get --enforce-lockfile --no-example --offline -v', source_root, env)

    build_type = d.getVar('BUILD_TYPE')

    if build_type == 'web':
        build_web(d, source_root, env)

    elif build_type == 'app':
        build_app(d, source_dir, flutter_sdk, pubspec_appname, flutter_application_path, staging_dir_target, source_root, env)
}


def build_web(d, source_root, env):

    build_folder = os.path.join(source_root, 'build')
    if os.path.exists(build_folder):
        run_command(d, 'flutter clean', source_root, env)

    flutter_build_args = d.getVar('FLUTTER_BUILD_ARGS')
    run_command(d, f'flutter build web {flutter_build_args}', source_root, env)

    bb.note(f'Flutter build web {flutter_build_args}: Completed')

def versiontuple(v):
    return tuple(map(int, (v.split("."))))

def flutter_native_assets_dir(d, runtime_mode):
    """Where flutter-app-native installs a mode's native assets on target."""
    return (f"{d.getVar('FLUTTER_INSTALL_DIR')}/{d.getVar('FLUTTER_SDK_VERSION')}"
            f"/{runtime_mode}/lib/native_assets")


def flutter_native_assets_on_target(d, path, runtime_mode):
    """A copy of the native assets mapping that names each library by its
    path on target.

    The flutter tool records a bare file name, ["absolute", "libfoo.so"], and
    dlopen resolves that through the linker search path.  Two apps that bundle
    a library of the same name then share whichever copy the search finds
    first, though each was built for its own app.  A path with a slash is
    opened as is.  Returns the copy's path.
    """
    import json
    import os

    with open(path) as f:
        mapping = json.load(f)
    where = flutter_native_assets_dir(d, runtime_mode)
    for assets in mapping.get('native-assets', {}).values():
        for asset, location in assets.items():
            if (isinstance(location, list) and len(location) == 2
                    and location[0] == 'absolute' and '/' not in location[1]):
                assets[asset] = ['absolute', f'{where}/{location[1]}']
    out = os.path.join(d.getVar('WORKDIR'), f'native_assets_{runtime_mode}.json')
    with open(out, 'w') as f:
        json.dump(mapping, f)
    return out


def build_app(d, source_dir, flutter_sdk, pubspec_appname, flutter_application_path, staging_dir_target, source_root, env):
    import glob
    import shutil
    import json

    # determine build type based on what flutter-engine installed.
    datadir = d.getVar('datadir')
    flutter_sdk_version = d.getVar('FLUTTER_SDK_VERSION')
    flutter_runtime_modes = os.listdir(f'{staging_dir_target}{datadir}/flutter/{flutter_sdk_version}')

    flutter_app_runtime_modes = d.getVar('FLUTTER_APP_RUNTIME_MODES')
    flutter_build_args = d.getVar('FLUTTER_BUILD_ARGS')

    new_build_scheme = False
    if versiontuple(flutter_sdk_version) >= versiontuple('3.24.0'):
        bb.note(f'Using new build scheme')
        new_build_scheme = True

    # Check if network is enabled for build. "flutter build" runs "dart pub get" which on default configuration requires network.
    # If network is not enabled for build, pass the "--no-pub" argument to "flutter build"
    compile_network = d.getVarFlag('do_compile', 'network')
    if not compile_network:
        flutter_build_args += " --no-pub"

    for runtime_mode in flutter_runtime_modes:
        if runtime_mode not in flutter_app_runtime_modes:
            bb.note(f'Skipping build for: {runtime_mode}')
            continue

        bb.note(f'[{runtime_mode}] flutter build {flutter_build_args}: Starting')

        build_folder = os.path.join(source_root, 'build')
        if os.path.exists(build_folder):
            run_command(d, 'flutter clean -v', source_root, env)
            # `flutter clean` removes .dart_tool, and the build below carries
            # --no-pub whenever do_compile has no network, so nothing puts the
            # resolution back. The snapshot is then handed a package_config.json
            # that was deleted moments after do_compile resolved it. Resolve
            # again -- offline, against the cache the earlier get populated.
            #
            # Only visible on a rebuild, since a first build has no build/ for
            # the clean to trigger on. It bites hardest on a pub workspace,
            # where .dart_tool/pub/workspace_ref.json goes with it and the
            # snapshot silently falls back to a member package_config.json that
            # a workspace member never has.
            run_command(d, 'flutter pub get --offline', source_root, env)

        # flutter-app-native's FLUTTER_NATIVE_CC.  The flutter tool reads the
        # build hooks' compiler from <output dir>/linux/<arch>/<mode>/, and
        # flutter build bundle's output dir is build/flutter_assets.  Removed
        # after the build, so it stays out of the bundle.
        hook_cache = d.getVar('FLUTTER_HOOK_CMAKE_CACHE')
        hook_cache_root = os.path.join(build_folder, 'flutter_assets', 'linux')
        if hook_cache:
            for mode in ('debug', 'profile', 'release', 'jit_release'):
                dest = os.path.join(hook_cache_root, gn_target_arch_name(d), mode)
                bb.utils.mkdirhier(dest)
                shutil.copy(hook_cache, dest)

        cmd = f'flutter build {flutter_build_args} -v'
        run_command(d, cmd, source_root, env)

        if hook_cache:
            bb.utils.remove(hook_cache_root, recurse=True)

        bb.note(f'[{runtime_mode}] flutter build {flutter_build_args}: Completed')

        # jit_release gets its kernel here too. flutter_tools has no JIT
        # release kernel: build bundle --jit-release copies assets and
        # compiles nothing, and buildModeOptions() throws on the mode. The
        # bundle built above is a debug one, so its kernel_blob.bin carries
        # asserts and the non-product platform.
        #
        # debug is rebuilt too. flutter_tools' kernel names every library by
        # file URI, so TMPDIR lands in kernel_blob.bin. See #1246.
        if runtime_mode in ('debug', 'release', 'profile', 'jit_release'):

            bb.note(f'kernel_snapshot_{runtime_mode}: Starting')

            flutter_app_sdk_root = f'{flutter_sdk}/bin/cache/artifacts/engine/common/flutter_patched_sdk/'
            flutter_app_vm_product = "false"
            if runtime_mode == 'release':
                flutter_app_sdk_root = f'{flutter_sdk}/bin/cache/artifacts/engine/common/flutter_patched_sdk_product/'
                flutter_app_vm_product = "true"
            if runtime_mode == 'jit_release':
                # A JIT kernel is not linked with the platform; the VM brings
                # its own, built product for this mode. Compile against that
                # one where flutter-engine installed it.
                flutter_app_sdk_root = f'{staging_dir_target}{datadir}/flutter/{flutter_sdk_version}/jit_release/sdk/flutter_patched_sdk/'
                if not os.path.isfile(f'{flutter_app_sdk_root}platform_strong.dill'):
                    flutter_app_sdk_root = f'{flutter_sdk}/bin/cache/artifacts/engine/common/flutter_patched_sdk_product/'
                flutter_app_vm_product = "true"

            flutter_app_compile_flags = '--aot --tfa --target-os linux'
            if runtime_mode in ('debug', 'jit_release'):
                flutter_app_compile_flags = '--no-link-platform'

            flutter_app_profile_flags = ''
            flutter_app_vm_profile = 'false'
            if runtime_mode == 'profile':
                flutter_app_profile_flags = '--track-widget-creation' 
                flutter_app_vm_profile = 'true'

            flutter_app_debug_flags = ''
            dill_path = glob.glob(f'{source_dir}/{flutter_application_path}/.dart_tool/flutter_build/*/app.dill')
            bb.note(f'{dill_path}')
            flutter_app_output_dill = dill_path[0]
            if runtime_mode == 'debug':
                flutter_app_debug_flags = '--enable-asserts --track-widget-creation'

            flutter_source_file = ''
            flutter_source_package = ''
            flutter_source_defines = ''
            flutter_filesystem = ''
            flutter_app_dir = os.path.normpath(f'{source_dir}/{flutter_application_path}')
            dart_plugin_registrant_file = f'{flutter_app_dir}/.dart_tool/flutter_build/dart_plugin_registrant.dart'

            # An app with no plugins gets neither .flutter-plugins-dependencies
            # nor a generated registrant, so an absent registrant is an ordinary
            # state and leaving the flags below empty is right. The same holds
            # for an app with only FFI plugins (see flutter_registered_plugins).
            # An app that has plugins to register and no registrant is not: the
            # snapshot is built without registration and the image ships with
            # those plugins inert -- no error, no missing file, just an app
            # whose plugins do nothing. Nothing downstream reads it either, so
            # the only place it shows is the artifact.
            #
            # Both files are written by `flutter build`, which has already run
            # by the time this code executes, so reaching here with a plugin
            # list and no registrant means that step did not generate it or
            # something removed it afterwards. Distinguish the two cases rather
            # than skipping both.
            plugins_json = f'{flutter_app_dir}/.flutter-plugins-dependencies'
            have_registrant = os.path.isfile(dart_plugin_registrant_file)
            linux_plugins = flutter_registered_plugins(plugins_json)

            if not have_registrant and linux_plugins:
                bb.fatal(
                    f'{pubspec_appname}: .flutter-plugins-dependencies lists '
                    f'Linux plugins to register ({", ".join(linux_plugins)}) '
                    f'but no registrant was generated at '
                    f'{dart_plugin_registrant_file}.\n'
                    f'Building the snapshot without it would ship an image '
                    f'whose plugins are never registered.')

            # A JIT kernel keeps the file URI of every library, and so does
            # a profile AOT image: non-product keeps script URIs, and
            # --track-widget-creation records source locations. Name the
            # packages through the scheme below too, from a root that holds
            # them all. release is product and needs none of it.
            filesystem_scheme = 'org-dartlang-root'
            filesystem_root = flutter_app_dir
            rooted = runtime_mode in ('debug', 'profile', 'jit_release')
            if rooted:
                filesystem_root = d.getVar('WORKDIR')
                flutter_filesystem = f'--filesystem-root {filesystem_root}' \
                    f' --filesystem-scheme {filesystem_scheme}'

            if os.path.isfile(dart_plugin_registrant_file):
                # The registrant is the one library with no package: URI, so it
                # is named to the frontend by path -- and that path becomes the
                # generated library's import URI, which the AOT image keeps
                # verbatim. Naming it absolutely puts WORKDIR, and so TMPDIR,
                # inside every shipped libapp.so and trips the buildpaths QA
                # check. A relative path does not help: the frontend
                # canonicalizes it back to an absolute file URI. Only a scheme
                # with no absolute form does, so declare the app as a filesystem
                # root and name the registrant against it. See #819.
                registrant_uri = f'{filesystem_scheme}:///' \
                    f'{os.path.relpath(dart_plugin_registrant_file, filesystem_root)}'
                flutter_filesystem = f'--filesystem-root {filesystem_root}' \
                    f' --filesystem-scheme {filesystem_scheme}'
                flutter_source_file = f'--source {registrant_uri}'
                flutter_source_package = '--source package:flutter/src/dart_plugin_registrant.dart'
                flutter_source_defines = f'-Dflutter.dart_plugin_registrant={registrant_uri}'

            # native_assets.json, not .yaml. flutter_tools writes
            # <buildDir>/native_assets.json and copies it into the bundle as
            # NativeAssetsManifest.json (build_system/targets/linux.dart); the
            # string "native_assets.yaml" survives only in a flutter_tools test.
            # It was already .json in 3.32.5, so this glob has matched nothing
            # for as long as anyone is likely to care, and --native-assets has
            # silently not been passed. The content is what changed name, not
            # the format: pkg/vm/lib/native_assets/synthesizer.dart still reads
            # the same "native-assets" map and still calls its variable
            # nativeAssetsYaml.
            #
            # .yaml stays in the glob so a recipe pinned to an SDK old enough to
            # write one keeps working.
            flutter_native_assets = ''
            na_glob = f'{source_dir}/{flutter_application_path}/.dart_tool/flutter_build/*/native_assets'
            na_path = glob.glob(f'{na_glob}.json') or glob.glob(f'{na_glob}.yaml')
            if na_path and os.path.isfile(na_path[0]):
                # The modes flutter-app-native installs native assets for.
                mapping = na_path[0]
                if runtime_mode in ('release', 'profile', 'jit_release'):
                    mapping = flutter_native_assets_on_target(d, mapping, runtime_mode)
                flutter_native_assets = f'--native-assets {mapping}'
                bb.note(f'native assets mapping: {mapping}')
            else:
                bb.note('no native assets mapping found; '
                        '--native-assets not passed')

            app_aot_extra = d.getVar("APP_AOT_EXTRA")
            app_aot_entry_file = d.getVar("APP_AOT_ENTRY_FILE")

            workspace_ref_json = f'{source_dir}/{flutter_application_path}/.dart_tool/pub/workspace_ref.json'
            package_config_json = f'{source_dir}/{flutter_application_path}/.dart_tool/package_config.json'
            if os.path.isfile(workspace_ref_json):
                with open(workspace_ref_json, 'r') as f:
                    workspace_ref_json_content = json.load(f)
                    package_config_json = f'{os.path.dirname(workspace_ref_json)}/{workspace_ref_json_content["workspaceRoot"]}/.dart_tool/package_config.json'

            if rooted:
                rooted_config = f'{flutter_app_dir}/.dart_tool/package_config_{runtime_mode}.json'
                flutter_rooted_package_config(package_config_json, rooted_config,
                                              filesystem_root, filesystem_scheme)
                package_config_json = rooted_config

            if not new_build_scheme:
                dart_runtime = f'{flutter_sdk}/bin/cache/dart-sdk/bin/dart'
                frontend_snapshot = f'{flutter_sdk}/bin/cache/artifacts/engine/linux-{clang_build_arch(d)}/frontend_server.dart.snapshot'
                dep_path = glob.glob(f'{source_dir}/{flutter_application_path}/.dart_tool/flutter_build/*/kernel_snapshot.d')
            else:
                dart_runtime    = f'{flutter_sdk}/bin/cache/dart-sdk/bin/dartaotruntime'
                sdk_snapshot    = f'{flutter_sdk}/bin/cache/dart-sdk/bin/snapshots/frontend_server_aot.dart.snapshot'
                engine_snapshot = f'{flutter_sdk}/bin/cache/artifacts/engine/linux-{clang_build_arch(d)}/frontend_server_aot.dart.snapshot'
                frontend_snapshot = sdk_snapshot if os.path.exists(sdk_snapshot) else engine_snapshot
                dep_path = glob.glob(f'{source_dir}/{flutter_application_path}/.dart_tool/flutter_build/*/kernel_snapshot_program.d')

            cmd = f'{dart_runtime} \
                --disable-dart-dev \
                {frontend_snapshot} \
                --sdk-root {flutter_app_sdk_root} \
                --target=flutter \
                -Ddart.vm.profile={flutter_app_vm_profile} \
                -Ddart.vm.product={flutter_app_vm_product} \
                {app_aot_extra} \
                {flutter_app_debug_flags} \
                {flutter_app_profile_flags} \
                {flutter_app_compile_flags} \
                {flutter_filesystem} \
                --packages {package_config_json} \
                --output-dill {flutter_app_output_dill} \
                --depfile {dep_path[0]} \
                {flutter_source_file} \
                {flutter_source_package} \
                {flutter_source_defines} \
                {flutter_native_assets} \
                --verbosity=error \
                package:{pubspec_appname}/{app_aot_entry_file}'

            run_command(d, cmd, source_root, env)

            bb.note(f'kernel_snapshot_{runtime_mode}: Complete')

        if runtime_mode in ('debug', 'jit_release'):
            # The debug and jit_release engines run kernel, so this dill is
            # the app.
            shutil.copyfile(flutter_app_output_dill,
                            os.path.join(source_root, 'build', 'flutter_assets', 'kernel_blob.bin'))

        if runtime_mode == 'release' or runtime_mode == 'profile':

            # remove kernel_blob.bin to save space
            try:
                os.remove(f'{source_dir}/{flutter_application_path}/build/flutter_assets/kernel_blob.bin')
            except OSError:
                pass

            # create empty file for apps that check for kernel_blob.bin
            run_command(d, 'touch build/flutter_assets/kernel_blob.bin', source_root, env)

            bb.note(f'aot_elf_{runtime_mode}: Started')

            # gen_snapshot runs on the build machine, so it comes from the
            # native sysroot by way of flutter-engine-sdk-native. It used to be
            # unzipped out of the target sysroot into this app's WORKDIR, where
            # uninative could not reach it and an sstate built on a newer glibc
            # was unusable on an older one (#1009).
            staging_bindir_native = d.getVar('STAGING_BINDIR_NATIVE')
            engine_sdk = f'{staging_bindir_native}/flutter-engine-sdk/{flutter_sdk_version}/{runtime_mode}'

            #
            # Create libapp.so
            #
            app_gen_snapshot_flags = d.getVar("APP_GEN_SNAPSHOT_FLAGS")
            cmd = f'{engine_sdk}/gen_snapshot \
                --deterministic \
                --snapshot_kind=app-aot-elf \
                --elf=libapp.so \
                --strip \
                {app_gen_snapshot_flags} \
                {flutter_app_output_dill}'
            run_command(d, cmd, source_root, env)

        # The next mode's flutter clean deletes this mode's output.
        mode_dir = os.path.join(d.getVar('FLUTTER_APP_MODES_DIR'), runtime_mode)
        shutil.rmtree(mode_dir, ignore_errors=True)
        shutil.copytree(os.path.join(source_root, 'build', 'flutter_assets'),
                        os.path.join(mode_dir, 'flutter_assets'))
        if runtime_mode == 'release' or runtime_mode == 'profile':
            shutil.copy(os.path.join(source_root, 'libapp.so'), mode_dir)
