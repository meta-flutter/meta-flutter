#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "asset_transformation"
DESCRIPTION = "A new Flutter project."
AUTHOR = "Google"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "Apache-2.0 & BSD-3-Clause & OFL-1.1"
LIC_FILES_CHKSUM = "file://LICENSE;md5=b7eeb61b41ae366e94383bca5e113fce"

SRCREV = "6e54d9000b5d39be3e29c4938a248da570579347"
SRC_URI = "git://github.com/flutter/samples.git;lfs=1;branch=main;protocol=https"

S = "${WORKDIR}/git"

PUBSPEC_APPNAME = "asset_transformation"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "flutter-samples-asset-transformation"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "asset_transformation"

inherit flutter-app

FILESEXTRAPATHS_prepend := "${THISDIR}:"
SRC_URI += "file://flutter-samples-asset-transformation-pubspec.lock"
require flutter-samples-asset-transformation-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}"
PUBSPEC_LOCK_FILE = "flutter-samples-asset-transformation-pubspec.lock"
