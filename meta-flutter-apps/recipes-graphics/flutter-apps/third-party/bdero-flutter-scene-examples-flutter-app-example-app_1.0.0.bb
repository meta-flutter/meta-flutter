#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "example_app"
DESCRIPTION = "flutter_scene example project."
AUTHOR = "Brandon DeRosier"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://LICENSE;md5=bd3b5df74c82765dfbbb94cbc5e3b7ff"

SRCREV = "2dc99664966035be003851e1b507f30b19907be9"
SRC_URI = " \
    git://github.com/bdero/flutter_scene.git;lfs=0;branch=master;protocol=https \
    file://flutter_scene/0001-Build-the-native-libraries-from-source-for-Yocto.patch \
    file://flutter_scene/config.toml \
"

S = "${WORKDIR}/git"

PUBSPEC_APPNAME = "example_app"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "bdero-flutter-scene-examples-flutter-app-example-app"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "examples/flutter_app"
# A pub workspace: hooks read user_defines from the root.
FLUTTER_PUB_ROOT = ""
# rapier builds with cargo.
FLUTTER_NATIVE_CARGO = "1"
# soloud, box3d and flutter_scene_input build with CBuilder.
FLUTTER_NATIVE_CC = "1"
# ivi-homescreen reads the engine switches from the bundle.
APP_CONFIG = "flutter_scene/config.toml"
inherit flutter-app-native

inherit flutter-app

FILESEXTRAPATHS:prepend := "${THISDIR}:"
SRC_URI += "file://bdero-flutter-scene-examples-flutter-app-example-app-pubspec.lock"
require bdero-flutter-scene-examples-flutter-app-example-app-pubcache.inc
require bdero-flutter-scene-examples-flutter-app-example-app-crates.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}"
PUBSPEC_LOCK_FILE = "bdero-flutter-scene-examples-flutter-app-example-app-pubspec.lock"
