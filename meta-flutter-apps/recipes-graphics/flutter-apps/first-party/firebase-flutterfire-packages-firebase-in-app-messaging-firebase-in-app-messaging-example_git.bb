#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "firebase_in_app_messaging_example"
DESCRIPTION = "Demonstrates how to use the firebase_in_app_messaging plugin."
AUTHOR = "Google"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=93a5f7c47732566fb2849f7dcddabeaf"

SRCREV = "1964f136b0a712a751c4a546d6355443d46d919c"
SRC_URI = " \
    git://github.com/firebase/flutterfire.git;lfs=0;branch=main;protocol=https \
    file://flutterfire/0001-examples-run-on-Linux-through-firebase_ffi.patch \
"

S = "${WORKDIR}/git"

PUBSPEC_APPNAME = "firebase_in_app_messaging_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "firebase-flutterfire-packages-firebase-in-app-messaging-firebase-in-app-messaging-example"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "packages/firebase_in_app_messaging/firebase_in_app_messaging/example"

inherit flutter-app

FILESEXTRAPATHS:prepend := "${THISDIR}:"
SRC_URI += "file://firebase-flutterfire-packages-firebase-in-app-messaging-firebase-in-app-messaging-example-pubspec.lock"
require firebase-flutterfire-packages-firebase-in-app-messaging-firebase-in-app-messaging-example-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}"
PUBSPEC_LOCK_FILE = "firebase-flutterfire-packages-firebase-in-app-messaging-firebase-in-app-messaging-example-pubspec.lock"
