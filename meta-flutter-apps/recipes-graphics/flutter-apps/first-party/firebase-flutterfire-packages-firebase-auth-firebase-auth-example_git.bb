#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "firebase_auth_example"
DESCRIPTION = "Demonstrates how to use the firebase_auth plugin."
AUTHOR = "Google"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=93a5f7c47732566fb2849f7dcddabeaf"

SRCREV = "d41e30a808b47458d7ebd402862bcd55d8563ccb"
SRC_URI = " \
    git://github.com/firebase/flutterfire.git;lfs=0;branch=master;protocol=https \
    file://flutterfire/0001-firebase_auth-example-drop-flutter_signin_button.patch \
"

PUBSPEC_APPNAME = "firebase_auth_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "firebase-flutterfire-packages-firebase-auth-firebase-auth-example"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "packages/firebase_auth/firebase_auth/example"

inherit flutter-app

FILESEXTRAPATHS:prepend := "${THISDIR}:"
SRC_URI += "file://firebase-flutterfire-packages-firebase-auth-firebase-auth-example-pubspec.lock"
require firebase-flutterfire-packages-firebase-auth-firebase-auth-example-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "firebase-flutterfire-packages-firebase-auth-firebase-auth-example-pubspec.lock"
SRC_URI += "file://firebase-flutterfire-packages-firebase-auth-firebase-auth-example-pubspec_overrides.yaml"
PUBSPEC_OVERRIDES_FILE = "firebase-flutterfire-packages-firebase-auth-firebase-auth-example-pubspec_overrides.yaml"
