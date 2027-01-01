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

# TOOLCHAIN, TC_CXX_RUNTIME and -stdlib=libc++ come from here, shared with
# firebase-cpp-sdk, whose archives link into the libraries this class builds.
require conf/include/flutter-clang-libcxx.inc

# Required to make dart happy
DEPENDS:append = " lld-native"

# Force lld and compiler-rt's builtins. The unwinder stays the platform one,
# which is libgcc_s.
#
# -unwindlib=libunwind used to be here too, and named an unwinder that is not
# staged. oe-core's libunwind is nongnu's -- libunwind-generic.so and friends,
# no plain libunwind.so for -lunwind to find -- and its libcxx recipe builds
# LLVM's only for libc-musl, to avoid colliding with that recipe. libc++abi
# exports no _Unwind_Resume; libgcc_s does. So the flag excluded the only
# unwinder present, and every hook library here was linking with the symbol
# unresolved for the embedder to supply at runtime. See #1119.
#
# Mixing libgcc_s's unwinder with compiler-rt builtins is supported, and it is
# what ivi-homescreen v3 ends up with as well, despite TC_CXX_RUNTIME = "llvm":
# libihs_shared.so needs libgcc_s.so.1 for a single _Unwind_Resume.
#
# Ideally these could just be added to LDFLAGS, but they have to go into the
# general flags variables: the resulting CMAKE_<LANG>_LINK_FLAGS in the
# toolchain.cmake that cmake.bbclass writes do not appear to be used, perhaps
# from behavior changes in cmake 4.3.
CFLAGS += "-rtlib=compiler-rt -fuse-ld=lld"
CXXFLAGS += "-rtlib=compiler-rt -fuse-ld=lld"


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
        # Guards trees unpacked before meta-flatpak-minimal 8c08a67e deleted
        # the flathub-catalog recipe's do_inject_user_defines: that task
        # appended this block unmarked, and the edit survives in S while the
        # do_unpack stamp stays valid, so replace it rather than fail on it.
        # Dead once both runners have had a tmp wipe.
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

# Native-assets libraries: install them, and put them where dlopen looks.
#
# The flutter tool records a bare file name for a Linux desktop build --
# isolated/native_assets/native_assets.dart writes
# KernelAssetAbsolutePath(Uri(path: fileName)), so the manifest entry is
# ["absolute", "libfoo.so"] with no directory. The engine hands that straight to
# dlopen (runtime/dart_isolate.cc, path_type == kAbsolute ->
# NativeAssets::DlopenAbsolute), and a name with no slash is resolved by the
# dynamic linker.  Through a shared search path, two apps that bundle a
# library of the same name get whichever copy is found first, though each
# was built for its own app.
#
# So both mappings name each library by its path on target: the one the
# kernel is compiled with (flutter_native_assets_on_target in
# conf/include/common.inc), and NativeAssetsManifest.json in the bundle,
# rewritten below.

