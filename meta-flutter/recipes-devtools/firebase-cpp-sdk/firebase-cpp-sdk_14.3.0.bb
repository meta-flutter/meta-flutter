#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "Firebase C++ SDK, desktop build"
DESCRIPTION = "The desktop (Linux) build of the Firebase C++ SDK, staged as \
static archives plus the CMake package config a consumer resolves with \
find_package(firebase_cpp_sdk CONFIG). firebase_ffi's native-assets build hook \
is what consumes it."
AUTHOR = "Joel Winarske"
HOMEPAGE = "https://github.com/firebase/firebase-cpp-sdk"
BUGTRACKER = "https://github.com/firebase/firebase-cpp-sdk/issues"
SECTION = "devel"
CVE_PRODUCT = "google:firebase_cpp_sdk"

# Where the supplied dependency sources land. file:// and a git destsuffix are
# both relative to UNPACKDIR from styhead on.
EXTERNALS = "${UNPACKDIR}/externals"

# Where the SDK's own download step would have put them. Setting <NAME>_SOURCE_DIR
# is enough to stop the download, but not enough on its own: the post-download
# fixups and the boringssl sub-build name ${PROJECT_BINARY_DIR}/external/src/<name>
# directly rather than going through the variable, so that is the one path both
# sides agree on. See do_configure:prepend().
EXTERNAL_SRC = "${B}/external/src"

# The SDK is Apache-2.0. The rest is what it compiles in: the pinned
# dependencies below are built as part of this recipe and end up inside its
# archives, so their licenses are this package's licenses too. The SDK and
# flatbuffers share the Apache-2.0 text and so the same md5; boringssl is
# OpenSSL with ISC on its newer files; leveldb is BSD-3-Clause; zlib is
# Zlib, and states its terms in README, which is why that is the file named.
LICENSE = "Apache-2.0 AND BSD-3-Clause AND ISC AND OpenSSL AND Zlib AND curl"
LIC_FILES_CHKSUM = "\
    file://LICENSE;md5=3b83ef96387f14655fc854ddc3c6bd57 \
    file://${EXTERNALS}/boringssl/LICENSE;md5=2ca501bc96ce9ed0814e2c592c3f9593 \
    file://${EXTERNALS}/curl/COPYING;md5=0515352b285b9c3f66464b135c9c0fdc \
    file://${EXTERNALS}/flatbuffers/LICENSE;md5=3b83ef96387f14655fc854ddc3c6bd57 \
    file://${EXTERNALS}/leveldb/LICENSE;md5=92d1b128950b11ba8495b64938fc164d \
    file://${EXTERNALS}/zlib/README;md5=0ff45db88393c3152e458a047bba0ff1 \
    "

#
# The SDK, and firebase_ffi for its patch set.
#
# The patches are firebase_ffi's, at the revision its apps pin, so the SDK
# here is the one those apps are written against.  patches/firebase-cpp-sdk/
# common/ and linux/ apply to ${S} in filename order across both directories,
# the order they were cut in.  patches/<dep>/ apply to a staged dependency;
# see patch_externals.
#
# Keep SRCREV_ffi equal to the firebase_ffi app recipes' SRCREV.
#
FIREBASE_FFI = "${UNPACKDIR}/firebase_ffi"
FIREBASE_FFI_PATCHES = "${FIREBASE_FFI}/packages/firebase_ffi/patches"

SRC_URI = "\
    git://github.com/firebase/firebase-cpp-sdk.git;protocol=https;nobranch=1;name=sdk;destsuffix=firebase-cpp-sdk \
    git://github.com/jwinarske/firebase_ffi.git;protocol=https;branch=main;name=ffi;destsuffix=firebase_ffi \
    "

