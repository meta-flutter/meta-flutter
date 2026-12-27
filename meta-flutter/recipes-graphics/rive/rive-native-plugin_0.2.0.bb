#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#
# Rive's native runtime and renderer, librive_native_plugin.so, built from
# source for ivi-homescreen.  The meta-flutter fork adds an FFI host that
# draws into ivi-homescreen's GL textures, so the app needs no GTK plugin
# and no ivi-homescreen plugin.  The app takes the fork's Dart side too;
# stock rive_native fails init() on ivi-homescreen.
#
# GL only.  rive_native's Vulkan renderer is not wired up for
# ivi-homescreen.
#

SUMMARY = "Rive native runtime and renderer for Flutter"
HOMEPAGE = "https://github.com/meta-flutter/rive-native"
BUGTRACKER = "https://github.com/meta-flutter/rive-native/issues"
SECTION = "libs"

LICENSE = "MIT AND Apache-2.0 AND BSD-3-Clause AND ISC AND IJG AND Libpng AND Zlib AND (MIT-0 OR Unlicense)"
LIC_FILES_CHKSUM = " \
    file://LICENSE;md5=5f21e274861e5605c9c57ce0707cfd82 \
    file://runtime/LICENSE;md5=9a8a5e004196b5614e34130e5558fb6c \
    file://${UNPACKDIR}/rive-deps/rive-app_harfbuzz_rive_13.1.1/COPYING;md5=b98429b8e8e3c2a67cfef01e99e4893d \
    file://${UNPACKDIR}/rive-deps/luigi-rosso_libhydrogen_rive_0_2/LICENSE;md5=0da4f1c6649a49bf83fb36caf16d7f1b \
    file://${UNPACKDIR}/rive-deps/rive-app_libjpeg_v9f/README;md5=c455de577f8df2982c198074ff8d084f \
    file://${UNPACKDIR}/rive-deps/glennrp_libpng_libpng16/LICENSE;md5=9dc350edbbbee660c7d9af79487168f2 \
    file://${UNPACKDIR}/rive-deps/webmproject_libwebp_v1.4.0/COPYING;md5=6e8dee932c26f2dab503abf70c96d8bb \
    file://${UNPACKDIR}/rive-deps/luigi-rosso_luau_rive_0_734_break/LICENSE.txt;md5=600fa9646eba3310b6fd9008921fdf1e \
    file://${UNPACKDIR}/rive-deps/rive-app_miniaudio_rive_changes_13/LICENSE;md5=c2b2ddeaee959afb19308ce144c3e667 \
    file://${UNPACKDIR}/rive-deps/xiph_opus_v1.5.2/COPYING;md5=4b365c2155d66e550e1447075d6744a5 \
    file://${UNPACKDIR}/rive-deps/Tehreer_SheenBidi_v2.6/LICENSE;md5=3b83ef96387f14655fc854ddc3c6bd57 \
    file://${UNPACKDIR}/rive-deps/rive-app_yoga_rive_yoga_b40b7659aa14/LICENSE;md5=901f6cd9846257b3a9c69dbd0a49caf1 \
    file://${UNPACKDIR}/rive-deps/madler_zlib_v1.3.1/LICENSE;md5=b51a40671bc46e961c0498897742c0b8 \
"

# The premake scripts fetch each dependency into $DEPENDENCIES as
# <owner>_<repo>_<tag> unless that directory is already there
# (runtime/build/dependency.lua), so each is unpacked under that name.
SRC_URI = " \
    git://github.com/meta-flutter/rive-native.git;protocol=https;branch=main;name=rive \
    git://github.com/rive-app/premake-ninja.git;protocol=https;branch=rive_modifications;name=premakeninja;destsuffix=premake-ninja \
    git://github.com/rive-app/harfbuzz.git;protocol=https;nobranch=1;name=harfbuzz;destsuffix=rive-deps/rive-app_harfbuzz_rive_13.1.1 \
    git://github.com/luigi-rosso/libhydrogen.git;protocol=https;nobranch=1;name=libhydrogen;destsuffix=rive-deps/luigi-rosso_libhydrogen_rive_0_2 \
    git://github.com/rive-app/libjpeg.git;protocol=https;nobranch=1;name=libjpeg;destsuffix=rive-deps/rive-app_libjpeg_v9f \
    git://github.com/glennrp/libpng.git;protocol=https;nobranch=1;name=libpng;destsuffix=rive-deps/glennrp_libpng_libpng16 \
    git://github.com/webmproject/libwebp.git;protocol=https;nobranch=1;name=libwebp;destsuffix=rive-deps/webmproject_libwebp_v1.4.0 \
    git://github.com/luigi-rosso/luau.git;protocol=https;nobranch=1;name=luau;destsuffix=rive-deps/luigi-rosso_luau_rive_0_734_break \
    git://github.com/rive-app/miniaudio.git;protocol=https;nobranch=1;name=miniaudio;destsuffix=rive-deps/rive-app_miniaudio_rive_changes_13 \
    git://github.com/xiph/opus.git;protocol=https;nobranch=1;name=opus;destsuffix=rive-deps/xiph_opus_v1.5.2 \
    git://github.com/dabeaz/ply.git;protocol=https;nobranch=1;name=ply;destsuffix=rive-deps/dabeaz_ply_3.11 \
    git://github.com/Tehreer/SheenBidi.git;protocol=https;nobranch=1;name=sheenbidi;destsuffix=rive-deps/Tehreer_SheenBidi_v2.6 \
    git://github.com/rive-app/yoga.git;protocol=https;nobranch=1;name=yoga;destsuffix=rive-deps/rive-app_yoga_rive_yoga_b40b7659aa14 \
    git://github.com/madler/zlib.git;protocol=https;nobranch=1;name=zlib;destsuffix=rive-deps/madler_zlib_v1.3.1 \
"

