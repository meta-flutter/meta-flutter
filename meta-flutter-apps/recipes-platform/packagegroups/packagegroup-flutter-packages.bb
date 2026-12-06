#
# Copyright (c) 2020-2025 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "Package of Flutter flutter packages apps"

PACKAGE_ARCH = "${MACHINE_ARCH}"

inherit packagegroup

RDEPENDS:${PN} += " \
    flutter-packages-animations-example \
    flutter-packages-camera-example \
    flutter-packages-cross-file-cross-file-android-cross-file-android-example \
    flutter-packages-cross-file-cross-file-cross-file-example \
    flutter-packages-cross-file-cross-file-darwin-cross-file-darwin-example \
    flutter-packages-cross-file-cross-file-io-cross-file-io-example \
    flutter-packages-cross-file-cross-file-web-cross-file-web-example \
    flutter-packages-cupertino-ui-cupertino-ui-examples \
    flutter-packages-espresso-example \
    flutter-packages-extension-google-sign-in-as-googleapis-auth-extension-google-sign-in-example \
    flutter-packages-flutter-lints-example \
    flutter-packages-flutter-shaders-example \
    flutter-packages-go-router-builder-go-router-builder-example \
    flutter-packages-go-router-go-router-examples \
    flutter-packages-google-adsense-google-adsense-example \
    flutter-packages-google-fonts-google-fonts-tester \
    flutter-packages-google-maps-flutter-google-maps-flutter-google-maps-flutter-example \
    flutter-packages-google-maps-flutter-google-maps-flutter-ios-sdk10-google-maps-flutter-example \
    flutter-packages-google-maps-flutter-google-maps-flutter-ios-sdk11-google-maps-flutter-example \
    flutter-packages-google-maps-flutter-google-maps-flutter-ios-sdk9-google-maps-flutter-example \
    flutter-packages-google-maps-flutter-google-maps-flutter-web-example-3-google-maps-flutter-web-integration-tests \
    flutter-packages-google-maps-flutter-google-maps-flutter-web-example-google-maps-flutter-web-integration-tests \
    flutter-packages-google-sign-in-google-sign-in-google-sign-in-example \
    flutter-packages-image-picker-image-picker-image-picker-example \
    flutter-packages-image-picker-image-picker-linux-example \
    flutter-packages-in-app-purchase-in-app-purchase-in-app-purchase-example \
    flutter-packages-interactive-media-ads-interactive-media-ads-example \
    flutter-packages-local-auth-local-auth-darwin-local-auth-darwin-example \
    flutter-packages-local-auth-local-auth-local-auth-example \
    flutter-packages-material-ui-material-ui-examples \
    flutter-packages-material-ui-test-apps-a11y-assessments \
    flutter-packages-path-provider-path-provider-linux-pathproviderexample \
    flutter-packages-pigeon-example-native-interop-pigeon-native-interop-app \
    flutter-packages-pigeon-platform-tests-alternate-language-test-plugin-alternate-language-test-plugin-example \
    flutter-packages-pigeon-platform-tests-test-plugin-test-plugin-example \
    flutter-packages-pointer-interceptor-pointer-interceptor-pointer-interceptor-example \
    flutter-packages-quick-actions-quick-actions-quick-actions-example \
    flutter-packages-rfw-example-hello \
    flutter-packages-rfw-example-local \
    flutter-packages-rfw-example-remote \
    flutter-packages-shared-preferences-shared-preferences-linux-shared-preferences-linux-example \
    flutter-packages-shared-preferences-shared-preferences-shared-preferences-tool \
    flutter-packages-third-party-packages-flutter-svg-example \
    flutter-packages-two-dimensional-scrollables-two-dimensional-examples \
    flutter-packages-url-launcher-url-launcher-linux-url-launcher-example \
    flutter-packages-vector-graphics-example \
    flutter-packages-webview-flutter-webview-flutter-android-webview-flutter-android-example \
    flutter-packages-webview-flutter-webview-flutter-webview-flutter-example \
    flutter-packages-xdg-directories-xdg-directories-example \
"