#
# The dependencies the SDK would otherwise fetch itself.
#
# cmake/external_rules.cmake runs a nested CMake build whose only job is to
# download these, and check_use_local_directory() turns each download off when
# the matching <NAME>_SOURCE_DIR exists. Supplying them through SRC_URI is what
# lets this build with BB_NO_NETWORK, and the revisions are exactly the ones
# cmake/external/*.cmake pins -- so the result is the dependency set upstream
# tests, not a newer one.
#
# They are compiled into this recipe's archives rather than installed, which is
# what the SDK's desktop build is; see LICENSE above.
#
# git rather than the release archives upstream's own script downloads: a GitHub
# archive is generated on demand and its bytes are not guaranteed stable, which
# OE's src-uri-bad check rejects. These are the same tags and commits, resolved.
#
SRC_URI += "\
    git://github.com/google/boringssl.git;protocol=https;nobranch=1;name=boringssl;destsuffix=externals/boringssl \
    git://github.com/curl/curl.git;protocol=https;nobranch=1;name=curl;destsuffix=externals/curl \
    git://github.com/google/flatbuffers.git;protocol=https;nobranch=1;name=flatbuffers;destsuffix=externals/flatbuffers \
    git://github.com/google/leveldb.git;protocol=https;nobranch=1;name=leveldb;destsuffix=externals/leveldb \
    git://github.com/madler/zlib.git;protocol=https;nobranch=1;name=zlib;destsuffix=externals/zlib \
    "

# v14.3.0
SRCREV_sdk = "1c5e30f4eda48052f1daa7e963a7b1b7af982968"
SRCREV_ffi = "c11b21e5fbc7d4321d62be7e2513ee4d56501914"
# gRPC v1.69.0's, as cmake/external/boringssl.cmake pins it
SRCREV_boringssl = "b8b3e6e11166719a8ebfa43c0cde9ad7d57a84f6"
# curl-8_23_0
SRCREV_curl = "3163ec065643ba20709f190111f42c3e1fe95273"
# the v25.2.10 release commit
SRCREV_flatbuffers = "1c514626e83c20fffa8557e75641848e1e15cd5e"
# 1.23
SRCREV_leveldb = "99b3c03b3284f5886f9ef9a4ef703d57373e61be"
# v1.2.11
SRCREV_zlib = "7085a61bce3ed39d5e56ca4d01d80f4338c8a4a6"
SRCREV_FORMAT = "sdk_ffi_boringssl_curl_flatbuffers_leveldb_zlib"

#
# Firestore's sources, fetched only with the firestore PACKAGECONFIG.
#
# The Firestore core is firebase-ios-sdk's C++ tree, at the release
# cmake/external/firestore.cmake names.  Its own superbuild would download
# the rest; these are the revisions firebase-ios-sdk's cmake/external/*.cmake
# pin, minus what a Linux build does not compile: GoogleUtilities is for
# FirebaseCore, which is Apple only, boringssl comes from the SDK's own
# build as OpenSSL, and leveldb and zlib are the ones above.
#
FIRESTORE_DEPS = "${UNPACKDIR}/externals/firestore-deps"
FIRESTORE_SRC_URI = "\
    git://github.com/firebase/firebase-ios-sdk.git;protocol=https;nobranch=1;name=firestore;destsuffix=externals/firestore \
    git://github.com/abseil/abseil-cpp.git;protocol=https;nobranch=1;name=abseil;destsuffix=externals/firestore-deps/abseil-cpp \
    git://github.com/c-ares/c-ares.git;protocol=https;nobranch=1;name=cares;destsuffix=externals/firestore-deps/cares \
    git://github.com/grpc/grpc.git;protocol=https;nobranch=1;name=grpc;destsuffix=externals/firestore-deps/grpc \
    git://github.com/nanopb/nanopb.git;protocol=https;nobranch=1;name=nanopb;destsuffix=externals/firestore-deps/nanopb \
    git://github.com/protocolbuffers/protobuf.git;protocol=https;nobranch=1;name=protobuf;destsuffix=externals/firestore-deps/protobuf \
    git://github.com/google/re2.git;protocol=https;nobranch=1;name=re2;destsuffix=externals/firestore-deps/re2 \
    git://github.com/google/snappy.git;protocol=https;nobranch=1;name=snappy;destsuffix=externals/firestore-deps/snappy \
    "
