#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "cloud_firestore_ffi_example"
DESCRIPTION = "Minimal cloud_firestore app for desktop Linux. Writes a \
document and reads it back."

FLUTTER_APPLICATION_PATH = "packages/cloud_firestore_ffi/example"
PUBSPEC_APPNAME = "cloud_firestore_ffi_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "cloud-firestore-ffi-example"
FIREBASE_FFI_PRODUCTS = "auth database firestore"
FIREBASE_FFI_NEEDS_FIRESTORE = "1"

require firebase-ffi.inc
