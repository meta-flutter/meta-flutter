#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "cross_file_android_example"
DESCRIPTION = "Demonstrates how to use the cross_file_android plugin."
AUTHOR = "Google"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=2b36ca50262dc615e560c27654badb26"

SRCREV = "fb89bf6ddd659268cbf695c7f1bd31e5e30ea360"
SRC_URI = "git://github.com/flutter/packages.git;lfs=1;branch=main;protocol=https"

S = "${WORKDIR}/git"

PUBSPEC_APPNAME = "cross_file_android_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "flutter-packages-cross-file-cross-file-android-cross-file-android-example"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "packages/cross_file/cross_file_android/example"

inherit flutter-app

FILESEXTRAPATHS:prepend := "${THISDIR}:"
SRC_URI += "file://flutter-packages-cross-file-cross-file-android-cross-file-android-example-pubspec.lock"
require flutter-packages-cross-file-cross-file-android-cross-file-android-example-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "flutter-packages-cross-file-cross-file-android-cross-file-android-example-pubspec.lock"
