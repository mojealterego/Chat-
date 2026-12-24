# META-INF — audyt podpisu i rzeczywistych payloadów

## Wynik końcowy

W tej kontroli wykorzystano rzeczywiste pliki META-INF oraz rzeczywiste pliki z dostarczonego folderu APKM, a nie same metadane:

- `MANIFEST.MF`: 2 943 B; SHA-256 `0ab63a55c82087447e9f9d9b55cc2125a2ea788595df3d114d53e9af3dda0be0`.
- `APKMIRRO.SF`: 3 064 B; SHA-256 `92c184bb271582fef0250c44e42858b61f41ff384507682b5fd4fc51773ee994`.
- `APKMIRRO.RSA`: 1 597 B; SHA-256 `e69395ef85d72b842eb48439def2981c21d7c6597200c29c03dcf02df2a1e3b2`.
- 40/40 nazw wpisów w MANIFEST.MF i APKMIRRO.SF jest zgodnych.
- Digest całego manifestu oraz głównych atrybutów jest zgodny.
- 40/40 digestów poszczególnych sekcji manifestu jest zgodnych z .SF.
- Podpis CMS/PKCS#7 nad dokładnymi bajtami APKMIRRO.SF: **PASS**.
- Rzeczywiste payloady: **39/40 SHA-1 PASS**, **0 mismatch**, **1 brakujący plik**.
- SHA-256 zostało dodatkowo wyliczone dla wszystkich 39 otrzymanych payloadów.

Brakujący payload to wyłącznie `base.apk`. Jego deklarowany SHA-1 w podpisanym manifeście: `Y6kIoRZfGO388MA10LnLKOOJ9IY=`. Pozostałe 39 wpisów — w tym 36 splitów, `icon.png`, `info.json` i `APKM_installer.url` — odpowiada rzeczywistym bajtom.

## Certyfikat podpisującego

- Subject/Issuer: APKMirror.com (certyfikat samowystawiony).
- RSA 2048; podpis certyfikatu SHA256withRSA.
- Serial: `1449ABD5`.
- SHA-256 fingerprint: `7b1a6d25e5e8711a6e79283df10c648b47a420c4e5413c2c51351a8ca508de25`.
- Ważność deklarowana: 2019-07-24 do 2119-06-30.

Weryfikacja CMS została wykonana względem osadzonego certyfikatu. Użycie OpenSSL `-noverify` oznacza, że nie potwierdzono zaufanego łańcucha certyfikacji. Certyfikat wskazuje APKMirror.com, **nie OpenAI**. To podpis metadanych dystrybucyjnych APKMirror, a nie dowód tożsamości wydawcy oryginalnej aplikacji.

## Zakres manifestu — 40 payloadów

Manifest deklaruje:
- 36 splitów konfiguracyjnych APK,
- `base.apk`,
- `icon.png`,
- `info.json`,
- `APKM_installer.url`.

W folderze APKM znajdują się dodatkowo trzy pliki kontrolne META-INF: MANIFEST.MF, APKMIRRO.SF i APKMIRRO.RSA. Oczekiwany katalog ma 43 pliki łącznie; aktualny upload ma 42. Wszystkie 36 splitów przechodzi niezależny audyt strukturalny, a 39 dostępnych payloadów ma zgodne digesty.

Szczegółowe SHA-1 i SHA-256 wszystkich 40 pozycji: [package-audit-2632129.json](../../apkm/package-audit-2632129.json). Pełny raport: [APKM package audit](package-audit-2632129.md).

## Bezpieczeństwo i granice

- MANIFEST.MF i .SF używają SHA-1 do digestów wpisów. Jest to mechanizm zgodności z historycznym JAR; SHA-1 nie jest nowoczesnym samodzielnym mechanizmem ochrony integralności.
- Podpis CMS/PKCS#7 nad .SF przechodzi weryfikację kryptograficzną z użyciem wbudowanego certyfikatu.
- Nie wykonano walidacji zaufanego łańcucha certyfikacji ani potwierdzenia, że certyfikat należy do OpenAI.
- Nie zmieniaj tych trzech plików ani żadnego podpisanego payloadu APK. Każda zmiana unieważnia odpowiednie digesty lub podpis.
- Chat+ ma odrębny application ID, własne źródła i własny znak C+.

## Reprodukowalna walidacja

Audyt samych podpisanych metadanych:

```bash
python3 tools/audit_apk_meta_inf.py \
  --manifest /path/to/META-INF/MANIFEST.MF \
  --sf /path/to/META-INF/APKMIRRO.SF \
  --rsa /path/to/META-INF/APKMIRRO.RSA
```

Audyt payloadów z katalogu APKM:

```bash
python3 tools/audit_apk_meta_inf.py \
  --manifest /path/to/META-INF/MANIFEST.MF \
  --sf /path/to/META-INF/APKMIRRO.SF \
  --rsa /path/to/META-INF/APKMIRRO.RSA \
  --files-dir /path/to/APKM
```

Po otrzymaniu również base.apk można dodać `--require-files`; wtedy narzędzie zakończy się powodzeniem wyłącznie po zweryfikowaniu wszystkich 40 payloadów. Wymagany jest OpenSSL.
