#
# flutter-app class wrapper to enable building native plugins
# during a Flutter app build.
#
# For apps whose Dart packages carry a native-assets build hook
# (hook/build.dart) that drives CMake, or that compiles through
# native_toolchain_c's CBuilder. The hook runs inside `flutter build`, so it
# cannot see OE's cross environment; this class puts a cmake wrapper on PATH
# that injects the toolchain file and pkg-config settings, hands the flutter
# tool compiler wrappers that carry OE's flags, then installs the resulting
# libraries into the app bundle.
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
do_compile[prefuncs] += "flutter_native_cmake_setup flutter_native_toolchain_setup flutter_native_toolchain_env flutter_native_path_setup"

# Tell the code-asset hooks which toolchain to use.
#
# This is for a hook that compiles through native_toolchain_c's CBuilder rather
# than by running cmake. CBuilder takes its compiler from the hook's input, and
# a hook built through `flutter build bundle` is given none: on Linux the
# flutter tool reads one only from the app's CMake cache, and a bundle build
# has no CMake app project. native_toolchain_c then looks on the build host --
# for clang when host and target architecture match, for <arch>-linux-gnu-gcc
# when they do not -- and whatever it finds there knows nothing of OE's sysroot
# or flags. See meta-flutter#801.
#
# The patched SDK reads FLUTTER_HOOK_CC / _AR / _LD, but CCompilerConfig carries
# only paths, with nowhere to put --sysroot or the rest of OE's flags. So point
# it at wrappers, the same trick the cmake wrapper below uses.
#
# The file names are not free. native_toolchain_c decides what a tool is from
# its path (native_toolchain/recognizer.dart): a compiler has to end in "clang"
# and an archiver in "llvm-ar" to be taken for what this class's toolchain is,
# and a path it cannot place is "not recognized", which ends the hook.
flutter_native_toolchain_setup() {

    # CBuilder drives compiling and linking through this one binary and never
    # execs a linker, so the link flags have to be here too. On a -c call they
    # are unused, as is the -fuse-ld=lld in CFLAGS, and clang warns about each
    # one. A hook built with -Werror turns that into a failure, hence
    # -Qunused-arguments, at the cost of also hiding genuine mistakes in a
    # hook's own flags.
    #
    # C++ comes through here as `clang -x c++`, and on Linux CBuilder passes
    # `-l stdc++` by default. To hold the flutter-clang-libcxx.inc ABI contract
    # that cmake and cargo hooks follow (meta-flutter#1300), switch to CXXFLAGS
    # (which carries -stdlib=libc++) when -x c++ is passed and rewrite
    # `-l stdc++` / `-lstdc++` to libc++.
    cat > ${WORKDIR}/flutter-hook-clang <<HOOK_CC_EOF
#!/bin/sh
is_cxx=0
expect_x=0
expect_l=0
n=\$#
i=0
while [ "\$i" -lt "\$n" ]; do
    arg=\$1
    shift
    i=\$((i + 1))
    if [ "\$expect_x" -eq 1 ]; then
        expect_x=0
        case "\$arg" in
            c++|c++-*) is_cxx=1 ;;
        esac
        set -- "\$@" "\$arg"
        continue
    fi
    if [ "\$expect_l" -eq 1 ]; then
        expect_l=0
        if [ "\$arg" = "stdc++" ]; then
            arg="c++"
            is_cxx=1
        fi
        set -- "\$@" "\$arg"
        continue
    fi
    case "\$arg" in
        -x)
            expect_x=1
            set -- "\$@" "\$arg"
            ;;
        -xc++|-xc++-*)
            is_cxx=1
            set -- "\$@" "\$arg"
            ;;
        -l)
            expect_l=1
            set -- "\$@" "\$arg"
            ;;
        -lstdc++)
            set -- "\$@" "-lc++"
            is_cxx=1
            ;;
        *)
            set -- "\$@" "\$arg"
            ;;
    esac
