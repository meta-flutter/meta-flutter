#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "firebase_database_example"
DESCRIPTION = "Demonstrates how to use the firebase_database plugin."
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

PUBSPEC_APPNAME = "firebase_database_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "firebase-flutterfire-packages-firebase-database-firebase-database-example"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "packages/firebase_database/firebase_database/example"
# firebase_ffi reads its user_defines at the workspace root.
FLUTTER_PUB_ROOT = ""
FIREBASE_FFI_PRODUCTS = "auth database"
inherit firebase-ffi-app

inherit flutter-app

FILESEXTRAPATHS_prepend := "${THISDIR}:"
SRC_URI += "file://firebase-flutterfire-packages-firebase-database-firebase-database-example-pubspec.lock"
require firebase-flutterfire-packages-firebase-database-firebase-database-example-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}"
PUBSPEC_LOCK_FILE = "firebase-flutterfire-packages-firebase-database-firebase-database-example-pubspec.lock"
