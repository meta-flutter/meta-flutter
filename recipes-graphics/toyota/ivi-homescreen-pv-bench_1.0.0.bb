#
# Copyright (c) 2020-2026 Joel Winarske
#
# SPDX-License-Identifier: MIT
#

SUMMARY = "pv_bench"
DESCRIPTION = "Platform-view composition benchmark app for the ivi-homescreen backends."

PUBSPEC_APPNAME = "pv_bench"
require ivi-homescreen-test.inc

# The app loads its platform view over FFI from libpv_bench_producer.so: the
# path in PV_BENCH_PRODUCER, else lib/ under the working directory.  The
# producer goes into the bundle's lib/ beside libapp.so, so starting the app
# from the bundle directory finds it.
#
# Upstream builds it with CMake out of tree against a configured embedder build,
# for libihs_shared.so and the generated ihs headers; ivi-homescreen-shared
# installs both.  It is one source file, so it is compiled directly.  It opens
# /dev/dri/renderD128 or renderD129 at run time for its GBM buffers.

inherit pkgconfig

DEPENDS += "ivi-homescreen-shared virtual/libgbm libdrm"

PV_BENCH_PRODUCER_SRC = "${S}/${FLUTTER_APPLICATION_PATH}/producer/pv_bench_producer.cc"

do_compile_producer() {
    defs=""
    if grep -q gbm_bo_create_with_modifiers2 ${STAGING_INCDIR}/gbm.h; then
        defs="-DHAVE_GBM_BO_CREATE_WITH_MODIFIERS2"
    fi
    ${CXX} ${CXXFLAGS} ${LDFLAGS} -std=c++17 -shared -fPIC -fvisibility=hidden \
        $defs -I${S}/shared/include \
        $(pkg-config --cflags gbm libdrm) \
        ${PV_BENCH_PRODUCER_SRC} -o ${B}/libpv_bench_producer.so \
        -lihs_shared $(pkg-config --libs gbm libdrm) -pthread
}
addtask compile_producer after do_configure before do_install

do_install:append() {
    for lib in ${D}${FLUTTER_INSTALL_DIR}/*/*/lib; do
        install -m 0755 ${B}/libpv_bench_producer.so $lib/
    done
}

FILES:${PN} += "${FLUTTER_INSTALL_DIR}"