# 13.3.0
SRCREV_firestore = "5ecd830ad336a187db05d245ac33297ba863942a"
# 20240722.1
SRCREV_abseil = "dd4c89bd657f1e247ce5111a5c89ffe6ccfd0c92"
SRCREV_cares = "e982924acee7f7313b4baa4ee5ec000c5e373c30"
# v1.69.0
SRCREV_grpc = "b4ef7c141d960be62e0008601261bb22cecb5d40"
# nanopb-0.3.9.8
SRCREV_nanopb = "7ee9ef9f627d85cbe1b8c4f49a3ed26eed216c77"
SRCREV_protobuf = "7f94235e552599141950d7a4a3eaf93bc87d1b22"
# 2022-04-01
SRCREV_re2 = "0c5616df9c0aaa44c9440d87422012423d91c7d1"
# 1.1.9
SRCREV_snappy = "2b63814b15a2aaae54b7943f0cd935892fae628f"
FIRESTORE_LIC_FILES_CHKSUM = "\
    file://${EXTERNALS}/firestore/LICENSE;md5=3b83ef96387f14655fc854ddc3c6bd57 \
    file://${FIRESTORE_DEPS}/abseil-cpp/LICENSE;md5=df52c6edb7adc22e533b2bacc3bd3915 \
    file://${FIRESTORE_DEPS}/cares/LICENSE.md;md5=fb997454c8d62aa6a47f07a8cd48b006 \
    file://${FIRESTORE_DEPS}/grpc/LICENSE;md5=731e401b36f8077ae0c134b59be5c906 \
    file://${FIRESTORE_DEPS}/nanopb/LICENSE.txt;md5=9db4b73a55a3994384112efcdb37c01f \
    file://${FIRESTORE_DEPS}/protobuf/LICENSE;md5=37b5762e07f0af8c74ce80a8bda4266b \
    file://${FIRESTORE_DEPS}/re2/LICENSE;md5=3b5c31eb512bdf3cb11ffd5713963760 \
    file://${FIRESTORE_DEPS}/snappy/COPYING;md5=f62f3080324a97b3159a7a7e61812d0c \
    "

# One commit per repository.  The histories of grpc, protobuf and abseil are
# far larger than the trees.
BB_GIT_SHALLOW = "1"

S = "${UNPACKDIR}/firebase-cpp-sdk"

# libsecret backs the Linux secure store and libuuid the installation id. Both
# are link-time, not runtime only, and patch 0004 publishes them through the
# package config as firebase_cpp_sdk_SYSTEM_LIBS so a consumer picks them up.
DEPENDS = "libsecret util-linux python3-native python3-absl-native"
DEPENDS += "compiler-rt libcxx"

# Built with the same standard library its consumers link against: these are
# static archives, so the runtime is part of their interface, not an
# implementation detail. flutter-app-native builds hook libraries the same way.
require conf/include/flutter-clang-libcxx.inc

inherit cmake pkgconfig python3native

# The pinned dependencies predate the compiler. boringssl's crypto/fipsmodule
# trips -Werror=discarded-qualifiers on gcc 15, and libstdc++ has tightened its
# transitive includes since these revisions, which -w alone cannot fix.
#
# Patch 0003 appends the same flags for the SDK's own build and exports them to
# the sub-builds as CFLAGS/CXXFLAGS, but that does not reach a sub-build
# configured with OE's toolchain.cmake: the toolchain file puts
# CMAKE_<LANG>_FLAGS in the cache, and a cache entry beats the environment. Here
# they go through the toolchain file itself, which every sub-build inherits.
CFLAGS += "-w"
CXXFLAGS += "-w -include cstdint -include cstring -include algorithm"
# ctime and cerrno are libc++'s: the SDK's own date_provider.cc reaches
# std::time_t and std::gmtime, and filesystem_desktop_linux.cc reaches EINTR
# and errno, neither of which libc++ pulls in transitively.
CXXFLAGS += "-include ctime -include cerrno"

