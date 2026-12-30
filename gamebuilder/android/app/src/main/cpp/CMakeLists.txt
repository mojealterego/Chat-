# Chat+ — warstwa natywna JNI do llama.cpp (włączanie rdzenia).
#
# llama.cpp NIE jest kopiowane do tego repozytorium. To zależność
# przypięta commitem f7b4d5d (mojealterego/llama.cpp, master,
# licencja MIT — ggml authors; wpis w NOTICE w korzeniu repo).
# Kod źródłowy pobiera się osobno do katalogu wskazanego zmienną
# LLAMA_CPP_DIR (patrz ../NATIVE-LLAMA.md), dokładnie na tym commicie.
#
# Bez LLAMA_CPP_DIR buduje się uczciwy stub: te same symbole JNI,
# generate() zwraca błąd "brak llama.cpp" — APK działa na mocku,
# nic nie udaje prawdziwej inferencji.
cmake_minimum_required(VERSION 3.22.1)
project(chatplus_llama)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

# 16 KB page size: wyrównanie segmentów ELF >= 16384 B
# (wymóg Google Play; weryfikuje ci/check_16kb.py).
add_link_options("-Wl,-z,max-page-size=16384")

if(DEFINED LLAMA_CPP_DIR AND EXISTS "${LLAMA_CPP_DIR}/CMakeLists.txt")
    message(STATUS "Chat+: llama.cpp z ${LLAMA_CPP_DIR} (commit f7b4d5d)")
    set(LLAMA_BUILD_TESTS OFF CACHE BOOL "" FORCE)
    set(LLAMA_BUILD_EXAMPLES OFF CACHE BOOL "" FORCE)
    set(LLAMA_BUILD_SERVER OFF CACHE BOOL "" FORCE)
    set(BUILD_SHARED_LIBS OFF CACHE BOOL "" FORCE)
    add_subdirectory("${LLAMA_CPP_DIR}" llama-cpp-build)
    add_library(chatplus_llama SHARED chatplus_llama_jni.cpp)
    target_compile_definitions(chatplus_llama PRIVATE CHATPLUS_LLAMA_AVAILABLE=1)
    target_link_libraries(chatplus_llama PRIVATE llama log)
else()
    message(WARNING "Chat+: brak LLAMA_CPP_DIR — buduję stub JNI bez inferencji")
    add_library(chatplus_llama SHARED chatplus_llama_jni.cpp)
    target_link_libraries(chatplus_llama PRIVATE log)
endif()
