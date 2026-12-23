# Partia APK 002 — audyt per plik

## Wynik

- 10/10 plików przechodzi indywidualny audyt strukturalny: PASS.
- 0 WARN, 0 ERROR na poziomie plików.
- 8 splitów językowych: ko, ms, nl, pl, pt, ru, sv, th.
- 2 splity gęstości: ldpi, mdpi.
- Tożsamość każdego splitu: com.openai.chatgpt, versionCode 2632129, minSdk 32, hasCode=false.
- Wszystkie 10 mają ten sam 32-bajtowy stamp fingerprint: 3257d599a49d2c961a471ca9843f59d341a405884583fc087df4237b733bbd6d.
- Wszystkie zawierają strukturalnie spójny blok podpisu APK o rozmiarze 12 288 B. Nie jest to kryptograficzna weryfikacja certyfikatu.
- Zestaw pozostaje INCOMPLETE, ponieważ nie ma base.apk.

## Inwentarz plików

| Plik | Rozmiar | Split | ZIP entries | resources.arsc | Obrazy | SHA-256 |
|---|---:|---|---:|---:|---:|---|
| split_config.ko.apk | 835 794 B | config.ko | 3 | 819 356 B | 0 | 4c67b0bec0204054876f87e6bf3544a9ff40c16683eaa0a0af414313c99d7fd6 |
| split_config.ldpi.apk | 271 717 B | config.ldpi | 178 | 24 992 B | 162 | 8dd1f10cacad885601f49afb01be18d6ece453c0384b62c0966c0bf15daf2551 |
| split_config.mdpi.apk | 194 238 B | config.mdpi | 137 | 21 600 B | 126 | 22d9dc985d1316dfcf0d0be47af0bf37a99ea6feca8b79a8c398769b4cbb8519 |
| split_config.ms.apk | 790 738 B | config.ms | 3 | 774 552 B | 0 | 46b2932c03163ee8baf7366bf80de70c02235fd033c8a3b6a9a4303a351848f8 |
| split_config.nl.apk | 807 122 B | config.nl | 3 | 790 432 B | 0 | dfb20dfad16dd4ae57536dfb27880b596047b016ea759f7c1b40f3fc9cd7d2e3 |
| split_config.pl.apk | 835 794 B | config.pl | 3 | 821 848 B | 0 | 4b59e741d3702268cf983f2cb99863310d46f98bed3a46d65df0425165a15c8b |
| split_config.pt.apk | 1 368 274 B | config.pt | 3 | 1 352 980 B | 0 | 8d51c6aca6fb1b855b375ec2554401bbd0994ab1548e85c2c96893b4cddb144f |
| split_config.ru.apk | 1 102 034 B | config.ru | 3 | 1 086 232 B | 0 | 34423518a1842b2e23b8b6f7a73c1452cb26b39722b45ce89fec2be09218f7d6 |
| split_config.sv.apk | 790 738 B | config.sv | 3 | 775 440 B | 0 | 04f7f5e26f072455c315bdcee98e2d4577d32b046ac3011fefe748774b3d9e94 |
| split_config.th.apk | 1 229 010 B | config.th | 3 | 1 215 800 B | 0 | 017db113b5f48ad338108f086d49b0105c075aa5a1b15a09d8ac3b9e4aa5e9d7 |

## Analiza języków

Każdy z ośmiu splitów locale zawiera trzy wpisy: manifest, resources.arsc i stamp-cert-sha256. Nie zawierają DEX, bibliotek natywnych ani obrazów. Tabele zasobów są zapisane bez kompresji ZIP (stored), co jest właściwe dla tabel zasobów Androida. Rozmiary wahają się od 774 552 B (ms) do 1 352 980 B (pt).

Nie da się ocenić jakości lub kompletności tłumaczeń bez odpowiadającego base.apk i źródłowego katalogu kluczy. Poprawna struktura nie dowodzi poprawności językowej.

## Analiza DPI

- ldpi: 162 rastry (73 PNG, 89 WebP), wszystkie poprawnie dekodowane.
- mdpi: 126 rastrów (37 PNG, 89 WebP), wszystkie poprawnie dekodowane.
- Występują kwalifikatory fallback, anydpi, RTL oraz wersjonowane. Nie usuwam ich z podpisanych plików.
- W obu splitach jest jedna grupa dwóch identycznych payloadów WebP pod odrębnymi nazwami zasobów:
  - chatgpt_health_connect_permissions_health_connect.webp
  - chatgpt_health_health_connect.webp

To aliasowanie danych obrazu. Oba wpisy pozostają w oryginalnym APK; w niezależnych zasobach Chat+ można później współdzielić jeden zasób w kodzie źródłowym, jeśli semantyka UI będzie zgodna.

## Wnioski

Oryginalne binaria nie zostały zmodyfikowane. To skompilowane zasoby innej aplikacji, a nie źródła Chat+. Rebranding wykonuję w niezależnych zasobach i module Android Chat+ o identyfikatorze io.github.mojealterego.chatplus.

Brak base.apk uniemożliwia połączenie splitów i instalację. Nie otrzymano jeszcze ARM64 ani ARMv7; status opisuje wyłącznie dostarczone pliki.
