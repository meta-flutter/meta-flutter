#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "firebase_ui_localizations_example"
DESCRIPTION = "A new Flutter project."
AUTHOR = "Google"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=3b83ef96387f14655fc854ddc3c6bd57"

SRCREV = "4c424174e759640e37d04cc2f8d293f352b03f7b"
SRC_URI = "git://github.com/firebase/FirebaseUI-Flutter;lfs=0;branch=main;protocol=https"

S = "${WORKDIR}/git"

PUBSPEC_APPNAME = "firebase_ui_localizations_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "firebase-firebaseui-flutter-packages-firebase-ui-localizations-example"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "packages/firebase_ui_localizations/example"

inherit flutter-app

FILESEXTRAPATHS:prepend := "${THISDIR}:"
SRC_URI += "file://firebase-firebaseui-flutter-packages-firebase-ui-localizations-example-pubspec.lock"
require firebase-firebaseui-flutter-packages-firebase-ui-localizations-example-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}"
PUBSPEC_LOCK_FILE = "firebase-firebaseui-flutter-packages-firebase-ui-localizations-example-pubspec.lock"