done
if [ "\$is_cxx" -eq 1 ]; then
    exec ${CC} -Qunused-arguments ${CXXFLAGS} ${LDFLAGS} "\$@"
fi
exec ${CC} -Qunused-arguments ${CFLAGS} ${LDFLAGS} "\$@"
HOOK_CC_EOF

    # Invoked directly as `ar rc <lib> <objects>`.
    cat > ${WORKDIR}/flutter-hook-llvm-ar <<HOOK_AR_EOF
#!/bin/sh
exec ${AR} "\$@"
HOOK_AR_EOF

    chmod +x ${WORKDIR}/flutter-hook-clang ${WORKDIR}/flutter-hook-llvm-ar
}

FLUTTER_HOOK_CC = "${WORKDIR}/flutter-hook-clang"
FLUTTER_HOOK_AR = "${WORKDIR}/flutter-hook-llvm-ar"
# CCompilerConfig requires a linker path that exists even though
# native_toolchain_c links through the compiler driver (both CBuilder and
# CLinker run the compiler, never a bare linker). Point at the clang wrapper
# rather than bare ${LD}, which lacks crt files and driver flags if anything
# ever execs it.
FLUTTER_HOOK_LD = "${WORKDIR}/flutter-hook-clang"

# flutter_native_toolchain_env reads these by string literal inside a loop, so
# bitbake's dependency scanner does not see them automatically.
do_compile[vardeps] += "FLUTTER_HOOK_CC FLUTTER_HOOK_AR FLUTTER_HOOK_LD"

# Put them where the flutter invocation will see them.
#
# It is the flutter tool that reads these, not the hook. The tool writes the
# paths into the hook's input, and the hook itself runs with a filtered
# environment that would not carry them.
#
# common.inc's do_compile is a python task that seeds its subprocess
# environment from os.environ. bitbake's `export` only populates the
# environment of shell tasks, so exporting these would set them for nothing.
# Prefuncs run in the same interpreter as the python task body, so mutating
# os.environ here reaches it.
python flutter_native_toolchain_env() {
    for var in ('FLUTTER_HOOK_CC', 'FLUTTER_HOOK_AR', 'FLUTTER_HOOK_LD'):
        value = d.getVar(var)
        if value:
            os.environ[var] = value
}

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
# dynamic linker: DT_RUNPATH, LD_LIBRARY_PATH, ld.so.cache, default directories.
# flutter_assets/ is never consulted -- NativeAssetsManager only parses the
# manifest, it does not resolve against the asset store.
#
# So bundling the library is not enough; the directory holding it has to be on
# the linker search path. Hence the ld.so.conf.d fragment below.
#
# The libraries go in their own subdirectory rather than beside libapp.so, so
# that adding it to the search path does not also make libapp.so and the
# libflutter_engine.so symlink globally resolvable by name.
#
# Only release and profile get them, matching the AOT install in
# conf/include/flutter-app.inc. FLUTTER_RUNTIME_MODE cannot be used here: it is
# a shell loop variable in that file's do_install, and this append runs after
# the loop has exited, so it needs its own loop.
#
# One limitation worth knowing: conf/include/common.inc reuses a single build/
# directory across runtime modes and runs `flutter clean` between them, so at
# install time the hook output belongs to whichever mode was built last. With
# more than one mode enabled, each mode therefore gets that same binary.
do_install:append() {
    nadir="${S}/${FLUTTER_APPLICATION_PATH}/build/flutter_assets/native_assets/linux"

    if [ ! -d "$nadir" ] || [ -z "$(ls -A "$nadir" 2>/dev/null)" ]; then
        bbnote "no native-assets output at $nadir; nothing to install"
        return 0
    fi

    installed=""
    for mode in $(ls ${STAGING_DIR_TARGET}${datadir}/flutter/${FLUTTER_SDK_VERSION}); do
        if ! echo "${FLUTTER_APP_RUNTIME_MODES}" | grep -qw "$mode"; then
            continue
        fi
        if [ "$mode" != "release" ] && [ "$mode" != "profile" ]; then
            continue
        fi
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

    if [ -z "$installed" ]; then
        bbwarn "this app has native assets in $nadir but none were installed:" \
               "FLUTTER_APP_RUNTIME_MODES is '${FLUTTER_APP_RUNTIME_MODES}' and" \
               "they are only installed for release and profile"
        return 0
    fi

    # dlopen resolves these by bare name, so the directory has to be searched.
    # ldconfig runs at rootfs assembly, which is what turns this into cache
    # entries; an image built without it will not find the libraries.
    install -d ${D}${sysconfdir}/ld.so.conf.d
    conf="${D}${sysconfdir}/ld.so.conf.d/flutter-${PN}.conf"
    : > "$conf"
    for dest in $installed; do
        echo "$dest" >> "$conf"
    done
}

