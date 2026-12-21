#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "Package of Flutter flutter samples apps"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} += " \
    flutter-samples-animations \
    flutter-samples-asset-transformation \
    flutter-samples-cupertino-gallery \
    flutter-samples-date-planner \
    flutter-samples-form-app \
    flutter-samples-material-3-demo \
    flutter-samples-navigation-and-routing-bookstore \
    flutter-samples-simple-sdf \
    flutter-samples-simple-shader \
    flutter-samples-testing-app \
"
