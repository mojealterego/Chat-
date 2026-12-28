# Batch 007 — ocena ekosystemu

## Integralność i zakres

- 10 archiwów ZIP; CRC 10/10 PASS.
- 2 218 wpisów ZIP; 1 851 plików regularnych.
- 132 105 606 B archiwów; 131 683 336 B skompresowanych danych członków; 147 018 487 B po rozpakowaniu.
- SHA-256 wszystkich plików regularnych zapisano w osobnym inwentarzu.
- Preflight: 0 traversal, 0 ścieżek absolutnych, 0 symlinków, 0 szyfrowanych wpisów, 0 plików specjalnych, 0 kolizji NFC/casefold. Maksymalny współczynnik kompresji 18.89:1.
- Nie rozpakowano ani nie uruchomiono kodu.

## Rejestr archiwów

| Archiwum | Pliki | Rozmiar rozwinięty | Ocena |
|---|---:|---:|---|
| senacula-shapestudio-main.zip | 160 | 3,297,066 B | Apache-2.0; local image-to-3D desktop/web/CLI/MCP; third-party TripoSR MIT and Diffusers/DINO Apache; trademark restrictions |
| chat-ui-main.zip | 1199 | 12,090,410 B | Hugging Face Chat UI SvelteKit; private package; license file not found at inspected root; broad agent/MCP/Slack/Hub integrations |
| docs-main.zip | 285 | 18,450,282 B | Liquid AI official docs/notebooks; CC BY-SA 4.0 documentation; includes LFM inference/training examples and Modal GPU notebook runner |
| lnnrs-master.zip | 32 | 436,602 B | Rust LNN/LTC/CfC; Cargo declares MIT but root LICENSE is GPL-3.0; license conflict blocks integration |
| CfC-main.zip | 21 | 23,162,888 B | Closed-form continuous-time neural network reference; Apache-2.0; TensorFlow/PyTorch legacy research implementation |
| ncps-master.zip | 91 | 6,346,078 B | Neural Circuit Policies for PyTorch/TensorFlow; Apache-2.0; LTC/CfC structured wiring; includes legacy TF1 reproducibility code |
| nvidia-gpu-setup-quickstart-examples-main.zip | 8 | 8,325 B | MIT; GPU checks, PyTorch compute, vLLM inference and CUDA vector-add examples |
| serverless-gaming-agent-main.zip | 15 | 218,370 B | Spin/WASI HTTP gaming agent with Ollama-compatible LLM and dice/coin tools; ISC package manifest, no tests defined |
| kuberay-gpu-llm-quickstart-main.zip | 19 | 82,952,474 B | KubeRay/Kubernetes deployment of Qwen3-Coder-30B-A3B on Akamai GPU nodes; license not confirmed in selected root files |
| speculative-decoding-example-vllm-blackwell-main.zip | 21 | 55,992 B | MIT; Terraform/cloud-init vLLM baseline vs speculative decoding demo with Prometheus/Grafana/Streamlit |

## Wnioski architektoniczne

### 1. Senacula Shape Studio — lokalny MCP i pipeline 3D
Wartościowy kandydat dla lokalnych narzędzi agenta: desktop/web/CLI, MCP stdio, planowanie rekonstrukcji, kolejka zadań, jawna zgoda na pobranie modeli, hash-pinning i deklaracja pracy offline po instalacji. W README projekt sam rozdziela stan udowodniony testami fake engine od realnych wag/uruchomień; TRELLIS engine jest oznaczony jako niezintegrowany, a pełna rekonstrukcja TripoSR wymaga jeszcze raportu. Trzeba zachować NOTICE, trademark policy i licencje vendored TripoSR (MIT) oraz Diffusers/DINO (Apache-2.0). Kandydat do adaptera narzędzi multimedialnych, nie do rdzenia czatu.

### 2. Chat UI — wzorce UI i agent harness
Projekt SvelteKit/Hugging Face Chat UI, z OpenAI-compatible API, bazą MongoDB, MCP, ML Intern, Slack Socket Mode i rozbudowanym systemem evals. Warto analizować wybrane kontrakty UI, sesje, narzędzia, izolację zadań i eval harness. Nie kopiować całej aplikacji ani jej agentów w ciemno. Archiwum ma `private: true` w package.json; w przejrzanym root nie potwierdzono licencji pozwalającej na redystrybucję. Wymaga ustalenia praw do kodu i zgodności wersji zależności. Dokumentacja wskazuje używanie sekretów HF/Slack, persistent state i koszty inference — wymagane ścisłe scope'y, redakcja logów i separacja kont.

