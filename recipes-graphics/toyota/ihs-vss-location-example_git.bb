#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#
# The ihs_vss_location example: GNSS alone against GNSS with speed and yaw
# rate, drawn on a test track through a GNSS outage.  Run it under
# ivi-homescreen with a KUKSA databroker and ihs-vss-location-sim, the
# simulated car, which is gpsd on 127.0.0.1:2947 and publishes speed and yaw
# rate.  IHS_GPSD and IHS_KUKSA point the app elsewhere.
#
# The app loads libihs_vss_location.so from ihs-vss-location instead of
# building it with cargo.
#

SUMMARY = "ihs_vss_location example app"
DESCRIPTION = "Flutter app that shows the ivi-homescreen location service \
through a GNSS outage, with and without vehicle speed and yaw rate from a \
KUKSA databroker."
AUTHOR = "joel.winarske@toyotaconnected.com"
HOMEPAGE = "https://github.com/toyota-connected/ihs_vss_location"
BUGTRACKER = "https://github.com/toyota-connected/ihs_vss_location/issues"
SECTION = "graphics"

LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=1bb8e4c9af5dd10ccb6c8bae63fb4a2d"

SRC_URI = "git://github.com/toyota-connected/ihs_vss_location.git;protocol=https;branch=main"

S = "${WORKDIR}/git"
SRCREV = "cab7838568e5253ebcce18131b614b296f6f2e13"

PV = "0.1.0+git"

PUBSPEC_APPNAME = "ihs_vss_location_example"
FLUTTER_APPLICATION_PATH = "dart/ihs_vss_location/example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "${PN}"

FLUTTER_NATIVE_USER_DEFINES = '{"ihs_vss_location": {"system_library": true}}'

inherit flutter-app-native

FILESEXTRAPATHS:prepend := "${THISDIR}/pubvendor:"
SRC_URI += "file://toyota-connected-ihs-vss-location-example-pubspec.lock"
require pubvendor/toyota-connected-ihs-vss-location-example-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "toyota-connected-ihs-vss-location-example-pubspec.lock"

# The databroker comes with ivi-homescreen's 'vss-location' PACKAGECONFIG.
# DejaVu Sans, regular and bold, is the font the app names.
RDEPENDS:${PN} += "ihs-vss-location ttf-dejavu-sans"