# app/CMakeLists.txt's version_header.py and cmake/binary_to_array.cmake's
# binary_to_array.py both import absl. Without it the failure is a
# ModuleNotFoundError from inside a CMake custom command, naming nothing that
# suggests a missing Python package.
EXTRA_OECMAKE = "\
    -D FIREBASE_PYTHON_EXECUTABLE=${PYTHON} \
    -D FIREBASE_CPP_INSTALL=ON \
    -D FIREBASE_USE_BORINGSSL=ON \
    -D FIREBASE_CPP_BUILD_TESTS=OFF \
    -D FIREBASE_CPP_BUILD_STUB_TESTS=OFF \
    -D CMAKE_POSITION_INDEPENDENT_CODE=ON \
    -D CMAKE_POLICY_VERSION_MINIMUM=3.5 \
    -D FIREBASE_INCLUDE_LIBRARY_DEFAULT=OFF \
    -D BORINGSSL_SOURCE_DIR=${EXTERNAL_SRC}/boringssl \
    -D CURL_SOURCE_DIR=${EXTERNAL_SRC}/curl \
    -D FLATBUFFERS_SOURCE_DIR=${EXTERNAL_SRC}/flatbuffers \
    -D LEVELDB_SOURCE_DIR=${EXTERNAL_SRC}/leveldb \
    -D ZLIB_SOURCE_DIR=${EXTERNAL_SRC}/zlib \
    "

# libstdc++ has two incompatible std::string ABIs and the SDK still defaults to
# the legacy one, which would mangle every std::string-taking entry point
# differently from the calls a consumer makes. The option the SDK documents is
# FIREBASE_USE_LINUX_CXX11_ABI, but the if() that acts on it reads
# FIREBASE_LINUX_USE_CXX11_ABI -- declared and tested names differ, so both are
# set: the tested one is what takes effect, the declared one is what keeps
# working if upstream reconciles them.
EXTRA_OECMAKE += "\
    -D FIREBASE_LINUX_USE_CXX11_ABI=ON \
    -D FIREBASE_USE_LINUX_CXX11_ABI=ON \
    "

# The products firebase_ffi binds, and no more. With
# FIREBASE_INCLUDE_LIBRARY_DEFAULT off, anything not named here is not built;
# App comes along with any of them.
#
# Firestore is the expensive one and is off by default: it drags in gRPC,
# protobuf and abseil for roughly 23 MB of extra archive, and nothing else here
# needs them. Storage is on -- it is a REST client over the transport the others
# already build, so it costs almost nothing to have available.
# FIREBASE_WITH_FIRESTORE = "1" turns it on, here and in the firebase_ffi app
# recipes.
FIREBASE_WITH_FIRESTORE ??= "0"
PACKAGECONFIG ??= "auth database storage functions remote_config app_check \
    ${@'firestore' if d.getVar('FIREBASE_WITH_FIRESTORE') == '1' else ''}"

