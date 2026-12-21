#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "Package of Flutter flutter codelabs apps"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} += " \
    flutter-codelabs-animated-responsive-layout-step-08 \
    flutter-codelabs-animations-step-05-d-quiz \
    flutter-codelabs-brick-breaker-step-10 \
    flutter-codelabs-dart-patterns-and-records-step-12-patterns-codelab \
    flutter-codelabs-deeplink-cookbook \
    flutter-codelabs-generate-crossword-step-09 \
    flutter-codelabs-namer-step-08-namer-app \
"
