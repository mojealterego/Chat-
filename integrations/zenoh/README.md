# Zenoh — integration assessment for Chat+

## Source and license

User-supplied archive: `zenoh-main.zip`, SHA-256 `3d1b9e16d47b248b64e95ae621d5bf257477da89383ebf018b582f050191945b`. The source declares dual licensing `EPL-2.0 OR Apache-2.0`. Preserve the exact license choice, notices and third-party dependency obligations for any imported code.

The archive contains two symlinks. They were not followed during safe inspection:
- `ci/nostd-check/rust-toolchain.toml -> ../../rust-toolchain.toml`
- `zenoh/DEFAULT_CONFIG.json5 -> ../DEFAULT_CONFIG.json5`

## Android compatibility gate

The current Chat+ Android module has `minSdk 26`. The official Eclipse Zenoh Kotlin binding README documents Android `minSdk 30`. A direct dependency in the current app module is therefore not compatible without changing the product's minimum supported OS. Do not silently raise `minSdk`. Options for a later decision:
1. A separate Android flavor/module with `minSdk 30`.
2. A separately managed local service/process, only if IPC lifecycle and permissions are explicitly designed.
3. Keep Zenoh server-side and expose a narrower HTTPS/WebSocket provider adapter to older devices.

The official Kotlin binding uses JNI and obtains native libraries through the separate `zenoh-flat-jni` artifact. Native ABI, signing, release pinning and SBOM are part of the integration gate.

## Network and security defaults

The supplied `DEFAULT_CONFIG.json5` is a schema/reference example, not a secure production preset. Its documented default profile includes peer mode, multicast and gossip discovery, broad autoconnect behavior, a 10-second unicast open timeout and a large receive-message limit. The sample does not enable mutual TLS or ACL enforcement by default.

For mobile Chat+:
- use client mode and explicit pinned router endpoints;
- disable multicast/gossip discovery unless a separately approved LAN discovery feature requires it;
- do not bind public listeners from the mobile app;
- require TLS with trusted CA and peer identity; evaluate mTLS for service-to-service links;
- enable ACLs and tenant/topic-prefix isolation at the router;
- bound message size and application queues far below broad upstream examples;
- keep credentials out of configuration committed to the repository and out of logs;
- use an offline outbox, message IDs, TTL, bounded retries and backpressure;
- treat close errors and stale native handles as visible lifecycle failures.

## Upstream lifecycle issue

On 28 December 2026 the latest GitHub release endpoint reports `zenoh-kotlin 1.10.2`. The official binding documents Android minSdk 30. Upstream issue #2675 describes `session.close()` delay/timeouts with pending connections and packet loss; an Android report describes listeners/links surviving close timeout. PR #2897 was merged to upstream `main` on 29 October 2026 and adds abortable connect tasks plus a regression test, but the latest release remains 1.10.2, and the maintainer's November comment says the fix is not yet in that release. A separate test report for main is limited in scope; it is not proof of universal race-free shutdown.

References:
- https://github.com/eclipse-zenoh/zenoh-kotlin
- https://github.com/eclipse-zenoh/zenoh-kotlin/releases/tag/1.10.2
- https://github.com/eclipse-zenoh/zenoh/issues/2675
- https://github.com/eclipse-zenoh/zenoh/pull/2897

## Chat+ adapter decision

No Zenoh SDK dependency or runtime has been added. Chat+ now has a transport-neutral domain port under `android/app/src/main/.../domain/transport`; it defines bounded payloads, tenant identity, exact topic validation, TTL, duplicate receipts, explicit retryability and a close result. Tests use a deterministic fake and require no network.

Before a real adapter is allowed:
- pin a released SDK whose close-path fix is included;
- confirm minSdk strategy and native ABIs;
- implement TLS/auth/ACL and topic prefix mapping;
- test offline, reconnect, network change, stale close, close deadline, backpressure, duplicate delivery and tenant isolation;
- run Android instrumentation and actual device soak tests;
- verify all native artifacts by checksum and produce an SBOM.

No live Zenoh session, native Android binding or device test has been run in this review.
