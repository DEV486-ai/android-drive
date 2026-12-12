#!/usr/bin/env python3
"""Conservative inspection of resolved Android AAR/JAR runtime artifacts."""
import os
import re
import shutil
import subprocess
import sys
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("build/api27-audit/artifacts")
ANDROID_NS = "{http://schemas.android.com/apk/res/android}"
readelf = shutil.which("llvm-readelf") or shutil.which("readelf")

def run_readelf(args):
    if not readelf:
        return "readelf tool not found"
    try:
        p = subprocess.run([readelf] + args, text=True, capture_output=True, timeout=30)
        return p.stdout + p.stderr
    except Exception as exc:
        return f"readelf error: {exc}"

def safe_extract_text(zf, member):
    try:
        return zf.read(member).decode("utf-8")
    except Exception:
        return None

print("# Resolved Android runtime artifact inspection")
print()
print("> Diagnostic inventory only. It is not proof that the complete application runs on Android 8.1 / API 27.")
print()
print("## AAR manifest and metadata findings")
print()
if not ROOT.exists():
    print(f"Artifact directory not found: `{ROOT}`")
    sys.exit(0)

archives = sorted(list(ROOT.glob("*.aar")) + list(ROOT.glob("*.jar")))
if not archives:
    print("No AAR/JAR artifacts were exported.")
for archive in archives:
    if archive.suffix != ".aar":
        continue
    print(f"### `{archive.name}`")
    try:
        with zipfile.ZipFile(archive) as zf:
            names = zf.namelist()
            manifest = safe_extract_text(zf, "AndroidManifest.xml")
            if manifest is None:
                print("- AndroidManifest.xml: missing or binary/unreadable XML; needs aapt/manual inspection.")
            else:
                try:
                    root = ET.fromstring(manifest)
                    uses = root.find("uses-sdk")
                    if uses is None:
                        print("- Manifest uses-sdk: not declared (this does not prove API 27 compatibility).")
                    else:
                        min_sdk = uses.attrib.get(ANDROID_NS + "minSdkVersion", "not specified")
                        target_sdk = uses.attrib.get(ANDROID_NS + "targetSdkVersion", "not specified")
                        print(f"- Manifest minSdkVersion: **{min_sdk}**; targetSdkVersion: **{target_sdk}**")
                except ET.ParseError:
                    print("- AndroidManifest.xml: present but not plain parseable XML; needs binary XML decoding.")
            metadata = safe_extract_text(zf, "META-INF/com/android/build/gradle/aar-metadata.properties")
            if metadata:
                print("- AAR metadata:")
                for line in metadata.splitlines():
                    if line.strip() and not line.lstrip().startswith("#"):
                        print(f"  - `{line.strip()}`")
            else:
                print("- AAR metadata: not present.")
            so_files = [n for n in names if n.startswith("jni/") and n.endswith(".so")]
            if so_files:
                print("- Native libraries:")
                for member in so_files:
                    print(f"  - `{member}`")
            else:
                print("- Native libraries: none packaged in this AAR.")
    except zipfile.BadZipFile:
        print("- Invalid ZIP/AAR archive.")
    print()

print("## Native ELF inspection")
print()
native_count = 0
for archive in archives:
    if archive.suffix != ".aar":
        continue
    try:
        with zipfile.ZipFile(archive) as zf:
            for member in zf.namelist():
                if not (member.startswith("jni/") and member.endswith(".so")):
                    continue
                native_count += 1
                data = zf.read(member)
                temp = ROOT / (re.sub(r"[^A-Za-z0-9_.-]", "_", archive.stem + "__" + Path(member).name))
                temp.write_bytes(data)
                header = run_readelf(["-h", str(temp)])
                dynamic = run_readelf(["-d", str(temp)])
                symbols = run_readelf(["-Ws", str(temp)])
                machine = re.search(r"Machine:\s*(.+)", header)
                elf_class = re.search(r"Class:\s*(.+)", header)
                needed = re.findall(r"Shared library: \[(.*?)\]", dynamic)
                undefined = []
                for line in symbols.splitlines():
                    if " UND " in line:
                        name = line.split()[-1]
                        if name and name not in undefined:
                            undefined.append(name)
                print(f"### `{archive.name}` — `{member}`")
                print(f"- ELF class: {elf_class.group(1).strip() if elf_class else 'unknown'}")
                print(f"- Machine: {machine.group(1).strip() if machine else 'unknown'}")
                print(f"- Needed shared libraries: {', '.join(needed) if needed else 'none reported'}")
                print(f"- Imported undefined symbols (first 80): {', '.join(undefined[:80]) if undefined else 'none parsed'}")
                print("- API-level conclusion: **not determined by ELF symbol names alone**; compare imported symbols against Android API 27 NDK stubs and test on API 27.")
                print()
                temp.unlink(missing_ok=True)
    except zipfile.BadZipFile:
        continue
if native_count == 0:
    print("No native .so files were found in the exported AARs.")
print()
print("## Important interpretation")
print("- AAR `minCompileSdk` is a compile-time requirement, not the Android runtime minimum.")
print("- AAR manifest `uses-sdk` values are reported when the manifest is plain XML; binary manifests are explicitly marked for follow-up.")
print("- A missing AAR `uses-sdk` declaration does not prove that its bytecode or native code works on API 27.")
print("- The resolved dependency graph, Lint NewApi findings, APK merged manifest, and real API-27 runtime tests must all be reviewed before lowering the app minSdk.")
