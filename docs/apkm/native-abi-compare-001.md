# Native ABI comparison — batch 001

## Result

The x86 and x86_64 splits contain the same 11 shared-library filenames. Each ELF header matches its containing ABI directory:

- x86: ELF32, e_machine 3.
- x86_64: ELF64, e_machine 62.

For all 11 corresponding libraries, the dynamic dependency (DT_NEEDED) lists and SONAME values match across the two architectures. This is static metadata parity only; it does not prove runtime behavior or absence of ABI-specific defects.

## Dynamic dependency parity

| Shared library | DT_NEEDED dependencies (same for both ABIs) |
|---|---|
| libandroidx.graphics.path.so | libm.so, libdl.so, libc.so |
| libcapture.so | liblog.so, libdl.so, libz.so, libm.so, libc.so |
| libdatastore_shared_counter.so | libm.so, libdl.so, libc.so |
| libimage_processing_util_jni.so | liblog.so, libandroid.so, libjnigraphics.so, libm.so, libdl.so, libc.so |
| liblkjingle_peerconnection_so.so | libEGL.so, libdl.so, libm.so, liblog.so, libc.so |
| libopenai_xplat_export.so | libandroid.so, libdl.so, liblog.so, libm.so, libz.so, libEGL.so, libGLESv3.so, libjnigraphics.so, libc.so |
| libpl_droidsonroids_gif.so | libjnigraphics.so, libandroid.so, libGLESv2.so, liblog.so, libm.so, libdl.so, libc.so |
| librenderscript-toolkit.so | libjnigraphics.so, liblog.so, libdl.so, libm.so, libc.so |
| libsentry-android.so | liblog.so, libsentry.so, libm.so, libdl.so, libc.so |
| libsentry.so | libdl.so, liblog.so, libm.so, libc.so |
| libsurface_util_jni.so | libandroid.so, libm.so, libdl.so, libc.so |

## Size profile

The native payload is concentrated in three libraries in both ABIs:

| Library | x86 | x86_64 |
|---|---:|---:|
| libopenai_xplat_export.so | 9.91 MiB | 9.51 MiB |
| liblkjingle_peerconnection_so.so | 6.75 MiB | 6.17 MiB |
| libcapture.so | 2.08 MiB | 2.04 MiB |

Those three files account for approximately 93.5% of the x86 native payload and 93.1% of the x86_64 native payload. They are the primary future profiling targets, but their purpose and source-level composition cannot be safely changed from these compiled artifacts alone.

## Verification method and limitations

- ELF header fields were checked with readelf.
- Dynamic dependencies were read from ELF dynamic sections.
- The x86 and x86_64 DT_NEEDED sets and SONAME values were compared.
- No library was patched, stripped, optimized, or replaced.
- No device execution, JNI integration test, crash test, or performance benchmark was possible from the supplied split-only batch.

A real optimization requires the libraries' owning source/build configuration, reproducible builds, tests on both target ABIs, and a compatible APK signing pipeline.