PACKAGECONFIG[auth] = "-DFIREBASE_INCLUDE_AUTH=ON,-DFIREBASE_INCLUDE_AUTH=OFF"
PACKAGECONFIG[database] = "-DFIREBASE_INCLUDE_DATABASE=ON,-DFIREBASE_INCLUDE_DATABASE=OFF"
PACKAGECONFIG[storage] = "-DFIREBASE_INCLUDE_STORAGE=ON,-DFIREBASE_INCLUDE_STORAGE=OFF"
PACKAGECONFIG[functions] = "-DFIREBASE_INCLUDE_FUNCTIONS=ON,-DFIREBASE_INCLUDE_FUNCTIONS=OFF"
PACKAGECONFIG[remote_config] = "-DFIREBASE_INCLUDE_REMOTE_CONFIG=ON,-DFIREBASE_INCLUDE_REMOTE_CONFIG=OFF"
PACKAGECONFIG[app_check] = "-DFIREBASE_INCLUDE_APP_CHECK=ON,-DFIREBASE_INCLUDE_APP_CHECK=OFF"
# The SDK and firebase-ios-sdk take the supplied trees with no download, and
# the host interpreter, which has six, with no virtualenv or pip.  gRPC
# downloads the proto archives its submodules would hold; only its tests
# read them.
PACKAGECONFIG[firestore] = "\
    -DFIREBASE_INCLUDE_FIRESTORE=ON \
    -DgRPC_DOWNLOAD_ARCHIVES=OFF \
    -DFIRESTORE_SOURCE_DIR=${EXTERNAL_SRC}/firestore \
    -DFIREBASE_EXTERNAL_SOURCE_DIR=${EXTERNAL_SRC}/firestore-deps \
    -DFIREBASE_PYTHON_USE_VIRTUALENV=OFF \
    -DFIREBASE_PYTHON_HOST_EXECUTABLE=${PYTHON}, \
    -DFIREBASE_INCLUDE_FIRESTORE=OFF, \
    python3-six-native"

python () {
    if bb.utils.contains('PACKAGECONFIG', 'firestore', True, False, d):
        d.appendVar('SRC_URI', ' ' + d.getVar('FIRESTORE_SRC_URI'))
        d.appendVar('SRCREV_FORMAT', '_firestore_abseil_cares_grpc_nanopb_protobuf_re2_snappy')
        d.appendVar('LICENSE', ' AND MIT')
        d.appendVar('LIC_FILES_CHKSUM', ' ' + d.getVar('FIRESTORE_LIC_FILES_CHKSUM'))
        d.appendVarFlag('do_patch', 'postfuncs', ' patch_firestore')
        d.appendVarFlag('do_compile', 'prefuncs', ' firestore_fixups')
}

# Fixed up in the staged copy, which do_configure makes fresh each run.
# quadruple_builder.cc calls labs() and only gets <cstdlib> transitively,
# which libc++ no longer provides.
firestore_fixups() {
    f=${B}/external/src/firestore/Firestore/core/src/util/quadruple_builder.cc
    [ -f $f ] || bbfatal "no Firestore source at $f"
    grep -q '^#include <cstdlib>' $f || \
        sed -i 's|^#include <cmath>$|&\n#include <cstdlib>|' $f
}

# Put the supplied sources where the SDK expects to have downloaded them.
#
# Copied rather than symlinked: download_external_sources() appends
# OPENSSL_VERSION_NUMBER and an #include to two boringssl headers in place, and
# a symlink would send those writes back into the unpacked source. The -build
# directories are created here too -- build_external_dependencies() configures
# boringssl with external/src/boringssl-build as its working directory and fails
# with "no such file or directory" if it is not there.
# do_configure:prepend rather than a prefunc: do_configure[cleandirs] is ${B},
# and a prefunc runs before the clean, so anything it staged there is deleted
# again before cmake runs. The symptom is subtle -- CMake's file(APPEND) on the
# boringssl header fixups recreates external/src/boringssl/include/, so the
# directory is there and only its sources are missing.
do_configure:prepend() {
    # Wholesale, not "copy if absent": a failed configure leaves a half-made
    # tree behind -- file(APPEND) on the boringssl header fixups creates
    # external/src/boringssl/include/ even when the source was never there --
    # and a presence test then skips the copy and fails again on a directory
    # with no CMakeLists.txt. Everything under external/ is generated.
    rm -rf ${B}/external
    # Firestore configures its external sources with a cmake of its own and
    # no toolchain file; its compiler check then links with no sysroot.
    # cmake reads the toolchain from the environment when none is given.
    ${@'export CMAKE_TOOLCHAIN_FILE=${WORKDIR}/toolchain.cmake' if bb.utils.contains('PACKAGECONFIG', 'firestore', True, False, d) else ''}
    install -d ${EXTERNAL_SRC}
    for dep in boringssl curl flatbuffers leveldb zlib; do
        cp -a ${EXTERNALS}/$dep ${EXTERNAL_SRC}/$dep
        install -d ${EXTERNAL_SRC}/$dep-build
        test -n "$(ls -A ${EXTERNAL_SRC}/$dep)" \
            || bbfatal "$dep did not stage: ${EXTERNAL_SRC}/$dep is empty"
    done
    ${@'stage_firestore' if bb.utils.contains('PACKAGECONFIG', 'firestore', True, False, d) else ''}
}

