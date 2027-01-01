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
SRCREV = "e2e506dbb0498ec4b2811caef1263873737ef4e2"
SRC_URI = "git://github.com/jwinarske/firebase_ffi.git;branch=main;protocol=https"
S = "${WORKDIR}/git"

# What a firebase_ffi app needs that is not specific to this repository:
# the hook's user_defines, the Firestore switch, the link check and
# google-services.json.
inherit firebase-ffi-app

# The pub cache is vendored: every package the app resolves is in SRC_URI with
# a checksum, and the build resolves offline against the app's own lockfile.
# The roll writes both files beside this include, from the firebase_ffi entry
# in meta-flutter-apps/conf/flutter-apps.json, whose rev has to match SRCREV.
#
# After `inherit flutter-app-native`, which pulls in flutter-app: inheriting
# pub-cache first lets common.inc's PUB_CACHE assignment win. See
# flutter-sdk-app.inc.
PUBVENDOR_NAME ?= "jwinarske-firebase-ffi-${@'${FLUTTER_APPLICATION_PATH}'.replace('/', '-').replace('_', '-')}"
FILESEXTRAPATHS_prepend := "${THISDIR}:"
SRC_URI += "file://${PUBVENDOR_NAME}-pubspec.lock"
require ${PUBVENDOR_NAME}-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "${PUBVENDOR_NAME}-pubspec.lock"
