# Batch 003 — preserved source archive index

This folder records the third source-archive intake for Chat+. It is intentionally an index, not a claim that the binary ZIP payloads have been uploaded.

## Unique archives

| Original archive | Files | Expanded bytes | SHA-256 | Intake decision |
|---|---:|---:|---|---|
| `OnlineSimBot-main.zip` | 7 | 22,956 | `c740816815751c764a6ad0e72cdebceedf37b7981a1ded58fd7eb9607215203c` | QUARANTINED — public shared SMS inbox and credential-shaped token file |
| `VirtualPhoneNumber-main.zip` | 2 | 12,408 | `d88db44f5be66a23d8e6c16c663c95a5af53e995ea1a642f1cfbbb8814b397e2` | REVIEWED_NO_CHANGE — links only |
| `High-Delivery-Non-VoIP-Numbers-for-Telegram-WhatsApp-Google-OTP-main.zip` | 2 | 8,148 | `f127d1d38117e069c3765bce03e3dc70988e412a0177232ddd05b1573f7e6b82` | QUARANTINED — unlicensed OTP-number promotion |
| `skypeopensource2-master.zip` | 1,573 | 126,697,703 | `0531aed2cd1cf540b35fcd79b3c15ad88c023ef8b3c571ee720c3c40374ab627` | QUARANTINED — reverse-engineered legacy Skype client, no license, EXE/DLL |
| `Skype-Clone-master.zip` | 127 | 74,028,003 | `4d55d93f266f1cb21f3041527a666ad016f4ae15d4f103f70e827ad7e280c3c2` | REVIEWED_NO_CHANGE — MIT Flutter sample; use as UX reference only |
| `skype-docs-main.zip` | 2,861 | 47,028,491 | `eab11bc9bf1d9e7824bfae4c24d98775c4f1f1ae35c5e3de807e02f7e17c6593` | PRESERVED — CC BY 4.0 documentation, MIT code |
| `OfficeDocs-SkypeForBusiness-live.zip` | 640 | 12,086,416 | `d49c7d79428dd1d262c2ff1adb4e2175fc87071b8fd63a7c26ed565d88c79583` | PRESERVED — CC BY 4.0 documentation, MIT code |
| `Skype4Py-master.zip` | 88 | 768,307 | `eeb1203cde8c6d03339a7cfa6674d7e543d2d1f5b0029bba29ebd861993ef417` | REVIEWED_NO_CHANGE — Python 2.x/legacy desktop API |

## Exact duplicate re-uploads

| Uploaded archive | SHA-256 | Existing canonical record |
|---|---|---|
| `ion-intl-tel-input-master.zip` | `162dbbb137005190b104186f78db3155653f45af213c223984d8ecd592067aac` | Batch 002 |
| `dcache-master.zip` | `f37aa98914484a1640cd9f1fb16022d39201db570ab53650c14018468b621ab0` | Batch 002 |

No duplicate binary copies are created.

## Additional repository identified

`Skype-Clone-master.zip` contains a separate Flutter repository snapshot. Its README identifies the upstream as [Ronak99/Skype-Clone](https://github.com/Ronak99/Skype-Clone) and points to [Rohit19060/skype_clone](https://github.com/Rohit19060/skype_clone) as an updated fork. The archived source is not a Chat+ submodule. It is evaluated as a reference only; the product implementation remains in Chat+'s existing Jetpack Compose application.

## Binary upload status

The ZIP originals are still not stored as Git objects in this repository. This folder contains provenance documentation only. The current connected GitHub write interface cannot upload binary or Git LFS objects, and a local authenticated Git/LFS upload path is not available in this runtime. Do not mark the archive binaries as committed.

Before public upload:
- inspect/remove the token-shaped value from OnlineSimBot's `src/token.txt` in a distinct sanitized distribution copy, or keep the original private;
- do not reuse the upstream Firebase project config or embedded APKs from Skype Clone;
- keep unlicensed reverse-engineered source and OTP-automation material quarantined.

After upload through Git LFS or an authorized object store, verify SHA-256 against `../archive-manifest.json`.
