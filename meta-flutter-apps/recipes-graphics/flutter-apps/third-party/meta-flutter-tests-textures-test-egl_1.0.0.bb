#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "test_egl"
DESCRIPTION = "A new Flutter project."
AUTHOR = "Misc"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=df6bd2163489eedcdea6b9406bcbe1dd"

SRCREV = "82d18be2352c288c2bce87ab37475715c359df16"
SRC_URI = "git://github.com/meta-flutter/tests;lfs=0;branch=main;protocol=https"

S = "${WORKDIR}/git"

PUBSPEC_APPNAME = "test_egl"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "meta-flutter-tests-textures-test-egl"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "textures/test_egl"

inherit flutter-app

FILESEXTRAPATHS_prepend := "${THISDIR}:"
SRC_URI += "file://meta-flutter-tests-textures-test-egl-pubspec.lock"
require meta-flutter-tests-textures-test-egl-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "meta-flutter-tests-textures-test-egl-pubspec.lock"
