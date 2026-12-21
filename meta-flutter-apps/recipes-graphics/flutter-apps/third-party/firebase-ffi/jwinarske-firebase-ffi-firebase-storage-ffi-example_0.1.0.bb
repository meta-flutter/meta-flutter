#
# Copyright (c) 2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "firebase_storage_ffi_example"
DESCRIPTION = "Minimal firebase_storage app for desktop Linux. Uploads a small \
object and downloads it again."

FLUTTER_APPLICATION_PATH = "packages/firebase_storage_ffi/example"
PUBSPEC_APPNAME = "firebase_storage_ffi_example"
FLUTTER_APPLICATION_INSTALL_SUFFIX = "firebase-storage-ffi-example"
FIREBASE_FFI_PRODUCTS = "auth database storage"

require firebase-ffi.inc
