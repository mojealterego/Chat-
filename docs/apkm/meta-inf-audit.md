# META-INF — audyt podpisu i manifestu

## Wynik

- `MANIFEST.MF`: 2 943 B; SHA-256 `0ab63a55c82087447e9f9d9b55cc2125a2ea788595df3d114d53e9af3dda0be0`.
- `APKMIRRO.SF`: 3 064 B; SHA-256 `92c184bb271582fef0250c44e42858b61f41ff384507682b5fd4fc51773ee994`.
- `APKMIRRO.RSA`: 1 597 B; SHA-256 `e69395ef85d72b842eb48439def2981c21d7c6597200c29c03dcf02df2a1e3b2`.
- 40/40 nazw wpisów w MANIFEST.MF i APKMIRRO.SF jest zgodnych.
- Digest całego manifestu i jego atrybutów głównych zgadza się z .SF.
- 40/40 digestów sekcji manifestu zgadza się z .SF.
- Podpis CMS/PKCS#7 nad APKMIRRO.SF: **PASS**.

## Certyfikat podpisującego

- Subject/Issuer: APKMirror.com (certyfikat samowystawiony).
- RSA 2048; podpis certyfikatu SHA256withRSA.
- Serial: `1449ABD5`.
- SHA-256 fingerprint: `7b1a6d25e5e8711a6e79283df10c648b47a420c4e5413c2c51351a8ca508de25`.
- Ważność deklarowana w certyfikacie: 2019-07-24 do 2119-06-30.

Weryfikacja CMS została wykonana względem osadzonego certyfikatu. Użycie OpenSSL `-noverify` oznacza, że nie potwierdzono zaufanego łańcucha certyfikacji. Certyfikat wskazuje APKMirror.com, **nie OpenAI**. Nie wolno przedstawiać tego podpisu jako oficjalnego podpisu wydawcy ChatGPT.

## 40 zadeklarowanych plików

Manifest zawiera 36 splitów konfiguracyjnych z indeksu oraz cztery dodatkowe wpisy:

- `base.apk`
- `icon.png`
- `info.json`
- `APKM_installer.url`

To ważna korekta statusu: META-INF dowodzi, że oryginalny zestaw deklarował `base.apk`, ale sam plik bazowy nie został dołączony do bieżącego uploadu. Dlatego `base_apk_received=false` i release gate pozostaje **INCOMPLETE**. Podobnie pozostałe 39 payloadów są wymienione w manifeście, lecz ich bajty nie zostały ponownie przesłane razem z tym folderem META-INF.

## Bezpieczeństwo i granice

- `MANIFEST.MF` i `.SF` używają SHA-1 do digestów wpisów. To historyczny mechanizm JAR; nie należy traktować go jako nowoczesnego, samodzielnego zabezpieczenia integralności.
- Podpis CMS nad plikiem .SF używa SHA-256 z RSA.
- Nie zmieniaj ręcznie tych trzech plików ani żadnego podpisanego payloadu APK. Każda zmiana unieważnia istniejący podpis/digesty.
- Nie należy przepisywać APK na Chat+ przez zmianę manifestu lub zasobów. Chat+ ma własny package ID, własne źródła i własny klucz podpisujący.

## Reprodukowalna walidacja

```bash
python3 tools/audit_apk_meta_inf.py \
  --manifest /path/to/META-INF/MANIFEST.MF \
  --sf /path/to/META-INF/APKMIRRO.SF \
  --rsa /path/to/META-INF/APKMIRRO.RSA
```

Po dostarczeniu pełnego katalogu APK dodaj `--files-dir /path/to/apk-set --require-files`, aby sprawdzić SHA-1 każdego payloadu względem MANIFEST.MF. Wymagany jest OpenSSL.