### 3. Liquid AI docs — wiedza i przykłady
Dokumentacja i notebooki Liquid AI; root LICENSE to CC BY-SA 4.0. Odpowiednie jako źródło wiedzy i referencji, z zachowaniem atrybucji i share-alike dla materiałów pochodnych. Notebooki nie są automatycznie gotowymi modułami produkcyjnymi. Zawierają przykłady inferencji/treningu LFM oraz runner testów notebooków na Modal GPU; runner wykonuje kod komórek i instaluje zależności, więc nie uruchamiać bez izolacji.

### 4. LNN / CfC / NCPS — modele ciągłoczasowe
- `lnnrs`: Rust LNN/LTC/CfC i ODE/BPTT; krytyczna sprzeczność: Cargo.toml deklaruje MIT, natomiast dołączony LICENSE to GPL-3.0. Kwarantanna licencyjna do wyjaśnienia u upstream; nie przyjmować za MIT.
- `CfC`: badawcza implementacja closed-form continuous-time neural networks w TensorFlow/PyTorch, Apache-2.0.
- `ncps`: Neural Circuit Policies, strukturalne wiring dla LTC/CfC w PyTorch/TensorFlow, Apache-2.0; zawiera legacy reproducibility code TensorFlow 1.x, słabo udokumentowany i odrębny od wypolerowanej biblioteki.
Wspólna ścieżka badawcza: adaptery sekwencyjne/ciągłoczasowe do eksperymentów z pamięcią i sygnałami temporalnymi. Nie zastępują LLM. Potrzebne porównania jakości, stabilności numerycznej, kosztu i eksportu.

### 5. GPU Blackwell i vLLM
- NVIDIA quickstart (MIT): proste testy dostępności GPU, obliczeń PyTorch, inferencji vLLM i kompilacji CUDA. Dobry wzorzec smoke-testów, ale nie pełny installer/benchmark.
- KubeRay quickstart: wdrożenie Qwen3-Coder-30B-A3B z KubeRay, RayService, Kubernetes, Istio/Gateway API i GPU Akamai. Przydatne jako referencja deploymentu; wymaga audytu manifestów, sekretów, uprawnień, kosztów i praw do kodu/modelu.
- Speculative decoding Blackwell (MIT): Terraform/cloud-init, dwa serwery vLLM (baseline i draft+target), Streamlit, Prometheus/Grafana. Warto adaptować metodologię porównawczą: TTFT, TPOT, E2E latency, throughput, acceptance rate, concurrency i koszt. To demo provisioningowe, nie dowód przyspieszenia na sprzęcie Chat+.

### 6. Serverless Gaming Agent
Mały Spin/WASI HTTP agent z Ollama-compatible endpoint i narzędziami rzutu kością/rzutu monetą. Zależności: AI SDK, Hono, Spin; package.json deklaruje ISC. Skrypt testowy jawnie zwraca błąd „no test specified”; brak testów nie pozwala uznać komponentu za gotowy. Może być wzorcem dla małego izolowanego endpointu gry po dodaniu walidacji wejścia, limitów, timeoutów, auth i testów.

## Decyzje i ryzyka

- **Kandydaci do selektywnego review:** Senacula Shape Studio, Chat UI, KubeRay, speculative decoding, NCPS/CfC.
- **Kwarantanna licencyjna:** LNNrs do czasu wyjaśnienia MIT vs GPL-3.0.
- **Materiały referencyjne:** Liquid AI docs (CC BY-SA 4.0), GPU quickstart.
- **Brak integracji:** żadnego kodu nie przeniesiono do aplikacji Chat+.
- Nie uznaję wydajności Blackwell ani jakości modeli za zweryfikowaną na sprzęcie użytkownika; ZIP-y nie dostarczają wyników pomiarów sprzętowych dla tego środowiska.

## Status per-file

SHA-256 1 851 plików jest fingerprintem tożsamości, a nie potwierdzeniem przeczytania, poprawienia lub przetestowania każdego z nich. Pełny review per-file pozostaje PENDING.

## Następne bramy

- [ ] Pełny przegląd per-file, priorytet: Chat UI, Senacula MCP, KubeRay i Terraform.
- [ ] Wyjaśnić sprzeczność licencji LNNrs (Cargo MIT vs LICENSE GPL-3.0).
- [ ] Sprawdzić prawa do Chat UI i KubeRay quickstart przed kopiowaniem.
- [ ] Audyt sekretów, uprawnień IAM/RBAC, sieci, kosztów i egress w manifestach cloud/Kubernetes.
- [ ] Dodać testy do serverless agent; obecny skrypt testowy kończy się błędem.
- [ ] Porównać LTC/CfC/NCP na deterministycznych zestawach temporalnych i benchmarkach.
- [ ] Benchmark vLLM baseline vs speculative z warmup, powtórzeniami, concurrency i przedziałami ufności.
- [ ] Integracja źródeł dopiero po sygnale „to już wszystko”.
