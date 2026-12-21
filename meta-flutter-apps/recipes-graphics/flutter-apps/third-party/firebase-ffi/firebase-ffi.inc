#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#
# What every firebase_ffi app recipe shares.  A recipe sets
# FLUTTER_APPLICATION_PATH, PUBSPEC_APPNAME, FLUTTER_APPLICATION_INSTALL_SUFFIX
# and FIREBASE_FFI_PRODUCTS, then requires this.
#

AUTHOR = "Joel Winarske"
HOMEPAGE = "https://github.com/jwinarske/firebase_ffi"
BUGTRACKER = "https://github.com/jwinarske/firebase_ffi/issues"
SECTION = "graphics"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=46382638866a5bb9f04134b101d78fb2"

# Keep equal to SRCREV_ffi in firebase-cpp-sdk: the SDK is built with the
# patches from this revision, and the apps' native library is written
# against that SDK.
SRCREV = "f6ef2bc8e18f29145976d3407300a2b5c296eeb3"
SRC_URI = "git://github.com/jwinarske/firebase_ffi.git;branch=main;protocol=https"

# The native library is firebase_ffi's own build hook, not an embedder plugin:
# it links the Firebase C++ SDK and is staged into the bundle as a code asset.
DEPENDS += "firebase-cpp-sdk"

inherit flutter-app-native

# This hook is the most involved in the layer and its cmake output is otherwise
# captured by the native-assets builder, which is how a quiet find_package
# failure hid as an unwinder error. Keep the hook log in the task log.
FLUTTER_NATIVE_VERBOSE = "1"

#
# What the build hook is told.
#
# The hook reads these from the app's pubspec.yaml, not from the environment --
# the hook runner does not forward it -- so the recipe writes them there. The
# checked-in values are for a host build with no SDK installed
# (with_firebase: false, which produces the transport-only library), which is
# not what we are doing.
#
# FIREBASE_FFI_PRODUCTS is the app's own list, from its pubspec.yaml.  It has
# to be a subset of what firebase-cpp-sdk built: the hook turns each name into
# -DFDB_WITH_<PRODUCT>=ON and the link then expects that archive to exist.
#
# Firestore is off unless FIREBASE_WITH_FIRESTORE = "1", which also turns it
# on in firebase-cpp-sdk.  Without it, firestore is dropped from the list, and
# an app that needs it sets FIREBASE_FFI_NEEDS_FIRESTORE = "1" and is skipped.
#
FIREBASE_WITH_FIRESTORE ??= "0"
FIREBASE_FFI_NEEDS_FIRESTORE ??= "0"

python () {
    if d.getVar('FIREBASE_FFI_NEEDS_FIRESTORE') == '1' and \
            d.getVar('FIREBASE_WITH_FIRESTORE') != '1':
        raise bb.parse.SkipRecipe('needs Firestore; set FIREBASE_WITH_FIRESTORE = "1"')
}

def firebase_ffi_products(d):
    products = (d.getVar('FIREBASE_FFI_PRODUCTS') or '').split()
    if d.getVar('FIREBASE_WITH_FIRESTORE') != '1':
        products = [p for p in products if p != 'firestore']
    return products
FIREBASE_FFI_SDK_PREFIX ?= "${STAGING_DIR_HOST}${prefix}"

python firebase_ffi_write_user_defines() {
    import os

    pubspec = os.path.join(d.getVar('S'),
                           d.getVar('FLUTTER_APPLICATION_PATH'),
                           'pubspec.yaml')
    with open(pubspec) as handle:
        text = handle.read()

    # Replace the block wholesale rather than editing lines in it: the keys we
    # set are not all present to begin with (firebase_sdk is not), and a sed
    # that only rewrote with_firebase would leave the SDK unfound and the
    # library transport-only -- which fails at runtime as "build has no Firebase
    # SDK", not at build time.
    marker = '\nhooks:\n'
    if marker not in text:
        bb.fatal('%s: no hooks: block in %s; upstream moved the '
                 'user_defines and the build hook is no longer being configured'
                 % (d.getVar('PN'), pubspec))

    products = firebase_ffi_products(d)
    if not products:
        bb.fatal('%s: FIREBASE_FFI_PRODUCTS is empty' % d.getVar('PN'))

    block = (
        '\nhooks:\n'
        '  user_defines:\n'
        '    firebase_ffi:\n'
        '      products: [%s]\n'
        '      with_firebase: true\n'
        '      firebase_sdk: %s\n'
        % (', '.join(products), d.getVar('FIREBASE_FFI_SDK_PREFIX'))
    )
    with open(pubspec, 'w') as handle:
        handle.write(text[:text.index(marker)] + block)

    # Warn, not note: a note lands in the task log, which CI prints only for
    # logs that contain an error. This is the one line that says whether the
    # hook will see with_firebase at all.
    bb.warn('%s: wrote into %s:%s'
            % (d.getVar('PN'), pubspec, block.replace('\n', ' ')))
}
firebase_ffi_write_user_defines[vardeps] += "\
    FIREBASE_FFI_PRODUCTS \
    FIREBASE_WITH_FIRESTORE \
    FIREBASE_FFI_SDK_PREFIX \
    "
# do_compile, not do_configure: the hook reads the pubspec when flutter build
# runs, and anything between the two tasks that restores project files would
# undo an earlier rewrite. This is the last point before the hook sees it.
do_compile[prefuncs] += "firebase_ffi_write_user_defines"

