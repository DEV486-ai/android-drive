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

## Follow-up source/build review (2026-12-13)

### Confirmed build configuration
- The baseline uses Gradle 8.9 and Android Gradle Plugin 8.7.3.
- The version catalog declares Kotlin 2.0.21, Proton Core 34.0.0, Compose 1.7.5, Room 2.6.1, WorkManager 2.10.0, AndroidX Core 1.12.0, and WebKit 1.14.0.
- The app depends on the local file `../../proton-libs/gopenpgp/gopenpgp.aar`.
- `settings.gradle.kts` calls `includeCoreBuild { includeBuild("gopenpgp") }`.

### Build blocker found
The repository tree for the 2.28.0 baseline does not contain either the `proton-libs/gopenpgp/gopenpgp.aar` file or the `gopenpgp` included-build directory. Therefore a clean checkout of this repository alone is not yet a self-contained build input. The missing Proton GopenPGP dependency/source must be obtained from its authorized upstream source or an official build setup before a meaningful Gradle build can be attempted. Do not replace it with an arbitrary AAR: it is part of the cryptographic implementation.

### API 27 code review sample
- The app-lock KeyStore helper guards `setUserAuthenticationParameters` behind `SDK_INT >= R`, which is appropriate for older Android versions.
- This is only a sample review, not a whole-repository API scan.
- The manifest still contains newer permission/attribute declarations. Their compatibility and merged-manifest behavior must be validated on API 27; no speculative manifest edits were made.

### Next required work
1. Resolve the exact GopenPGP source/AAR expected by the 2.28.0 build and document its provenance, version, ABI coverage, and API floor.
2. Obtain dependency metadata for the full release runtime graph, including Proton Core transitive dependencies.
3. Run a controlled build only after the missing build input is available.
4. Inspect the APK and perform API 27 device testing.

No application source or dependency versions were changed during this follow-up review. No CI workflow was triggered.

## GopenPGP upstream investigation (2026-12-13)

### Official upstream located
- The application references Proton's GopenPGP build via `includeCoreBuild { branch.set("main"); includeBuild("gopenpgp") }` and uses a local `../../proton-libs/gopenpgp/gopenpgp.aar` dependency.
- The official upstream repository is `ProtonMail/gopenpgp` (public GitHub repository).
- Its current README identifies the main branch as GopenPGP V3 and explicitly says V3 is not backward compatible with V2; V2 is maintained on the separate `v2` branch.

### Important compatibility decision
Do not copy the current GopenPGP main branch or a random prebuilt AAR into this app. The Android app source expects a specific Proton Core/GopenPGP API pairing, and a V3/V2 mismatch could break cryptographic operations or the build. The exact GopenPGP revision and Android AAR packaging expected by Proton Drive 2.28.0 have not yet been established from the checked-in repository. The app's build configuration refers to a local directory outside the repository, so this dependency is supplied by Proton's build environment/setup rather than being committed here.

### V2 Android packaging confirmed
- The official `ProtonMail/gopenpgp` `v2` branch README documents building the mobile library with Gomobile using `sh build.sh`.
- The branch's official `build.sh` sets the Android output extension to `.aar`, names the output `gopenpgp.aar`, and invokes `gomobile bind -tags mobile -target android -javapkg=com.proton.gopenpgp`.
- The script exports the V2 Go packages `crypto`, `armor`, `constants`, `models`, `subtle`, and `helper` into the Android binding.
- This confirms an official AAR production route exists. It does **not** establish which V2 commit or build-toolchain revision was used for Drive 2.28.0, nor prove that a newly built AAR is API/ABI compatible with that app.
- The currently observed V2 branch tip is a 2026 commit, much newer than the 2.28.0 baseline. It must not be treated as the historical dependency revision without further evidence.

### Status and next step
- Official upstream repository and V2 AAR build recipe identified.
- Exact historical V2 revision expected by Proton Core 34.0.0 / Drive 2.28.0 remains unverified.
- AAR ABI coverage, native minimum Android API, and generated Java API compatibility remain unverified.
- No AAR or Go source copied into the app repository.
- No dependency version changed; no app source changed; no workflow run.
- Next: inspect the Proton Core 34.0.0 source/build configuration and the Drive 2.28.0-era dependency history to pin the exact GopenPGP source revision and build environment.


## Proton Core / GopenPGP version pin (2026-12-13)

