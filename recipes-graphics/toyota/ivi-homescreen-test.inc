#
# Copyright (c) 2020-2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#
# Shared body for the ivi-homescreen v3.0 integration test applications, which
# live under test/integration in the embedder repository.
#
# Each app drives one embedder subsystem -- keyboard, multi-touch, multi-view,
# watchdog, OSGi, MCP -- through its platform channels, so an app is only
# meaningful against the embedder it was written for. They pin the same revision
# as the v3 embedder recipes rather than following the branch: HOMESCREEN_COMMIT
# is the one knob for both, and a mismatched pair tests nothing useful.
#
# test/integration also holds app-test, flutter_view-test and texture-test.
# Those are C++ sources built by the embedder's own CMake, not Flutter
# applications, so they have no recipe here.
#
# Consumers set PUBSPEC_APPNAME before the require; the application path and
# the vendored pub cache follow from it.
#

AUTHOR = "Toyota Connected North America"
HOMEPAGE = "https://github.com/toyota-connected/ivi-homescreen"
BUGTRACKER = "https://github.com/toyota-connected/ivi-homescreen/issues"
SECTION = "graphics"

LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=8a62644749cfcbf338f283868701902f"

HOMESCREEN_COMMIT ??= "e9c304111ff232bd97813cd32c6db5526611d300"
SRCREV = "${HOMESCREEN_COMMIT}"

# Plain git rather than the embedder's gitsm. The apps are pure Dart and none of
# the submodules contribute to a bundle, so cloning them would only cost time.
SRC_URI = "git://github.com/toyota-connected/ivi-homescreen.git;protocol=https;branch=v3.0"
S = "${WORKDIR}/git"

FLUTTER_APPLICATION_DIR ??= "test/integration"
FLUTTER_APPLICATION_PATH = "${FLUTTER_APPLICATION_DIR}/${PUBSPEC_APPNAME}"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "${PN}"

inherit flutter-app

# The pub cache comes through SRC_URI.  The roll writes the fragments to
# pubvendor/ from the ivi-homescreen entry in flutter-apps.json, whose rev must
# be HOMESCREEN_COMMIT.
PUBVENDOR_NAME = "toyota-connected-ivi-homescreen-${@'${FLUTTER_APPLICATION_PATH}'.replace('/', '-').replace('_', '-')}"
FILESEXTRAPATHS:prepend := "${THISDIR}/pubvendor:"
SRC_URI += "file://${PUBVENDOR_NAME}-pubspec.lock"
require pubvendor/${PUBVENDOR_NAME}-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "${PUBVENDOR_NAME}-pubspec.lock"