# google-services.json
#
# GoogleServicesConfig.resolvePath() (firebase_ffi's lib/google_services.dart,
# not the C++ SDK) takes the first of:
#
#   1. a path passed in -- the app's Project page has a field for it
#   2. $GOOGLE_SERVICES_JSON
#   3. google-services.json in the working directory
#
# 3 is not the bundle root unless the launcher cd'd there; under a systemd unit
# it is /. So the environment variable is the one to use:
#
#   Environment=GOOGLE_SERVICES_JSON=${FLUTTER_INSTALL_DIR}/${FLUTTER_SDK_VERSION}/release/google-services.json
#
# The file is a project's own config, so nothing ships unless one is named:
#
#   FIREBASE_GOOGLE_SERVICES_JSON = "/path/to/google-services.json"
#
# do_install logs where it put it. Without one the app starts and says it has no
# project.
FIREBASE_GOOGLE_SERVICES_JSON ?= ""

do_install:append() {
    [ -n "${FIREBASE_GOOGLE_SERVICES_JSON}" ] || return 0
    if [ ! -f "${FIREBASE_GOOGLE_SERVICES_JSON}" ]; then
        bbfatal "FIREBASE_GOOGLE_SERVICES_JSON names ${FIREBASE_GOOGLE_SERVICES_JSON}, which does not exist"
    fi
    for mode in ${FLUTTER_APP_RUNTIME_MODES}; do
        dest=${FLUTTER_INSTALL_DIR}/${FLUTTER_SDK_VERSION}/$mode
        [ -d "${D}$dest" ] || continue
        install -m 0600 "${FIREBASE_GOOGLE_SERVICES_JSON}" "${D}$dest/google-services.json"
        bbnote "google-services.json installed at $dest/google-services.json"
    done
}

# Assert the library actually has Firebase in it.
#
# find_package(firebase_cpp_sdk CONFIG QUIET) is quiet, so a sysroot missing the
# SDK does not fail the build -- it produces the transport-only library, which
# fails on the target at the first call as "build has no Firebase SDK". That is
# exactly what a missing ${prefix}/src in the SDK recipe's SYSROOT_DIRS did.
#
# Checked on the installed copy, so it covers the install path too, and by
# symbol rather than by size: the archives are static, so the Firebase entry
# points this binds are defined in the library or they are not there at all.
do_install[postfuncs] += "firebase_ffi_assert_linked"
firebase_ffi_assert_linked() {
    found=""
    for lib in $(find ${D} -name 'libfirebase_ffi.so' 2>/dev/null); do
        found="yes"
        if ! ${NM} -D --defined-only "$lib" 2>/dev/null | grep -q '_ZN8firebase'; then
            # Say why, not just that. The hook's cmake output is captured by the
            # native-assets builder and its own task log is not printed by CI, so
            # a bare assertion sends you back for another two-hour build.
            bbwarn "no firebase:: symbols in $lib. What the sysroot has:"
            for probe in \
                ${STAGING_DIR_HOST}${libdir}/cmake/firebase_cpp_sdk/firebase_cpp_sdk-config.cmake \
                ${STAGING_DIR_HOST}${prefix}/src/firebase-cpp-sdk/app/src/include/firebase/app.h \
                ${STAGING_DIR_HOST}${libdir}/firebase-cpp-sdk/app/libfirebase_app.a; do
                if [ -e "$probe" ]; then bbwarn "  present: $probe"; else bbwarn "  MISSING: $probe"; fi
            done
            # The hook's own CMakeCache.txt is the answer: firebase_cpp_sdk_DIR
            # is either the directory find_package resolved or NOTFOUND.
            find ${S}/${FLUTTER_APPLICATION_PATH}/.dart_tool -name CMakeCache.txt 2>/dev/null |
            while read -r cache; do
                bbwarn "  cache: $cache"
                grep -E "^(firebase_cpp_sdk_DIR|CMAKE_PREFIX_PATH|CMAKE_SYSROOT|CMAKE_FIND_ROOT_PATH|FDB_WITH_FIREBASE)" \
                    "$cache" 2>/dev/null | sed 's/^/    /'
            done | while read -r line; do bbwarn "$line"; done
            bbfatal "$lib is the transport-only library: find_package did not \
resolve the SDK. See the probes above -- a missing header path means \
firebase-cpp-sdk did not stage it (SYSROOT_DIRS)."
        fi
        bbnote "$(basename $lib): firebase symbols present"
    done
    if [ -z "$found" ]; then
        bbfatal "no libfirebase_ffi.so was installed; the native-assets hook did not produce one"
    fi
}

# The SDK's secure store and installation id, at runtime as well as link time.
RDEPENDS:${PN} += "libsecret util-linux-libuuid"

# The pub cache is vendored: every package the app resolves is in SRC_URI with
# a checksum, and the build resolves offline against the app's own lockfile.
# The roll writes both files beside this include, from the firebase_ffi entry
# in meta-flutter-apps/conf/flutter-apps.json, whose rev has to match SRCREV.
#
# After `inherit flutter-app-native`, which pulls in flutter-app: inheriting
# pub-cache first lets common.inc's PUB_CACHE assignment win. See
# flutter-sdk-app.inc.
PUBVENDOR_NAME ?= "jwinarske-firebase-ffi-${@'${FLUTTER_APPLICATION_PATH}'.replace('/', '-').replace('_', '-')}"
FILESEXTRAPATHS:prepend := "${THISDIR}:"
SRC_URI += "file://${PUBVENDOR_NAME}-pubspec.lock"
require ${PUBVENDOR_NAME}-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "${PUBVENDOR_NAME}-pubspec.lock"
