#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "firebase_core_ffi_example"
DESCRIPTION = "Minimal firebase_core app for desktop Linux. Initializes \
Firebase and shows the project it reached."

FLUTTER_APPLICATION_PATH = "packages/firebase_core_ffi/example"
PUBSPEC_APPNAME = "firebase_core_ffi_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "firebase-core-ffi-example"
FIREBASE_FFI_PRODUCTS = "auth database"

require firebase-ffi.inc