# :append rather than +=: conf/include/flutter-app.inc assigns FILES:${PN}
# outright, and it is inherited at the bottom of this file, so a += here is
# parsed first and then thrown away. Same trap as PUB_CACHE in common.inc.
FILES:${PN}:append = " ${sysconfdir}/ld.so.conf.d/flutter-${PN}.conf"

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

# Cargo hooks.
#
# A hook that builds with cargo runs `cargo` from PATH, as a CMake hook runs
# cmake, and the hook's filtered environment keeps OE's out of it. With
# FLUTTER_NATIVE_CARGO = "1":
#   - do_archive_pub_cache vendors the crates of every hook package that has a
#     Cargo.lock (at its root or up to two directories above it) into the pub
#     cache archive, while it has the network; git dependencies included
#   - a cargo wrapper beside the cmake one points cargo at those crates and
#     sets the OE target, linkers, pkg-config and bindgen settings
# The library goes into the bundle like any other native asset, so its version
# is the one the app's pubspec.lock pins.
FLUTTER_NATIVE_CARGO ??= "0"

# rust-common for the target specs (do_rust_gen_targets) and the linker
# wrappers (do_rust_create_wrappers), without cargo.bbclass's tasks.
inherit_defer ${@'rust-common' if d.getVar('FLUTTER_NATIVE_CARGO') == '1' else ''}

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
    bb.build.addtask('do_flutter_cargo_setup', 'do_compile',
                     'do_restore_pub_cache do_rust_gen_targets do_rust_create_wrappers', d)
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
        crate = root
        for _ in range(3):
            if all(os.path.isfile(os.path.join(crate, n))
                   for n in ('Cargo.toml', 'Cargo.lock')):
                manifests.add(os.path.join(crate, 'Cargo.toml'))
                break
            crate = os.path.dirname(crate)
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
    if os.path.exists(vendor + '.toml'):
        # The archive is shared between machines, and the path in it is the
        # WORKDIR of whichever built it.
        with open(vendor + '.toml') as f:
            config = re.sub(r'^directory = .*$', f'directory = "{vendor}"',
                            f.read(), flags=re.M)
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
    # std is built for its own.
    wrapper = os.path.join(d.getVar('WORKDIR'), 'cargo')
    cargo = os.path.join(d.getVar('STAGING_BINDIR_NATIVE'), 'cargo')
    with open(wrapper, 'w') as f:
        f.write(f'''#!/usr/bin/env python3
import os, sys
os.environ.update({env!r})
out = []
args = iter(sys.argv[1:])
for a in args:
    if a == '--target':
        next(args, None)
        a = '--target={host}'
    elif a.startswith('--target='):
        a = '--target={host}'
    out.append(a)
os.execv({cargo!r}, [{cargo!r}] + out)
''')
    os.chmod(wrapper, os.stat(wrapper).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
}
do_flutter_cargo_setup[doc] = "Write the cargo wrapper and config a cargo build hook uses"

inherit flutter-app