SRCREV_FORMAT = "rive"
SRCREV_rive = "7781c44ff66a3f22e3625ed4182fccb2591ce717"
SRCREV_premakeninja = "14b7ca33e532a6ce35a5ac9498e8f16e64c2fa03"
SRCREV_harfbuzz = "08d34675f64b1ac4880f4f10c9fd474a56dd4399"
SRCREV_libhydrogen = "4c298c5e3012d891b8b375c6dd215f580a36ed60"
SRCREV_libjpeg = "2f995b502f6ea31cb130d93b5661bf468c114e19"
SRCREV_libpng = "ee7100989ae8d66b35ba400ee489d9cfb8d72dc2"
SRCREV_libwebp = "845d5476a866141ba35ac133f856fa62f0b7445f"
SRCREV_luau = "273061ce74da5e6865368ba5cc6e6160ec717860"
SRCREV_miniaudio = "ab06ee99c7ee09b1473ffc442620e556ddd9e890"
SRCREV_opus = "ddbe48383984d56acd9e1ab6a090c54ca6b735a6"
SRCREV_ply = "0f398b72618c1564d71f7dc0558e6722b241875a"
SRCREV_sheenbidi = "adfccc46504b1be37b8894f064121c56c31312f7"
SRCREV_yoga = "cbece6cbc19a70f0c0d62e340a9a5e4a443eea57"
SRCREV_zlib = "51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf"

PV = "0.2.0+git"

DEPENDS += "premake5-native ninja-native"

require conf/include/flutter-clang-toolchain.inc

# The host for ivi-homescreen is a Rust static library linked into the
# shared library.  It has no crates.
inherit cargo
CARGO_SRC_DIR = "native/platform/linux/ihs"

# cargo_common_do_patch_paths makes every named git SRC_URI a crate patch,
# and these are C sources the crate does not use; cargo stops on them.
python () {
    postfuncs = (d.getVarFlag('do_configure', 'postfuncs') or '').split()
    d.setVarFlag('do_configure', 'postfuncs', ' '.join(
        f for f in postfuncs if f != 'cargo_common_do_patch_paths'))
}

# premake takes --out relative to the directory it runs in, native/.
RIVE_OUT_REL = "out/yocto"
RIVE_OUT = "${S}/native/${RIVE_OUT_REL}"

# Premake's clang toolset runs clang, clang++ and ar from PATH.  These run
# the cross tools with this recipe's flags instead.
do_configure:append() {
    cp ${S}/runtime/renderer/src/shaders/Makefile.rive \
        ${S}/runtime/renderer/src/shaders/Makefile

    mkdir -p ${B}/rive-bin
    cat > ${B}/rive-bin/clang <<WRAP
#!/bin/sh
case " \$* " in
*" -c "*) exec ${CC} ${CFLAGS} "\$@" ;;
*) exec ${CC} "\$@" ${LDFLAGS} ;;
esac
WRAP
    cat > ${B}/rive-bin/clang++ <<WRAP
#!/bin/sh
case " \$* " in
*" -c "*) exec ${CXX} ${CXXFLAGS} "\$@" ;;
*) exec ${CXX} "\$@" ${LDFLAGS} ;;
esac
WRAP
    printf '#!/bin/sh\nexec %s "$@"\n' "${AR}" > ${B}/rive-bin/ar
    chmod 0755 ${B}/rive-bin/*
}

# The build in native/build.sh for "release flutter-runtime shared", with
# the ivi-homescreen host, and no --arch: the cross compiler sets that.
RIVE_PREMAKE_ARGS = " \
    --config=release \
    --out=${RIVE_OUT_REL} \
    --with_rive_text \
    --with_rive_layout \
    --with_rive_canvas \
    --with_rive_scripting \
    --with_objc_exceptions \
    --with_rive_path_query \
    --with_rive_audio=system \
    --with_rive_opus \
    --variant=system \
    --shared \
    --flutter_runtime \
    --with-pic \
    --no-lto \
    --raw_shaders \
    --with_ihs=${B}/target/${CARGO_TARGET_SUBDIR}/librive_ihs_host.a \
"

do_compile() {
    cargo_do_compile

    cd ${S}/native
    export PATH="${B}/rive-bin:$PATH"
    export DEPENDENCIES="${UNPACKDIR}/rive-deps"
    export PREMAKE_PATH="${UNPACKDIR}/premake-ninja:${S}/runtime/build"
    premake5 ninja ${RIVE_PREMAKE_ARGS}
    ninja -C ${RIVE_OUT} ${PARALLEL_MAKE}
}

# rive_native opens librive_native_plugin.so by name.
do_install() {
    install -Dm 0755 ${RIVE_OUT}/librive_native.so \
        ${D}${libdir}/librive_native_plugin.so
}

FILES_SOLIBSDEV = ""
INSANE_SKIP:${PN} += "dev-so"
FILES:${PN} = "${libdir}/librive_native_plugin.so"
