#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "patterns_codelab"
DESCRIPTION = "A new Flutter project."
AUTHOR = "Google"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=9d8e3b6e2d6f5ebb2e15ef8b4c937df3"

SRCREV = "70931fb048a11a3152ef4c713f9d69027a9cab38"
SRC_URI = "git://github.com/flutter/codelabs.git;lfs=1;branch=main;protocol=https"

S = "${WORKDIR}/git"

PUBSPEC_APPNAME = "patterns_codelab"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "flutter-codelabs-dart-patterns-and-records-step-12-patterns-codelab"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "dart-patterns-and-records/step_12"

inherit flutter-app

FILESEXTRAPATHS_prepend := "${THISDIR}:"
SRC_URI += "file://flutter-codelabs-dart-patterns-and-records-step-12-patterns-codelab-pubspec.lock"
require flutter-codelabs-dart-patterns-and-records-step-12-patterns-codelab-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "flutter-codelabs-dart-patterns-and-records-step-12-patterns-codelab-pubspec.lock"