# The libraries go in their own subdirectory rather than beside libapp.so.
#
# release, profile and jit_release get them, the modes whose kernel build_app
# in conf/include/common.inc compiles with --native-assets. debug is left out
# as before. FLUTTER_RUNTIME_MODE cannot be used here: it is a shell loop
# variable in conf/include/flutter-app.inc's do_install, and this append runs
# after the loop has exited, so it needs its own loop.
do_install:append() {
    found=""
    installed=""
    for mode in $(ls ${STAGING_DIR_TARGET}${datadir}/flutter/${FLUTTER_SDK_VERSION}); do
        if ! echo "${FLUTTER_APP_RUNTIME_MODES}" | grep -qw "$mode"; then
            continue
        fi
        # build_app keeps each mode's output there: the next mode's flutter
        # clean deletes it from build/.
        nadir="${FLUTTER_APP_MODES_DIR}/$mode/flutter_assets/native_assets/linux"
        if [ ! -d "$nadir" ] || [ -z "$(ls -A "$nadir" 2>/dev/null)" ]; then
            continue
        fi
        found=1
        case "$mode" in
            release|profile|jit_release) ;;
            *) continue ;;
        esac
        dest="${FLUTTER_INSTALL_DIR}/${FLUTTER_SDK_VERSION}/$mode/lib/native_assets"
        install -d ${D}$dest
        # cp -r, not cp -a: -a preserves the source ownership, and the hook
        # output is owned by the build user, so the package ends up with files
        # owned by a uid that does not exist on target. do_package then fails
        # in the output hash with "getpwuid(): uid not found". Everything else
        # in this layer copies with cp -r for the same reason.
        cp -r "$nadir"/* ${D}$dest/
        bbnote "[$mode] native assets installed into $dest:" \
               "$(ls ${D}$dest | tr '\n' ' ')"
        installed="$installed $dest"
    done

    if [ -z "$found" ]; then
        bbnote "no native-assets output in ${FLUTTER_APP_MODES_DIR}; nothing to install"
        return 0
    fi
    if [ -z "$installed" ]; then
        bbwarn "this app has native assets but none were installed:" \
               "FLUTTER_APP_RUNTIME_MODES is '${FLUTTER_APP_RUNTIME_MODES}' and" \
               "they are only installed for release, profile and jit_release"
        return 0
    fi

    # The bundle's manifest gets the same on-target paths as the kernel.
    #
    # flutter-app.inc copies the whole bundle, flutter_assets/native_assets/
    # included.  Nothing opens that copy once the manifest names lib/, so it
    # goes: it doubled each library's size in the package, and gave each
    # soname two shlib providers.
    for dest in $installed; do
        rm -rf "${D}$(dirname $(dirname $dest))/data/flutter_assets/native_assets"
        manifest="${D}$(dirname $(dirname $dest))/data/flutter_assets/NativeAssetsManifest.json"
        [ -f "$manifest" ] || bbfatal "no native assets manifest at $manifest"
        sed -i -E 's#\["absolute","([^"/]+)"\]#["absolute","'$dest'/\1"]#g' "$manifest"
        grep -q '"absolute","/' "$manifest" || \
            bbfatal "native assets manifest names no on-target path: $manifest"
        bbnote "native assets manifest: $(cat $manifest)"
    done
}

# Ensure do_compile has a clean slate when it runs.
#
# Narrowed to the hook output. Other tasks put things under .dart_tool that
# do_compile needs: pub-cache.bbclass resolves offline before do_compile and
# leaves package_config.json there, and wiping the directory would throw that
# resolution away and send pub back to the network to redo it.
#
# The path carries FLUTTER_APPLICATION_PATH because this layer supports an app
# in a subdirectory of its repository, where ${S}/.dart_tool is not the app's.
do_compile[cleandirs] += "${S}/${FLUTTER_APPLICATION_PATH}/.dart_tool/hooks_runner"

# Quiet QA warnings about debug libraries under /usr/share/flutter/.../lib/.debug
INSANE_SKIP:${PN}-dbg += " libdir"

# C hooks.
#
# A hook that compiles with native_toolchain_c's CBuilder takes its compiler
# from the flutter tool, which reads it from
# <output dir>/linux/<arch>/<mode>/CMakeCache.txt -- written only by a desktop
# build, never by flutter build bundle.  Without one, CBuilder takes clang from
# PATH when host and target match, clang-native building against the native
# sysroot, and <triple>-gcc otherwise, which does not exist, so a cross build
# fails with "No compiler configured".
#
# With FLUTTER_NATIVE_CC = "1", flutter_native_cc_setup writes clang and
# clang++ wrappers around OE's cross driver and a CMakeCache.txt naming them,
# and build_app in conf/include/common.inc puts the cache where the flutter
# tool looks.  The wrappers:
#   - drop the --target CBuilder passes; OE's driver knows its target
#   - add CFLAGS or CXXFLAGS, and LDFLAGS
#   - link C++ with libc++, as the rest of this class does, where CBuilder
#     asks for libstdc++
# Off by default: hooks that read the compiler config to drive CMake, as
# firebase_ffi's does, already get the toolchain from the cmake wrapper.
FLUTTER_NATIVE_CC ??= "0"
FLUTTER_NATIVE_CC_DIR = "${WORKDIR}/flutter-hook-cc"
FLUTTER_HOOK_CMAKE_CACHE = "${@'${FLUTTER_NATIVE_CC_DIR}/CMakeCache.txt' if d.getVar('FLUTTER_NATIVE_CC') == '1' else ''}"

do_compile[prefuncs] += "flutter_native_cc_setup"

python flutter_native_cc_setup() {
    import shutil

    if d.getVar('FLUTTER_NATIVE_CC') != '1':
        return
    ccdir = d.getVar('FLUTTER_NATIVE_CC_DIR')
    bb.utils.remove(ccdir, recurse=True)
    bb.utils.mkdirhier(ccdir)
    path = d.getVar('PATH')

    def which(tool):
        found = shutil.which(tool, path=path)
        if not found:
            bb.fatal('flutter_native_cc_setup: %s is not on PATH' % tool)
        return found

    args = """cxx=
prev=
for a; do
    shift
    case "$a" in --target=*) continue ;; esac
    if [ "$a" = "-lstdc++" ]; then a=-lc++; fi
    if [ "$prev" = "-l" ] && [ "$a" = "stdc++" ]; then a=c++; fi
    if [ "$prev" = "-x" ] && [ "$a" = "c++" ]; then cxx=1; fi
    prev="$a"
    set -- "$@" "$a"
done
"""
    cc = d.getVar('CC')
    cxx = d.getVar('CXX')
    cflags = d.getVar('CFLAGS')
    cxxflags = d.getVar('CXXFLAGS')
    ldflags = d.getVar('LDFLAGS')
    which(cc.split()[0])
    which(cxx.split()[0])
    wrappers = {
        'clang': args +
            'if [ -n "$cxx" ]; then\n'
            '    exec %s %s -Qunused-arguments "$@" %s\n'
            'fi\n'
            'exec %s %s -Qunused-arguments "$@" %s\n'
            % (cc, cxxflags, ldflags, cc, cflags, ldflags),
        'clang++': args +
            'exec %s %s -Qunused-arguments "$@" %s\n' % (cxx, cxxflags, ldflags),
    }
    for name, body in wrappers.items():
        f = os.path.join(ccdir, name)
        with open(f, 'w') as w:
            w.write('#!/bin/sh\n# Written by flutter_native_cc_setup.\n' + body)
        os.chmod(f, 0o755)

    with open(d.getVar('FLUTTER_HOOK_CMAKE_CACHE'), 'w') as w:
        w.write('CMAKE_CXX_COMPILER:FILEPATH=%s\n' % os.path.join(ccdir, 'clang++'))
        w.write('CMAKE_LINKER:FILEPATH=%s\n' % which('ld.lld'))
        w.write('CMAKE_AR:FILEPATH=%s\n' % which(d.getVar('AR').split()[0]))
}

# Cargo hooks.
#
# A hook that builds with cargo runs `cargo` from PATH, as a CMake hook runs
# cmake, and the hook's filtered environment keeps OE's out of it. With
# FLUTTER_NATIVE_CARGO = "1":
#   - do_archive_pub_cache vendors the crates of every hook package that has a
#     Cargo.lock (at its root, up to two directories above it, or in a
#     directory directly below it) into the pub cache archive, while it has
#     the network; git dependencies included
#   - a cargo wrapper beside the cmake one points cargo at those crates and
#     sets the OE target, linkers, pkg-config and bindgen settings
# The library goes into the bundle like any other native asset, so its version
# is the one the app's pubspec.lock pins.
FLUTTER_NATIVE_CARGO ??= "0"

# rust-common for the target specs (do_rust_gen_targets) and the linker
# wrappers (do_rust_create_wrappers), without cargo.bbclass's tasks.
# bitbake 2.0 has no inherit_defer, so this expands when the class is
# inherited: a recipe sets FLUTTER_NATIVE_CARGO before inherit flutter-app-native.
inherit ${@'rust-common' if d.getVar('FLUTTER_NATIVE_CARGO') == '1' else ''}

DEPENDS:append = "${@' cargo-native rust-native libstd-rs clang-native' if d.getVar('FLUTTER_NATIVE_CARGO') == '1' else ''}"

python () {
    if d.getVar('FLUTTER_NATIVE_CARGO') != '1':
        return
    # rust-target-config prepends shell to do_compile, which is python here;
    # the wrapper exports CRATE_CC_NO_DEFAULTS instead.
    prepends = d.getVarFlag('do_compile', ':prepend', False) or []
    d.setVarFlag('do_compile', ':prepend',
                 [p for p in prepends if 'CRATE_CC_NO_DEFAULTS' not in p[0]])
    # cargo vendor runs from the recipe's native sysroot.
    bb.build.addtask('do_archive_pub_cache', None, 'do_prepare_recipe_sysroot', d)
    d.appendVarFlag('do_archive_pub_cache', 'depends',
                    ' cargo-native:do_populate_sysroot')
    # With a vendored pub cache, a hosted hook package's Cargo.lock is in
    # PUB_CACHE once do_seed_pub_cache has run, and the setup may edit it.
    after = 'do_restore_pub_cache do_rust_gen_targets do_rust_create_wrappers'
    if bb.data.inherits_class('pub-cache', d):
        after += ' do_patch do_seed_pub_cache'
    bb.build.addtask('do_flutter_cargo_setup', 'do_compile', after, d)
}

FLUTTER_CARGO_HOME = "${WORKDIR}/flutter-cargo-home"
FLUTTER_CARGO_VENDOR = "${PUB_CACHE}/.cargo-vendor"

def flutter_cargo_manifests(d, pub_root):
    """Cargo.toml of each hook package with a Cargo.lock beside it."""
    import json
    import urllib.parse

    dart_tool = os.path.join(pub_root, '.dart_tool')
    with open(os.path.join(dart_tool, 'package_config.json')) as f:
        packages = json.load(f)['packages']

    manifests = set()
    for p in packages:
        uri = p['rootUri']
        if uri.startswith('file://'):
            root = urllib.parse.unquote(uri[len('file://'):])
        else:
            root = os.path.normpath(os.path.join(dart_tool, urllib.parse.unquote(uri)))
        if not os.path.isfile(os.path.join(root, 'hook', 'build.dart')):
            continue
        # The package root and up to two directories above it, then the
        # directories directly below it, such as flutter_scene_rapier's
        # native/.
        crates = [root, os.path.dirname(root), os.path.dirname(os.path.dirname(root))]
        crates += sorted(os.path.join(root, n) for n in os.listdir(root)
                         if not n.startswith('.') and os.path.isdir(os.path.join(root, n)))
        for crate in crates:
            if all(os.path.isfile(os.path.join(crate, n))
                   for n in ('Cargo.toml', 'Cargo.lock')):
                manifests.add(os.path.join(crate, 'Cargo.toml'))
                break
    return sorted(manifests)

# Called by do_archive_pub_cache once pub has resolved.
def flutter_cargo_vendor(d, pub_root, env):
    import subprocess

    manifests = flutter_cargo_manifests(d, pub_root)
    if not manifests:
        bb.note('no hook package with a Cargo.lock; nothing to vendor')
        return
    bb.note(f'vendoring crates for: {" ".join(manifests)}')

    vendor = d.getVar('FLUTTER_CARGO_VENDOR')
    cenv = dict(env)
    cenv['CARGO_HOME'] = os.path.join(d.getVar('WORKDIR'), 'cargo-vendor-home')
    cenv['CARGO_HTTP_CAINFO'] = os.path.join(
        d.getVar('STAGING_ETCDIR_NATIVE'), 'ssl/certs/ca-certificates.crt')
    cmd = [os.path.join(d.getVar('STAGING_BINDIR_NATIVE'), 'cargo'), 'vendor',
           '--locked', '--versioned-dirs', '--manifest-path', manifests[0]]
    for m in manifests[1:]:
        cmd += ['--sync', m]
    cmd.append(vendor)
    # The source replacement goes to stdout, progress to stderr.
    r = subprocess.run(cmd, env=cenv, cwd=pub_root, capture_output=True, text=True)
    bb.note(r.stderr)
    if r.returncode:
        bb.fatal(f'cargo vendor failed: {r.returncode}\n{r.stderr[-4000:]}')
    with open(vendor + '.toml', 'w') as f:
        f.write(r.stdout)

# A vendored pub cache (pub-cache.bbclass) has no task with the network, so
# the crates come through SRC_URI instead: <recipe>-crates.inc, which the roll
# writes from the same Cargo.lock files. crate:// URLs unpack to
# ${UNPACKDIR}/cargo_home/bitbake; a git dependency unpacks to
# ${UNPACKDIR}/cargo-git/<name>.
FLUTTER_CARGO_GIT_VENDOR = "${WORKDIR}/flutter-cargo-git"

def flutter_cargo_git_checkouts(d):
    """{repository URL: checkout} for the git dependencies in SRC_URI."""
    checkouts = {}
    fetcher = bb.fetch.Fetch((d.getVar('SRC_URI') or '').split(), d)
    for url in fetcher.urls:
        ud = fetcher.ud[url]
        dest = ud.parm.get('destsuffix', '')
        if ud.type in ('git', 'gitsm') and dest.startswith('cargo-git/'):
            repo = f'{ud.proto}://{ud.host}{ud.path}'
            checkouts[repo] = os.path.join((d.getVar('UNPACKDIR') or d.getVar('WORKDIR')), dest)
    return checkouts

def flutter_cargo_crate_dirs(checkout):
    """{crate name: directory} for each package in a git checkout."""
    import re
    dirs = {}
    for root, subdirs, files in os.walk(checkout):
        subdirs[:] = sorted(s for s in subdirs if not s.startswith('.') and s != 'target')
        if 'Cargo.toml' not in files:
            continue
        with open(os.path.join(root, 'Cargo.toml')) as f:
            text = f.read()
        m = re.search(r'^\[package\][^\[]*?^name\s*=\s*"([^"]+)"', text, re.M | re.S)
        if m:
            dirs.setdefault(m.group(1), root)
    return dirs

def flutter_cargo_bitbake_config(d, crates):
    """Cargo config for the crates bitbake fetched.

    crates-io is replaced by the crates bitbake unpacked. A git source is
    replaced the way cargo vendor does it, so the lockfile stays as it is
    and --locked holds: each crate the lockfiles take from that source gets
    a directory in FLUTTER_CARGO_GIT_VENDOR, a link to it in the checkout,
    and an empty .cargo-checksum.json (git sources carry no checksum). A
    [patch] would not do: a manifest that patches crates-io to a git
    repository, as ihs_wl_server's does, is not patched again.
    """
    import re
    config = f'[source.bitbake]\ndirectory = "{crates}"\n'
    config += '\n[source.crates-io]\nreplace-with = "bitbake"\n'

    checkouts = flutter_cargo_git_checkouts(d)
    if not checkouts:
        return config

    # (source, crate, version) for every git package in the lockfiles.
    packages = set()
    for top in (d.getVar('S'), d.getVar('PUB_CACHE')):
        for root, subdirs, files in os.walk(top):
            subdirs[:] = [s for s in subdirs if not s.startswith('.') and s != 'target']
            if 'Cargo.lock' not in files:
                continue
            cur = {}
            with open(os.path.join(root, 'Cargo.lock')) as f:
                for line in f:
                    line = line.strip()
                    if line == '[[package]]':
                        cur = {}
                    m = re.match(r'^(name|version|source) = "(.*)"$', line)
                    if m:
                        cur[m.group(1)] = m.group(2)
                        if m.group(1) == 'source' and m.group(2).startswith('git+'):
                            packages.add((m.group(2).split('#')[0], cur['name'], cur['version']))

    vendor = d.getVar('FLUTTER_CARGO_GIT_VENDOR')
    bb.utils.remove(vendor, recurse=True)
    bb.utils.mkdirhier(vendor)
    sources = set()
    for source, name, version in sorted(packages):
        repo = source[len('git+'):].split('?')[0]
        if repo not in checkouts:
            bb.fatal(f'{name} {version}: {repo} is not in SRC_URI; regenerate the crates.inc')
        dirs = flutter_cargo_crate_dirs(checkouts[repo])
        if name not in dirs:
            bb.fatal(f'{name}: not found in the checkout of {repo}')
        with open(os.path.join(dirs[name], '.cargo-checksum.json'), 'w') as f:
            f.write('{"files":{},"package":null}')
        os.symlink(dirs[name], os.path.join(vendor, f'{name}-{version}'))
        sources.add(source)

    for source in sorted(sources):
        repo, _, query = source[len('git+'):].partition('?')
        config += f'\n[source."{source}"]\ngit = "{repo}"\n'
        for kv in filter(None, query.split('&')):
            k, _, v = kv.partition('=')
            if k in ('rev', 'tag', 'branch'):
                config += f'{k} = "{v}"\n'
        config += 'replace-with = "flutter-cargo-git"\n'
    config += f'\n[source.flutter-cargo-git]\ndirectory = "{vendor}"\n'
    return config

python do_flutter_cargo_setup() {
    import re
    import stat

    vendor = d.getVar('FLUTTER_CARGO_VENDOR')
    home = d.getVar('FLUTTER_CARGO_HOME')
    bb.utils.remove(home, recurse=True)
    bb.utils.mkdirhier(home)

    host = d.getVar('RUST_HOST_SYS')
    build = d.getVar('RUST_BUILD_SYS')
    config = ''
    crates = os.path.join((d.getVar('UNPACKDIR') or d.getVar('WORKDIR')), 'cargo_home', 'bitbake')
    if os.path.exists(vendor + '.toml'):
        # The archive is shared between machines, and the path in it is the
        # WORKDIR of whichever built it.
        with open(vendor + '.toml') as f:
            config = re.sub(r'^directory = .*$', f'directory = "{vendor}"',
                            f.read(), flags=re.M)
    elif os.path.isdir(crates):
        config = flutter_cargo_bitbake_config(d, crates)
    config += f'\n[target.{host}]\nlinker = "{d.getVar("RUST_TARGET_CCLD")}"\n'
    if build != host:
        config += f'\n[target.{build}]\nlinker = "{d.getVar("RUST_BUILD_CCLD")}"\n'
    config += '\n[net]\noffline = true\n'
    with open(os.path.join(home, 'config.toml'), 'w') as f:
        f.write(config)

    env = {
        'CARGO_HOME': home,
        'RUST_TARGET_PATH': d.getVar('RUST_TARGET_PATH'),
        'RUSTFLAGS': d.getVar('RUSTFLAGS'),
        'RUST_BACKTRACE': '1',
        'CRATE_CC_NO_DEFAULTS': '1',
        'CC': d.getVar('RUST_TARGET_CC'),
        'CXX': d.getVar('RUST_TARGET_CXX'),
        'AR': d.getVar('AR'),
        'CFLAGS': d.getVar('CFLAGS'),
        'CXXFLAGS': d.getVar('CXXFLAGS'),
        'TARGET_CC': d.getVar('RUST_TARGET_CC'),
        'TARGET_CXX': d.getVar('RUST_TARGET_CXX'),
        'TARGET_AR': d.getVar('AR'),
        'TARGET_CFLAGS': d.getVar('CFLAGS'),
        'TARGET_CXXFLAGS': d.getVar('CXXFLAGS'),
        'HOST_CC': d.getVar('RUST_BUILD_CC'),
        'HOST_CXX': d.getVar('RUST_BUILD_CXX'),
        'HOST_AR': d.getVar('BUILD_AR'),
        'HOST_CFLAGS': d.getVar('BUILD_CFLAGS'),
        'HOST_CXXFLAGS': d.getVar('BUILD_CXXFLAGS'),
        'PKG_CONFIG': os.path.join(d.getVar('STAGING_BINDIR_NATIVE'), 'pkg-config'),
        'PKG_CONFIG_ALLOW_CROSS': '1',
        'LIBCLANG_PATH': d.getVar('STAGING_LIBDIR_NATIVE'),
        'BINDGEN_EXTRA_CLANG_ARGS':
            f'--sysroot={d.getVar("STAGING_DIR_TARGET")} {d.getVar("TUNE_CCARGS")}',
    }
    for v in ('PKG_CONFIG_PATH', 'PKG_CONFIG_LIBDIR', 'PKG_CONFIG_SYSROOT_DIR',
              'PKG_CONFIG_DISABLE_UNINSTALLED', 'PKG_CONFIG_SYSTEM_LIBRARY_PATH',
              'PKG_CONFIG_SYSTEM_INCLUDE_PATH'):
        env[v] = d.getVar(v) or ''

    # The hook passes the stock Rust triple for the target architecture; OE's
    # std is built for its own.  A hook that looks for the library under
    # target/<its triple>, as flutter_scene_rapier's does, finds it through a
    # link to target/<OE triple>.
    wrapper = os.path.join(d.getVar('WORKDIR'), 'cargo')
    cargo = os.path.join(d.getVar('STAGING_BINDIR_NATIVE'), 'cargo')
    with open(wrapper, 'w') as f:
        f.write(f'''#!/usr/bin/env python3
import os, subprocess, sys
os.environ.update({env!r})
out = []
asked = None
target_dir = os.environ.get('CARGO_TARGET_DIR')
manifest = None
args = iter(sys.argv[1:])
for a in args:
    if a == '--target':
        asked = next(args, None)
        a = '--target={host}'
    elif a.startswith('--target='):
        asked = a.split('=', 1)[1]
        a = '--target={host}'
    elif a == '--target-dir':
        target_dir = next(args, None)
        out += [a, target_dir]
        continue
    elif a.startswith('--target-dir='):
        target_dir = a.split('=', 1)[1]
    elif a == '--manifest-path':
        manifest = next(args, None)
        out += [a, manifest]
        continue
    elif a.startswith('--manifest-path='):
        manifest = a.split('=', 1)[1]
    out.append(a)
rc = subprocess.call([{cargo!r}] + out)
if rc == 0 and asked and asked != '{host}':
    if not target_dir:
        base = os.path.dirname(os.path.abspath(manifest)) if manifest else os.getcwd()
        target_dir = os.path.join(base, 'target')
    link = os.path.join(target_dir, asked)
    if os.path.isdir(os.path.join(target_dir, '{host}')) and not os.path.lexists(link):
        os.symlink('{host}', link)
sys.exit(rc)
''')
    os.chmod(wrapper, os.stat(wrapper).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
}
do_flutter_cargo_setup[doc] = "Write the cargo wrapper and config a cargo build hook uses"

inherit flutter-app
