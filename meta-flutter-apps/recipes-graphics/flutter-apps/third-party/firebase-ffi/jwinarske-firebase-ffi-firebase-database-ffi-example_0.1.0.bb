#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "firebase_database_ffi_example"
DESCRIPTION = "Minimal firebase_database app for desktop Linux. Writes a node \
and reads it back."

FLUTTER_APPLICATION_PATH = "packages/firebase_database_ffi/example"
PUBSPEC_APPNAME = "firebase_database_ffi_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "firebase-database-ffi-example"
FIREBASE_FFI_PRODUCTS = "auth database"

require firebase-ffi.inc
