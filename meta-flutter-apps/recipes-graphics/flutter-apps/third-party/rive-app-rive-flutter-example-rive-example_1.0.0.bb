#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "rive_example"
DESCRIPTION = "A collection of Rive Flutter examples"
AUTHOR = "Rive"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=c52243a14a066c83e50525d9ad046678"

SRCREV = "2ab6cc7ab8259155b59744414ba2f5fec75615dc"
SRC_URI = " \
    git://github.com/rive-app/rive-flutter.git;lfs=1;branch=master;protocol=https \
    file://rive-flutter/0001-example-take-rive_native-from-meta-flutter-rive-native.patch \
"

S = "${WORKDIR}/git"

PUBSPEC_APPNAME = "rive_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "rive-app-rive-flutter-example-rive-example"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "example"

inherit flutter-app

FILESEXTRAPATHS:prepend := "${THISDIR}:"
SRC_URI += "file://rive-app-rive-flutter-example-rive-example-pubspec.lock"
require rive-app-rive-flutter-example-rive-example-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "rive-app-rive-flutter-example-rive-example-pubspec.lock"

RDEPENDS:${PN} += " \
    rive-native-plugin \
"
