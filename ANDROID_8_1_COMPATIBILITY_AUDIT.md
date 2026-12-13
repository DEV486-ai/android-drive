# Android 8.1 (API 27) Compatibility Audit

## Baseline
- Upstream Proton Drive tag: 2.28.0
- Baseline branch: android-8-1-proton-2.28.0-base
- Android configuration: compileSdk 35, minSdk 26, targetSdk 35
- Gradle wrapper: 8.9
- Android Gradle Plugin: 8.7.3
- Kotlin: 2.0.21

## What this establishes
The declared minimum SDK (26) is lower than API 27, so the baseline does not reject Android 8.1 at install time solely because of minSdk. This is not proof that the app builds or runs correctly on API 27.

## Compatibility risks to verify
1. Resolve the complete dependency graph and inspect each AAR's minCompileSdk/minSdk metadata and transitive requirements.
2. Inspect Proton Core 34.0.0 and the included gopenpgp/core build for API 27 runtime calls and native ABI requirements.
3. Review manifest attributes/permissions introduced after API 27, including memtagMode, FOREGROUND_SERVICE_DATA_SYNC, and foregroundServiceType. Confirm old-platform parsing and runtime behavior rather than assuming compatibility.
4. Search application and library code for unguarded platform APIs introduced after API 27.
5. Build a debug APK in a controlled CI/local environment, inspect the merged manifest and APK minSdk, then install and test on an API 27 device.

## Current status
- Source baseline branch created from upstream tag 2.28.0.
- No application source changes made yet.
- No GitHub Actions workflow triggered.
- No API 27 build or device runtime test completed.

## Acceptance checks
- APK installs on Android 8.1 / API 27.
- App launches without a crash.
- Proton account login and session persistence work.
- File listing, upload, download, and background transfer work.
- Notifications and foreground/background transfer behavior are verified on API 27.

Do not describe the app as Android 8.1 compatible until the acceptance checks above pass.