### Version mapping established from official Proton Core history
- The Drive 2.28.0 baseline declares Proton Core 34.0.0.
- Proton Core's 34.0.0 changelog (released 2025-07-10) explicitly records its GopenPGP update as `v2.9.0-proton`, with 16 KB page-size support.
- The corresponding Proton Core commit `4ded50460a8ea624339b9ecdd69d5d582cd73233` contains `gopenpgp/build-config.json`, which pins:
  - Go toolchain: 1.24.1
  - Go module: `github.com/ProtonMail/gopenpgp/v2@v2.9.0-proton`
  - Additional modules: `github.com/ProtonMail/go-srp@v0.0.7` and `github.com/ProtonMail/pm-key-transparency-go-client@v0.0.1`
  - Java package: `com.proton.gopenpgp`
  - Android minimum API in the build config: 21
  - Gomobile target: Android
- The official GopenPGP tag `v2.9.0-proton` resolves to commit `058c855df5125aaa1e53f42e8889da7d9f4af571`.
- The Proton Core build config lists the Android-bound packages: `crypto`, `armor`, `constants`, `models`, `subtle`, and `helper`.

### Interpretation and remaining verification
This establishes the intended GopenPGP **module version** for the Proton Core 34.0.0 dependency family and gives its official Android build configuration. The build-config API floor of 21 is encouraging for API 27, but it is not by itself proof that the complete generated AAR, native libraries, or the complete Drive dependency graph work on Android 8.1. The AAR itself is generated output and is not present in this source repository.
- Pinning the version is now evidence-based: use `v2.9.0-proton` as the candidate source, not the current V2 branch tip or V3 main.
- Still required: reproduce the official Go 1.24.1 / Gomobile build from the matching Proton Core configuration; inspect AAR manifest/metadata and native ABI contents; verify all required Go modules and generated Java symbols; then perform a full Gradle build and API 27 device tests.
- No binary AAR was committed, and no application dependency or source code was changed.


## Official prebuilt AAR located (2026-12-13)

A further check of the Proton Core source tree at commit `4ded50460a8ea624339b9ecdd69d5d582cd73233` found that the exact Android artifact is checked into that official Core revision:
- Artifact path: `gopenpgp/gopenpgp.aar`
- Size in Git tree: 22,570,695 bytes
- Git blob SHA-1: `0151f7b41b77acfcf3b1fec9d4ffff1a6e815b38`
- The same Core revision contains the matching `gopenpgp/build-config.json` pinning GopenPGP `v2.9.0-proton`, Go `1.24.1`, Java package `com.proton.gopenpgp`, Android target, and minimum Android API 21.
- The Core 34.0.0 changelog commit `ca73a9815cebe12072bac362f891af91e52eaa11` has this GopenPGP update commit as its parent, tying the artifact/configuration to the 34.0.0 release history.

### Safe retrieval added
Added `scripts/fetch-proton-gopenpgp.sh`. Run it from the android-drive repository root. It downloads the AAR from the immutable Proton Core commit URL, verifies the exact Git blob SHA with `git hash-object`, and places it at `../proton-libs/gopenpgp/gopenpgp.aar`, which matches the relative path referenced by `app/build.gradle.kts`. It refuses to install the file if the integrity check fails.

### Important limitations
- The script has been committed but has **not** been executed in this environment. Therefore the AAR has not yet been downloaded into this working copy or verified by a local run.
- The AAR's Git blob identity is verified against the official Git tree metadata, but its ZIP contents, embedded native ABIs, ELF minimum API, and exported Java symbols have not yet been inspected.
- This does not establish overall Android 8.1 compatibility. The full app dependency graph and runtime/device acceptance tests remain outstanding.
- No app source/dependency changes were made and no GitHub Actions workflow was triggered.


## GopenPGP packaging metadata cross-check (2026-12-13)

The pinned Proton Core 34.0.0 revision's `gopenpgp/build-config.json` and `gopenpgp/build.gradle` were re-read directly:
- Go module dependency remains `github.com/ProtonMail/gopenpgp/v2@v2.9.0-proton`.
- The separately generated Maven package version is `2.9.1`; do not confuse this packaging version with the Go module version.
- The Gradle included build publishes the local `gopenpgp.aar` as its default artifact.
- The build config still declares Android API 21 as the minimum target and Go 1.24.1.

### Current verification boundary
The exact AAR blob is identified in the official Git tree by SHA `0151f7b41b77acfcf3b1fec9d4ffff1a6e815b38` and size 22,570,695 bytes, but this session's GitHub text-fetch interface cannot retrieve binary bytes for ZIP/ELF inspection. The repository's integrity-checking download script is therefore the next practical retrieval route from a machine with `curl` and `git` installed. No claim is made yet about the AAR's ABI list or native ELF API floor.

The Drive settings file also confirms that the included GopenPGP build is configured from branch `main` via the Proton include-core-build Gradle plugin (version 1.3.0), while the app separately consumes the local AAR path. This means the build setup has two related inputs that must be kept consistent; the exact plugin checkout behavior and local included-build contents still need inspection before editing the build logic.