#
# flutter-app class wrapper to enable building native plugins
# during a Flutter app build.
#
# For apps whose Dart packages carry a native-assets build hook
# (hook/build.dart) that drives CMake. The hook runs inside `flutter build`, so
# it cannot see OE's cross environment; this class puts a cmake wrapper on PATH
# that injects the toolchain file and pkg-config settings, then installs the
# resulting libraries into the app bundle.
#
# Inherit this INSTEAD OF flutter-app.
#

require conf/include/flutter-clang-toolchain.inc
# Required to make dart happy
DEPENDS:append = " lld-native"

# NOTE: conf/include/flutter-app.inc already requires gn-utils.inc and appends
# "--target-platform linux-${@gn_target_arch_name(d)}" to FLUTTER_BUILD_ARGS.
# This class must not repeat that, or --target-platform is passed twice.

# Native-asset build hooks read their settings only from hooks.user_defines in
# the pub workspace's pubspec.yaml; the hook runner does not pass the
# environment through. FLUTTER_NATIVE_USER_DEFINES is a JSON object keyed by
# package name, for example
#
#   FLUTTER_NATIVE_USER_DEFINES = '{"sqlite3": {"source": "system"}}'
#
# do_configure_native_hooks appends it to pubspec.yaml as a flow mapping (JSON
# is valid YAML), leaving the rest of the file as it is. It runs before
# do_archive_pub_cache, the layer's "before pub runs" point: an edit after
# resolution makes pub re-resolve, which needs the network. The block is marked
# and rewritten on every run, so changing or clearing the value never leaves
# old settings behind.
#
# Supported values make a hook use a library the layer built, or build from
# source in the work directory. Keys that make a hook download a prebuilt are
# not supported, whatever the hook offers. The class does not inspect values:
# do_compile has no network, and the path check below rejects a prebuilt
# staged in DL_DIR.
FLUTTER_NATIVE_USER_DEFINES ??= ""

python () {
    import json
    import os

    defines = d.getVar('FLUTTER_NATIVE_USER_DEFINES')
    if not defines:
        return
    try:
        value = json.loads(defines)
    except ValueError as e:
        bb.fatal('FLUTTER_NATIVE_USER_DEFINES is not valid JSON: %s' % e)
    if not isinstance(value, dict) or not all(isinstance(v, dict) for v in value.values()):
        bb.fatal('FLUTTER_NATIVE_USER_DEFINES must map package names to objects')
    # The value becomes part of the app's source: it reaches the hooks and
    # names the pub cache archive in DL_DIR. A build directory path would
    # differ between build directories. Rejecting them also blocks the way
    # around the offline do_compile: prefetching a prebuilt into DL_DIR and
    # pointing a hook's download URL, such as sqlite3's url_pattern, at it.
    for var in ('TOPDIR', 'TMPDIR', 'DL_DIR'):
        path = d.getVar(var)
        for p in {path, os.path.realpath(path)} if path else ():
            if len(p) > 1 and p in defines:
                bb.fatal('FLUTTER_NATIVE_USER_DEFINES must not contain %s paths; '
                         'use target paths such as libdir, or paths relative '
                         'to pubspec.yaml' % var)
}

