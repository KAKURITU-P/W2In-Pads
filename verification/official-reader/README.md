# Official W2IN PackageReader check

This directory keeps the JUnit harness used to read the signed VN/FX packages
with the **official** W2IN `PackageReader`, from the W2IN source at
`spec-v1.0` / `e1abd50` (W2IN 1.0). It verifies the manifest,
`integrity.files`, the Ed25519 signature, the signer ID, the public-key
fingerprint and the package SHA-256 against `SHA256SUMS.txt`.

The W2IN repository is used read-only. Build in a temporary copy so no build
output is written into the reference checkout.

## Steps

```powershell
# 1. Temporary copy at the pinned W2IN commit (the reference repo is not changed)
$tmp = "$env:TEMP\w2in-reader"
git clone https://github.com/KAKURITU-P/W2In $tmp
git -C $tmp checkout e1abd50

# 2. Keep only the pure-JVM runtime-core module
@'
pluginManagement {
    repositories { google(); mavenCentral(); gradlePluginPortal() }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories { google(); mavenCentral() }
}
rootProject.name = "W2IN"
include(":runtime-core")
'@ | Set-Content -Encoding utf8 "$tmp\settings.gradle.kts"

@'
plugins {
    id("org.jetbrains.kotlin.jvm") version "1.9.23" apply false
}
'@ | Set-Content -Encoding utf8 "$tmp\build.gradle.kts"

# 3. Copy the harness and run it
New-Item -ItemType Directory -Force "$tmp\runtime-core\src\test\kotlin\dev\w2in\core" | Out-Null
Copy-Item OfficialPackageAcceptanceTest.kt "$tmp\runtime-core\src\test\kotlin\dev\w2in\core\"
$env:W2IN_PADS_ROOT = "H:\AIcoder\W2In-Pads"
cd $tmp
.\gradlew.bat :runtime-core:test --tests "dev.w2in.core.OfficialPackageAcceptanceTest" --console=plain
```

Expected: `OfficialPackageAcceptanceTest > readsW2InPadsPackages PASSED` and
`BUILD SUCCESSFUL`. This was run for v1.0.1 on 2026-12-16 (and for v1.0.0 with
the beta.9 reader on 2026-12-15).

The harness is our own test code; W2IN `runtime-core` remains Copyright 2026
W2IN contributors and Apache-2.0 licensed.
