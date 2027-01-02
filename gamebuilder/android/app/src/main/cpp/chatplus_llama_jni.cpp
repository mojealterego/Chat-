// Chat+ — własny klej JNI do llama.cpp (kod własny, MIT projektu).
//
// Kontrakt zgodny z chatcore/contracts.py (ModelEngine) i warstwą
// Kotlin ModelEngine.kt:
//   nativeLoad(modelPath)        -> 0 ok, <0 błąd (fail-closed)
//   nativeGenerate(prompt, max)  -> tekst albo null przy błędzie
//   nativeStatus()               -> "llama.cpp f7b4d5d: ..." / "stub: ..."
//   nativeFree()
//
// llama.cpp (MIT, ggml authors, commit f7b4d5d) jest zależnością
// zewnętrzną z LLAMA_CPP_DIR — jego kod nie jest kopiowany do repo.
// Bez niego kompiluje się stub zwracający błąd, nigdy fałszywą
// odpowiedź modelu.
#include <jni.h>
#include <string>
#include <vector>
#include <atomic>

#ifdef CHATPLUS_LLAMA_AVAILABLE
#include "llama.h"

namespace {
llama_model* g_model = nullptr;
llama_context* g_ctx = nullptr;
std::atomic<bool> g_cancel_requested{false};
}  // namespace
#endif

extern "C" {

JNIEXPORT jint JNICALL
Java_pl_mojealterego_chatplus_gamebuilder_LlamaCppModelEngine_nativeLoad(
        JNIEnv* env, jobject /*thiz*/, jstring model_path) {
#ifdef CHATPLUS_LLAMA_AVAILABLE
    if (g_model != nullptr) return 0;
    g_cancel_requested.store(false);
    const char* path = env->GetStringUTFChars(model_path, nullptr);
    if (path == nullptr) return -1;
    llama_backend_init();
    llama_model_params mparams = llama_model_default_params();
    mparams.use_mmap = true;  // GGUF mmap, wyrównanie pod 16 KB
    g_model = llama_model_load_from_file(path, mparams);
    env->ReleaseStringUTFChars(model_path, path);
    if (g_model == nullptr) return -2;
    llama_context_params cparams = llama_context_default_params();
    cparams.n_ctx = 4096;
    cparams.n_threads = 4;
    g_ctx = llama_init_from_model(g_model, cparams);
    if (g_ctx == nullptr) {
        llama_model_free(g_model);
        g_model = nullptr;
        return -3;
    }
    return 0;
#else
    (void) env; (void) model_path;
    return -100;  // stub: brak llama.cpp w buildzie
#endif
}

JNIEXPORT jstring JNICALL
Java_pl_mojealterego_chatplus_gamebuilder_LlamaCppModelEngine_nativeGenerate(
        JNIEnv* env, jobject /*thiz*/, jstring prompt, jint max_tokens) {
#ifdef CHATPLUS_LLAMA_AVAILABLE
    if (g_model == nullptr || g_ctx == nullptr) return nullptr;
    const char* text = env->GetStringUTFChars(prompt, nullptr);
    if (text == nullptr) return nullptr;
    std::string prompt_str(text);
    env->ReleaseStringUTFChars(prompt, text);

    const llama_vocab* vocab = llama_model_get_vocab(g_model);
    const int n_prompt = -llama_tokenize(
            vocab, prompt_str.c_str(), (int32_t) prompt_str.size(),
            nullptr, 0, true, true);
    if (n_prompt <= 0) return nullptr;
    std::vector<llama_token> tokens(n_prompt);
    if (llama_tokenize(vocab, prompt_str.c_str(),
                       (int32_t) prompt_str.size(), tokens.data(),
                       n_prompt, true, true) < 0) {
        return nullptr;
    }

    llama_batch batch = llama_batch_get_one(tokens.data(), tokens.size());
    llama_sampler* sampler = llama_sampler_chain_init(
            llama_sampler_chain_default_params());
    llama_sampler_chain_add(sampler, llama_sampler_init_temp(0.7f));
    llama_sampler_chain_add(sampler, llama_sampler_init_dist(42));

    std::string out;
    int generated = 0;
    while (generated < max_tokens) {
        if (g_cancel_requested.load()) break;
        if (llama_decode(g_ctx, batch) != 0) break;
        llama_token id = llama_sampler_sample(sampler, g_ctx, -1);
        if (llama_vocab_is_eog(vocab, id)) break;
        char piece[256];
        int n = llama_token_to_piece(vocab, id, piece, sizeof(piece), 0, true);
        if (n > 0) out.append(piece, n);
        batch = llama_batch_get_one(&id, 1);
        ++generated;
    }
    llama_sampler_free(sampler);
    llama_memory_clear(llama_get_memory(g_ctx), true);
    return env->NewStringUTF(out.c_str());
#else
    (void) prompt; (void) max_tokens;
    return nullptr;  // stub: Kotlin raportuje brak silnika, mock przejmuje
#endif
}

JNIEXPORT void JNICALL
Java_pl_mojealterego_chatplus_gamebuilder_LlamaCppModelEngine_nativeCancel(
        JNIEnv* /*env*/, jobject /*thiz*/) {
#ifdef CHATPLUS_LLAMA_AVAILABLE
    g_cancel_requested.store(true);
#endif
}

JNIEXPORT jstring JNICALL
Java_pl_mojealterego_chatplus_gamebuilder_LlamaCppModelEngine_nativeStatus(
        JNIEnv* env, jobject /*thiz*/) {
#ifdef CHATPLUS_LLAMA_AVAILABLE
    g_cancel_requested.store(true);
    return env->NewStringUTF(g_model != nullptr
            ? "llama.cpp f7b4d5d: model zaladowany (GGUF mmap)"
            : "llama.cpp f7b4d5d: brak modelu (intake wag GGUF)");
#else
    return env->NewStringUTF(
            "stub JNI: llama.cpp nie dolaczony do buildu "
            "(LLAMA_CPP_DIR, commit f7b4d5d) — czat dziala na mocku");
#endif
}

JNIEXPORT void JNICALL
Java_pl_mojealterego_chatplus_gamebuilder_LlamaCppModelEngine_nativeFree(
        JNIEnv* /*env*/, jobject /*thiz*/) {
#ifdef CHATPLUS_LLAMA_AVAILABLE
    if (g_ctx != nullptr) { llama_free(g_ctx); g_ctx = nullptr; }
    if (g_model != nullptr) { llama_model_free(g_model); g_model = nullptr; }
#endif
}

}  // extern "C"