python do_configure_native_hooks() {
    import json
    import os
    import re

    marker = '# Written by do_configure_native_hooks from FLUTTER_NATIVE_USER_DEFINES\n'
    defines = d.getVar('FLUTTER_NATIVE_USER_DEFINES')
    pubspec = os.path.join(d.getVar('S'), d.getVar('FLUTTER_PUB_ROOT') or '', 'pubspec.yaml')
    if not os.path.exists(pubspec):
        if defines:
            bb.fatal('FLUTTER_NATIVE_USER_DEFINES is set, but %s does not exist' % pubspec)
        return

    with open(pubspec) as f:
        text = f.read()
    source, found, block = text.partition(marker)
    # The block is written last and is a single line. Anything after it was
    # added by something else and would be lost on rewrite.
    if found and not re.fullmatch(r'hooks: [^\n]*\n', block):
        bb.fatal('%s has content after the FLUTTER_NATIVE_USER_DEFINES block; '
                 'move it above the marker line' % pubspec)

    if defines:
        # Flutter passes hooks only the user defines in the workspace root's
        # pubspec.yaml; a member's are never read, so writing them there
        # would build without the settings and without an error.
        if re.search(r'^resolution\s*:\s*["\']?workspace["\']?\s*(#.*)?$', source, re.MULTILINE):
            bb.fatal('%s is a pub workspace member, whose hooks.user_defines are '
                     'ignored; point FLUTTER_PUB_ROOT at the workspace root' % pubspec)
        # Only for migrating the flathub-catalog recipe off its
        # do_inject_user_defines, which this variable replaces: that task
        # appends this block unmarked. The edit survives in S while the
        # do_unpack stamp stays valid, so replace it rather than fail on it.
        legacy = '\nhooks:\n  user_defines:\n    sqlite3:\n      source: system\n'
        if source.endswith(legacy):
            source = source[:-len(legacy)]
        if re.search(r'^hooks\s*:', source, re.MULTILINE):
            bb.fatal('%s already has a hooks section; set its user_defines in the '
                     'recipe instead of FLUTTER_NATIVE_USER_DEFINES.' % pubspec)
        hooks = json.dumps({'user_defines': json.loads(defines)}, sort_keys=True)
        if source and not source.endswith('\n'):
            source += '\n'
        result = source + marker + 'hooks: %s\n' % hooks
    else:
        result = source

    # Unchanged content keeps its mtime, which pub compares with the lockfile.
    if result != text:
        with open(pubspec, 'w') as f:
            f.write(result)
        bb.note('Wrote native hook user defines to %s' % pubspec)
}
# In the graph even when the value is empty, so clearing it removes the block.
addtask configure_native_hooks after do_patch before do_archive_pub_cache

# Native-assets hook output.
#
# conf/include/common.inc runs `flutter build` via run_command(), which captures
# combined stdout+stderr and emits it with bb.note() -- so the build's own output
# already lands in ${WORKDIR}/temp/log.do_compile. But Dart's native-assets
# builder captures each hook/build.dart's stdout/stderr itself and only re-emits
# it at higher verbosity, so a hook's compiler output is invisible unless flutter
# is verbose. Set FLUTTER_NATIVE_VERBOSE = "1" (recipe or local.conf) to get it.
#
# The builder also leaves per-hook logs under
# ${S}/${FLUTTER_APPLICATION_PATH}/.dart_tool/native_assets_builder/; those are
# dumped into the task log by the do_dump_hook_logs task below when verbose is on.
FLUTTER_NATIVE_VERBOSE ??= "0"
FLUTTER_BUILD_ARGS:append = "${@' --verbose' if d.getVar('FLUTTER_NATIVE_VERBOSE') == '1' else ''}"

# flutter-app's do_compile is a PYTHON task, so a shell do_compile:append()
# would be parsed as python and fail. Use a separate task instead.
do_dump_hook_logs() {
    if [ "${FLUTTER_NATIVE_VERBOSE}" != "1" ]; then
        return 0
    fi
    nab="${S}/${FLUTTER_APPLICATION_PATH}/.dart_tool/native_assets_builder"
    if [ ! -d "$nab" ]; then
        bbnote "no native_assets_builder log dir at $nab"
        return 0
    fi
    bbnote "==== native-assets hook logs ===="
    find "$nab" -type f \( -name "*.txt" -o -name "*.log" -o -name "stdout*" -o -name "stderr*" \) |
    while read -r f; do
        bbnote "---- $f"
        sed 's/^/    /' "$f" || true
    done
}
addtask dump_hook_logs after do_compile before do_install

# Mask out build path in compiled plugin code
DEBUG_PREFIX_MAP += "-ffile-prefix-map=${PUB_CACHE}/hosted/pub.dev=${TARGET_DBGSRC_DIR}"

# Assume cmake and pkgconfig will be used for non-trivial native plugins
inherit cmake pkgconfig

# Skip cmake do_configure
do_configure[noexec] = "1"
do_compile[prefuncs] += "flutter_native_cmake_setup flutter_native_path_setup"

