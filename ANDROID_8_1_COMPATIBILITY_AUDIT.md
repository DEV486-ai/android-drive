# Android 8.1 (API 27) compatibility audit

## Status: investigation only — no compatibility claim

The current upstream configuration in `buildSrc/src/main/kotlin/Config.kt` sets:

- `compileSdk = 36`
- `minSdk = 29`
- `targetSdk = 36`

The current app therefore intentionally excludes Android 8.1 (API 27). Merely changing `minSdk` to 27 is not a valid port and can produce install-time, verifier, or runtime failures.

## Confirmed source-level findings

- The app build convention in `buildSrc/src/main/kotlin/DriveModule.kt` assigns `minSdk = Config.minSdk` to Android modules.
- The version catalog currently includes modern AndroidX/Compose, Proton Core, and Drive SDK dependencies. Their resolved AAR manifests and native libraries must be checked before lowering the minimum SDK.
- The source contains API-Q (API 29) guarded functionality, for example:
  - `drive/documentsprovider/data/.../Uri.kt`: `exportToMediaStoreDownloads` is annotated `@RequiresApi(Build.VERSION_CODES.Q)`.
  - `drive/base/data/.../CompressBitmap.kt`: branches on Android Q for WebP compression.
  - `drive/backup/data/.../ContextBucketRepository.kt`: branches on Android Q for `MediaStore.setRequireOriginal`.
  These examples show that some API-29 functionality is guarded, but they do not prove the entire app supports API 27.

## Required investigation before a real API-27 port

1. Resolve every production runtime dependency and inspect each AAR's `minSdkVersion` and manifest requirements.
2. Inspect the Proton Core and Drive Rust SDK native binaries for Android API requirements and ABI coverage.
3. Search all production source sets for unguarded API-28/29+ calls, newer permission/storage behavior, foreground-service restrictions, and notification behavior.
4. Create API-27-compatible alternatives or disable only features that cannot be safely backported.
5. Build and run automated tests on an API-27 emulator/device; verify login, key handling, upload, download, background sync, file picker, photo backup, and document provider.
6. Do not distribute the port unless security-sensitive flows and cryptographic operations pass review.

## Current conclusion

A safe Android 8.1 port is not yet established. Keep the existing `main` branch and working APK unchanged. This branch is an isolated audit workspace. No source configuration has been lowered and no API-27 APK is claimed to work.