# Firestore's tree where the SDK would have downloaded it, and its
# dependencies in FIREBASE_EXTERNAL_SOURCE_DIR.  zlib is the one above.
# Firestore builds the leveldb above too, through LEVELDB_SOURCE_DIR, so it
# gets the snappy wiring firebase-ios-sdk's leveldb rule would have given it.
stage_firestore() {
    cp -a ${EXTERNALS}/firestore ${EXTERNAL_SRC}/firestore
    install -d ${EXTERNAL_SRC}/firestore-deps
    for dep in abseil-cpp cares grpc nanopb protobuf re2 snappy; do
        cp -a ${FIRESTORE_DEPS}/$dep ${EXTERNAL_SRC}/firestore-deps/$dep
    done
    cp -a ${EXTERNALS}/zlib ${EXTERNAL_SRC}/firestore-deps/zlib
    ext=${EXTERNAL_SRC}/firestore/cmake/external
    (cd ${EXTERNAL_SRC}/leveldb && ${PYTHON} $ext/leveldb_patch.py \
        --snappy-source-dir ${EXTERNAL_SRC}/firestore-deps/snappy \
        --snappy-binary-dir ${EXTERNAL_SRC}/firestore-build/external/src/snappy-build \
        --additional-patch-file $ext/leveldb-1.23_windows_paths.patch) \
        || bbfatal "leveldb_patch.py failed"
}

