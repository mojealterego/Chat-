# Inference Runtime — punkty 2.3.1–2.3.10

Wdrożono domenowy kontrakt bez zależności od llama.cpp (`InferenceEngine`),
`FakeInferenceEngine`, CPU reference engine, router CPU/Vulkan, lifecycle JNI,
streaming tokenów, cancel/pause/resume/release, preflight RAM/KV cache, profile
modelu/urządzenia oraz benchmark TTFT/tokenów/s i percentyli.

Warstwa JNI nadal działa fail-closed: bez przypiętego źródła llama.cpp buduje
uczciwy stub, który nie generuje udawanej odpowiedzi. Dodano atomowe żądanie
anulowania w natywnym loopie i jawne `release()`. Vulkan jest opcjonalny; przy
braku backendu następuje bezpieczny fallback CPU.

Wyniki:

- testy inference: 9/9 `OK`;
- pełna regresja: 341 testów `OK`;
- benchmark CPU reference: `PASS-SIM`;
- temperatury, energia i RAM urządzenia są `UNMEASURED_HOST`, ponieważ wymagają
  Android HIL; nie są podstawiane wartości fikcyjne.
