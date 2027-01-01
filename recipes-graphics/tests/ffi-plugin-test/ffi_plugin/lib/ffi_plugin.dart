import 'dart:ffi';

// The plugin's native code is called through dart:ffi, so there is nothing
// to register. The library is not built here: the test app is built, not run.
int add(int a, int b) => DynamicLibrary.open('libffi_plugin.so')
    .lookupFunction<Int32 Function(Int32, Int32), int Function(int, int)>('add')(a, b);
