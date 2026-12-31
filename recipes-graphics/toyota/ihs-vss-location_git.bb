#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#
# Vehicle speed, yaw rate and gear from a KUKSA databroker, as a source for
# the ivi-homescreen location service.  A Flutter app registers it through
# the ihs_vss_location Dart package with, in its pubspec.yaml:
#
#   hooks:
#     user_defines:
#       ihs_vss_location:
#         system_library: true
#
# The package then loads libihs_vss_location.so by that name, so the library
# is installed unversioned.
#

SUMMARY = "KUKSA databroker source for the ivi-homescreen location service"
DESCRIPTION = "Vehicle speed and yaw rate from a KUKSA databroker, fused \
with GNSS by the ivi-homescreen location service's kalman.ctrv filter."
HOMEPAGE = "https://github.com/toyota-connected/ihs_vss_location"
BUGTRACKER = "https://github.com/toyota-connected/ihs_vss_location/issues"
SECTION = "libs"

LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=1bb8e4c9af5dd10ccb6c8bae63fb4a2d"

SRC_URI = "git://github.com/toyota-connected/ihs_vss_location.git;protocol=https;branch=main"

S = "${WORKDIR}/git"
SRCREV = "cab7838568e5253ebcce18131b614b296f6f2e13"
PV = "0.1.0+git"

inherit cargo cargo-update-recipe-crates

require ${BPN}-crates.inc

# The library only; examples/drive.rs needs a running databroker.
CARGO_BUILD_FLAGS += "--lib"

# 'sim': a simulated car for ihs-vss-location-example, in ${PN}-sim.  It
# serves gpsd's protocol and publishes speed and yaw rate to the databroker.
# Not for a production image.
PACKAGECONFIG ??= ""
PACKAGECONFIG[sim] = ""
CARGO_BUILD_FLAGS += "${@bb.utils.contains('PACKAGECONFIG', 'sim', '--example sim', '', d)}"

do_install() {
    install -d ${D}${libdir} ${D}${includedir}
    install -m 0755 ${B}/target/${CARGO_TARGET_SUBDIR}/libihs_vss_location.so \
        ${D}${libdir}/
    install -m 0644 ${S}/include/ihs_vss_location.h ${D}${includedir}/

    if ${@bb.utils.contains('PACKAGECONFIG', 'sim', 'true', 'false', d)}; then
        install -d ${D}${libexecdir}/${BPN} ${D}${datadir}/${BPN} ${D}${bindir}
        install -m 0755 ${B}/target/${CARGO_TARGET_SUBDIR}/examples/sim \
            ${D}${libexecdir}/${BPN}/
        install -m 0644 ${S}/dart/ihs_vss_location/example/assets/track.json \
            ${D}${datadir}/${BPN}/
        # The sim's built-in track path is in the build tree; a later --track
        # still wins.
        printf '#!/bin/sh\nexec %s --track %s "$@"\n' \
            ${libexecdir}/${BPN}/sim ${datadir}/${BPN}/track.json \
            > ${D}${bindir}/${BPN}-sim
        chmod 0755 ${D}${bindir}/${BPN}-sim
    fi
}

PACKAGES =+ "${PN}-sim"
FILES:${PN}-sim = "${bindir}/${BPN}-sim ${libexecdir}/${BPN} ${datadir}/${BPN}"

# A cdylib has no SONAME, and the Dart package loads the unversioned name.
SOLIBS = ".so"
FILES_SOLIBSDEV = ""

# Nothing of ivi-homescreen at build or run time: it finds the location
# service's register call in the running shell with dlsym.