# oe-core grew OECMAKE_ARGS in scarthgap. On this release cmake_do_configure
# still writes the same arguments out inline, so there is no variable for the
# wrapper below to reuse and ${OECMAKE_ARGS} expands to nothing. cmake then
# configures with no toolchain file and picks a compiler off PATH -- bitbake's
# hosttools gcc -- so a hook that drives cmake itself compiles for the build
# host and never sees the target sysroot:
#
#   <command-line>: fatal error: systemd/sd-bus.h: No such file or directory
#
# Weak default, so a release that does define OECMAKE_ARGS still wins. The list
# mirrors this release's own cmake_do_configure.
OECMAKE_ARGS ??= "\
    -DCMAKE_INSTALL_PREFIX:PATH=${prefix} \
    -DCMAKE_INSTALL_BINDIR:PATH=${@os.path.relpath(d.getVar('bindir'), d.getVar('prefix') + '/')} \
    -DCMAKE_INSTALL_SBINDIR:PATH=${@os.path.relpath(d.getVar('sbindir'), d.getVar('prefix') + '/')} \
    -DCMAKE_INSTALL_LIBEXECDIR:PATH=${@os.path.relpath(d.getVar('libexecdir'), d.getVar('prefix') + '/')} \
    -DCMAKE_INSTALL_SYSCONFDIR:PATH=${sysconfdir} \
    -DCMAKE_INSTALL_SHAREDSTATEDIR:PATH=${@os.path.relpath(d.getVar('sharedstatedir'), d.getVar('prefix') + '/')} \
    -DCMAKE_INSTALL_LOCALSTATEDIR:PATH=${localstatedir} \
    -DCMAKE_INSTALL_LIBDIR:PATH=${@os.path.relpath(d.getVar('libdir'), d.getVar('prefix') + '/')} \
    -DCMAKE_INSTALL_INCLUDEDIR:PATH=${@os.path.relpath(d.getVar('includedir'), d.getVar('prefix') + '/')} \
    -DCMAKE_INSTALL_DATAROOTDIR:PATH=${@os.path.relpath(d.getVar('datadir'), d.getVar('prefix') + '/')} \
    -DPYTHON_EXECUTABLE:PATH=${PYTHON} \
    -DPython_EXECUTABLE:PATH=${PYTHON} \
    -DPython3_EXECUTABLE:PATH=${PYTHON} \
    -DLIB_SUFFIX=${@d.getVar('baselib').replace('lib', '')} \
    -DCMAKE_INSTALL_SO_NO_EXE=0 \
    -DCMAKE_TOOLCHAIN_FILE:FILEPATH=${WORKDIR}/toolchain.cmake \
    -DCMAKE_NO_SYSTEM_FROM_IMPORTED=1 \
    -DCMAKE_EXPORT_NO_PACKAGE_REGISTRY=ON \
    -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
"

flutter_native_cmake_setup() {
    # Create cmake wrapper to insert OE environment options
    cat > ${WORKDIR}/cmake <<CMAKE_WRAPPER_EOF
#!/bin/sh
export PKG_CONFIG_PATH="${PKG_CONFIG_PATH}"
export PKG_CONFIG_LIBDIR="${PKG_CONFIG_LIBDIR}"
export PKG_CONFIG_SYSROOT_DIR="${PKG_CONFIG_SYSROOT_DIR}"
export PKG_CONFIG_DISABLE_UNINSTALLED="${PKG_CONFIG_DISABLE_UNINSTALLED}"
export PKG_CONFIG_SYSTEM_LIBRARY_PATH="${PKG_CONFIG_SYSTEM_LIBRARY_PATH}"
export PKG_CONFIG_SYSTEM_INCLUDE_PATH="${PKG_CONFIG_SYSTEM_INCLUDE_PATH}"

configuring="true"
for arg in "\$@"; do
    if [ "\${arg}" = "--build" ]; then
        configuring="false"
    fi
done
CMAKE_ARGS=""
if [ "\${configuring}" = "true" ]; then
    CMAKE_ARGS="${OECMAKE_ARGS}"
fi
exec ${RECIPE_SYSROOT_NATIVE}${bindir}/cmake \${CMAKE_ARGS} "\$@"
CMAKE_WRAPPER_EOF
    chmod +x ${WORKDIR}/cmake
}

python flutter_native_path_setup() {
    # Ensure cmake wrapper is found
    path = d.getVar('PATH')
    workdir = d.getVar('WORKDIR')
    d.setVar('PATH', workdir + ':' + path)
}

do_install:append() {
    if [ -d ${S}/${FLUTTER_APPLICATION_PATH}/build/native_assets/linux ]; then
        cp -r ${S}/${FLUTTER_APPLICATION_PATH}/build/native_assets/linux/* \
            ${D}${FLUTTER_INSTALL_DIR}/${FLUTTER_SDK_VERSION}/${FLUTTER_RUNTIME_MODE}/lib/
    fi
}

# Ensure do_compile has a clean slate when it runs
do_compile[cleandirs] = "${S}/.dart_tool"

# Quiet QA warnings about debug libraries under /usr/share/flutter/.../lib/.debug
INSANE_SKIP:${PN}-dbg += " libdir"

inherit flutter-app