# firebase_ffi's SDK patches.  Nothing in SRC_URI names them -- they arrive
# inside a git checkout -- so do_patch does not apply them itself.  Stamped in
# ${S}: do_patch re-runs whenever its signature changes, and a second pass
# would fail on patches that are already in.
do_patch[postfuncs] += "patch_sdk patch_externals"
patch_sdk() {
    root=${FIREBASE_FFI_PATCHES}/firebase-cpp-sdk
    [ -d $root/common ] || bbfatal "no SDK patches under $root"
    for p in $(ls $root/common/*.patch $root/linux/*.patch | \
               awk -F/ '{ print $NF "\t" $0 }' | sort | cut -f2); do
        stamp=${S}/.applied-$(basename $p)
        [ -e "$stamp" ] && continue
        bbnote "applying $(basename $p)"
        patch -p1 --no-backup-if-mismatch -d ${S} -i "$p" || \
            bbfatal "$(basename $p) did not apply; SRCREV_sdk and SRCREV_ffi disagree"
        touch "$stamp"
    done
}

# firebase-ios-sdk's own patches, and the SDK's, as firestore.cmake's
# PATCH_COMMAND lists them; the rule is skipped when the tree is supplied.
# nanopb and snappy take theirs from firebase-ios-sdk's rules the same way.
patch_firestore() {
    fs=${EXTERNALS}/firestore
    for p in $(grep -o 'firestore[a-z_]*\.patch\.txt' ${S}/cmake/external/firestore.cmake | \
               awk '!seen[$0]++'); do
        stamp=$fs/.applied-$p
        [ -e "$stamp" ] && continue
        bbnote "applying $p to firestore"
        patch -p1 -N --no-backup-if-mismatch -d $fs -i ${S}/cmake/external/$p || \
            bbfatal "firestore: $p did not apply; SRCREV_firestore moved"
        touch "$stamp"
    done
    for dep in nanopb snappy; do
        stamp=${FIRESTORE_DEPS}/$dep/.applied-$dep.patch
        [ -e "$stamp" ] && continue
        patch -p1 -N --binary --no-backup-if-mismatch -d ${FIRESTORE_DEPS}/$dep \
            -i $fs/cmake/external/$dep.patch || \
            bbfatal "$dep: $dep.patch did not apply; its pin moved"
        touch "$stamp"
    done
}

# The dependency rules that are skipped because their source is supplied also
# skip their PATCH_COMMAND.  flatbuffers' is needed here (the SDK's
# scripts/git/patches/<dep>/; leveldb's is Windows-only, and boringssl has
# none from 14.3.0).  firebase_ffi's patches/<dep>/ go in the same pass.
# Applied with patch(1) rather than `git apply`: these trees are checked out
# without their .git.
patch_externals() {
    for dep in flatbuffers zlib; do
        for p in ${S}/scripts/git/patches/$dep/*.patch ${FIREBASE_FFI_PATCHES}/$dep/*.patch; do
            [ -e "$p" ] || continue
            stamp=${EXTERNALS}/$dep/.applied-$(basename $p)
            [ -e "$stamp" ] && continue
            bbnote "applying $(basename $p) to $dep"
            patch -p1 --no-backup-if-mismatch -d ${EXTERNALS}/$dep -i "$p" || \
                bbfatal "$dep: $(basename $p) did not apply; the pinned revision moved"
            touch "$stamp"
        done
    done
}

# The install rules copy the build tree's layout wholesale, which brings along
# CMake's own scratch, the SDK's download cache and the iOS CocoaPods staging --
# none of which a consumer links. Pruned here rather than excluded from FILES,
# so they are not "installed but not shipped" either. 'generated' stays: it
# holds generated headers the package config points at.
do_install:append() {
    rm -rf ${D}${libdir}/firebase-cpp-sdk/CMakeFiles \
           ${D}${libdir}/firebase-cpp-sdk/downloads \
           ${D}${libdir}/firebase-cpp-sdk/ios_pod
}

# Nothing here is a runtime artifact: a consumer links the archives and reads
# the package config at build time. An empty ${PN} keeps the packaging honest
# rather than inventing a runtime package for it.
ALLOW_EMPTY:${PN} = "1"

# The install rules keep upstream's own layout: headers under
# ${prefix}/src/firebase-cpp-sdk/<product>/src/include, which is what the
# generated package config points a consumer at, and the archives in a tree of
# their own under ${libdir}/firebase-cpp-sdk -- including the dependency
# archives at external/src/*, which the SDK's own targets link.
FILES:${PN}-dev += "\
    ${libdir}/cmake/firebase_cpp_sdk \
    ${prefix}/src/firebase-cpp-sdk \
    "
FILES:${PN}-staticdev += "${libdir}/firebase-cpp-sdk"

# The headers live under ${prefix}/src, which SYSROOT_DIRS does not cover:
# /usr/include /usr/lib /usr/share /sysroot-only. Without this a consumer's
# sysroot gets the CMake package config and none of the headers, and
# find_package(firebase_cpp_sdk CONFIG QUIET) quietly comes up empty -- which
# builds firebase_ffi's transport-only library instead of failing, and that is
# the thing upstream's --no-undefined exists to catch.
SYSROOT_DIRS += "${prefix}/src/firebase-cpp-sdk"

# The package config is in -dev and names archives in -staticdev, so a consumer
# that has only one of them gets a config that resolves to nothing.
RDEPENDS:${PN}-dev += "${PN}-staticdev"

# Static archives only, and the ABI they were built with has to match the
# consumer's: there is no shared object to check.
INSANE_SKIP:${PN}-staticdev += "staticdev"
