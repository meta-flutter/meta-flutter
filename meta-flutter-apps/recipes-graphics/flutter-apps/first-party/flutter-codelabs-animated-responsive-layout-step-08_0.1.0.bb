#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "animated_responsive_layout"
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

PUBSPEC_APPNAME = "animated_responsive_layout"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "flutter-codelabs-animated-responsive-layout-step-08"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "animated-responsive-layout/step_08"

inherit flutter-app

FILESEXTRAPATHS:prepend := "${THISDIR}:"
SRC_URI += "file://flutter-codelabs-animated-responsive-layout-step-08-pubspec.lock"
require flutter-codelabs-animated-responsive-layout-step-08-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "flutter-codelabs-animated-responsive-layout-step-08-pubspec.lock"
