#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "varfont_shader_puzzle"
DESCRIPTION = "A new Flutter project."
AUTHOR = "Google"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "BSD-3-Clause & Apache-2.0 & OFL-1.1"
LIC_FILES_CHKSUM = "file://LICENSE;md5=2236ec4fe71a8ee7ed6fa6e7aeb8aae1"

SRCREV = "6dccadf6d60052ebb499877d81d4f7dc0ed4ddf1"
SRC_URI = "git://github.com/flutter/demos.git;lfs=0;branch=main;protocol=https"

S = "${WORKDIR}/git"

PUBSPEC_APPNAME = "varfont_shader_puzzle"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "flutter-demos-varfont-shader-puzzle"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "varfont_shader_puzzle"

inherit flutter-app

FILESEXTRAPATHS_prepend := "${THISDIR}:"
SRC_URI += "file://flutter-demos-varfont-shader-puzzle-pubspec.lock"
require flutter-demos-varfont-shader-puzzle-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "flutter-demos-varfont-shader-puzzle-pubspec.lock"
