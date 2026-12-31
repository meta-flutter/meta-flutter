#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#
# Premake, for projects that describe their build in premake5.lua (Rive).
# Built the way upstream bootstraps it: a small premake builds the real one.
#

SUMMARY = "Premake build configuration tool"
HOMEPAGE = "https://premake.github.io"
BUGTRACKER = "https://github.com/premake/premake-core/issues"
SECTION = "devel"

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE.txt;md5=809dddcc2d654c695eea8e318fe7d606"

SRC_URI = "git://github.com/premake/premake-core.git;protocol=https;nobranch=1 \
           file://0001-premake5-keep-symbols-in-the-release-build.patch \
           "

S = "${WORKDIR}/git"

# v5.0.0-beta7
SRCREV = "ba2c383c0456aa75d1b93faf62f4aec2691f23b2"

DEPENDS = "util-linux-native"

inherit native

B = "${S}"

do_configure[noexec] = "1"

# The bootstrap step compiles with $(CC) alone, so the flags that find
# libuuid in the native sysroot ride in CC.
do_compile() {
    oe_runmake -f Bootstrap.mak linux \
        CC="${CC} ${CPPFLAGS} ${CFLAGS} ${LDFLAGS}"
}

do_install() {
    install -Dm 0755 ${S}/bin/release/premake5 ${D}${bindir}/premake5
}
