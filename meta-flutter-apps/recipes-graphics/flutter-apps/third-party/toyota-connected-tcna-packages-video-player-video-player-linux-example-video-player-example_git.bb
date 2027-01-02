#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "video_player_example"
DESCRIPTION = "Demonstrates how to use the video_player plugin."
AUTHOR = "Toyota Connected North America"
HOMEPAGE = "None"
BUGTRACKER = "None"
SECTION = "graphics"

LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://LICENSE;md5=d73cf6ba84211d8b7fd0d2865b678fe8"

SRCREV = "4fec8424b2d9d0dc9f2a61af770f8f035c341070"
SRC_URI = "git://github.com/toyota-connected/tcna-packages.git;lfs=0;branch=v3.0;protocol=https"

S = "${WORKDIR}/git"

PUBSPEC_APPNAME = "video_player_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "toyota-connected-tcna-packages-video-player-video-player-linux-example-video-player-example"
PUBSPEC_IGNORE_LOCKFILE = "0"
FLUTTER_APPLICATION_PATH = "packages/video_player/video_player_linux/example/basic"

inherit flutter-app

FILESEXTRAPATHS_prepend := "${THISDIR}:"
SRC_URI += "file://toyota-connected-tcna-packages-video-player-video-player-linux-example-video-player-example-pubspec.lock"
require toyota-connected-tcna-packages-video-player-video-player-linux-example-video-player-example-pubcache.inc
inherit pub-cache
PUBSPEC_APP_DIR = "${S}/${FLUTTER_APPLICATION_PATH}"
PUBSPEC_LOCK_FILE = "toyota-connected-tcna-packages-video-player-video-player-linux-example-video-player-example-pubspec.lock"
