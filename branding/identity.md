# Chat+ — independent product identity

## Product identity

- Product: **Chat+**
- Android application ID: `io.github.mojealterego.chatplus`
- Tagline: **One workspace. More ways to think.**
- Category: provider-agnostic AI workspace.
- Visual signature: deep-navy canvas, mint communication mark, violet reasoning accent.

Chat+ is an independent product. The previously supplied `com.openai.chatgpt` APKs are third-party compiled artifacts used only for static compatibility and resource analysis. Their package identity, signatures, assets and binaries are not re-labelled as Chat+.

## Brand principles

1. Capability without theatre: disclose what each feature actually does.
2. User control: provider choice, memory controls, export and deletion must be explicit.
3. Continuity: drafts must survive process death and network loss through durable local storage.
4. Source transparency: distinguish retrieved facts, model synthesis and local data.
5. Composable intelligence: models, tools, memory, retrieval and agents are independent adapters.
6. Secure by default: least privilege, encrypted secrets, redacted logs and explicit network boundaries.

## Visual system

| Token | Value | Role |
|---|---|---|
| Night | `#0B1020` | Dark canvas and launcher background |
| Panel | `#111A2E` | Raised dark surfaces |
| Mint | `#65E6C6` | Primary interaction |
| Iris | `#9B8CFF` | Secondary reasoning accent |
| Paper | `#F7F9FC` | Light canvas |
| Ink | `#172033` | Light-mode text |
| Muted | `#778196` | Secondary text |
| Line | `#E4E9F0` | Separators |

The SVG master is `branding/chatplus-mark.svg`. Android vector and adaptive icon resources are in `android/app/src/main/res`.

## Product-quality target

“1000× better” is an ambition, not a measured statement. No comparative claim is publishable until Chat+ is benchmarked against a fixed baseline on identical devices, tasks, network conditions and provider/model settings.

Required comparison dimensions:
- task success, reproducibility and completion rate;
- factuality, source coverage and citation correctness;
- response latency p50/p95/p99;
- context retention and user-controlled memory;
- offline draft durability and conflict recovery;
- tokens, network traffic, CPU, memory, battery and frame time;
- privacy, permissions, secrets handling and security findings.

## Rebrand boundary

The Chat+ identity is applied to first-party source resources under the independent application ID. Third-party APK bytes are preserved and never modified to impersonate an independent Chat+ release.


## Updated launcher identity

The launcher is now an original open **C+ circuit ribbon**: cyan-to-blue-to-violet paths around a plus sign on deep icon navy. Android uses a native VectorDrawable foreground and a separate monochrome vector for themed icons. The canonical source is `branding/chatplus-mark.svg`.

The uploaded `icon.png` is the OpenAI mark and is retained only as a reference. It is not used as the Chat+ logo. The supplied `com.openai.chatgpt` APK splits remain third-party compiled artifacts; they are not re-labelled or modified to impersonate Chat+.
