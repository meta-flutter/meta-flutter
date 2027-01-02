#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "pinball"
DESCRIPTION = "Google I/O 2022 Pinball game built with Flutter and Firebase"
AUTHOR = "Google"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=a0477073a4ef7f9565581e6dda538570"

SRCREV = "feabc63d4de0d3f9a5f6038334d89a8baa5ed88b"
SRC_URI = " \
    git://github.com/flutter-team-archive/pinball;lfs=0;branch=main;protocol=https \
    file://pinball/0001-Update-intl-to-0.20-and-generate-localizations-into-.patch \
    file://pinball/0002-Use-firebase_ffi-for-Firebase-on-Linux.patch \
    file://pinball/0003-Run-without-a-Firebase-project.patch \
    file://pinball/0004-Update-flame-to-1.38.patch \
    file://pinball/0005-Load-the-pooled-sound-effects-as-assets.patch \
"

S = "${WORKDIR}/git"

PUBSPEC_APPNAME = "pinball"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "flutter-team-archive-pinball"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = ""
FIREBASE_FFI_PRODUCTS = "auth firestore"
FIREBASE_FFI_NEEDS_FIRESTORE = "1"
inherit firebase-ffi-app

inherit flutter-app

FILESEXTRAPATHS_prepend := "${THISDIR}:"
SRC_URI += "file://flutter-team-archive-pinball-pubspec.lock"
require flutter-team-archive-pinball-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "flutter-team-archive-pinball-pubspec.lock"
