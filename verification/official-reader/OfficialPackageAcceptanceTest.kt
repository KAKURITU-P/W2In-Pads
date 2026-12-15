package dev.w2in.core

import java.io.File
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Read the signed W2In-Pads packages with the official W2IN PackageReader.
 *
 * Set W2IN_PADS_ROOT (or -Dw2inPadsRoot) to the W2In-Pads repository root.
 * This file is kept in verification/official-reader/ and is copied into a
 * temporary W2IN checkout; it is not part of W2IN or of the W2IN packages.
 */
class OfficialPackageAcceptanceTest {
    @Test
    fun readsW2InPadsPackages() {
        val root = File(
            System.getenv("W2IN_PADS_ROOT")
                ?: System.getProperty("w2inPadsRoot")
                ?: "."
        )
        val dist = File(root, "dist")
        val expected = mapOf(
            "VN.w2in" to "dev.w2in.vn",
            "FX.w2in" to "dev.w2in.fx",
        )
        val sums = File(dist, "SHA256SUMS.txt").readLines()
            .map { it.split(Regex("\\s+")) }
            .filter { it.size == 2 }
            .associate { it[1] to it[0] }
        for ((name, id) in expected) {
            val loaded = PackageReader.read(File(dist, name))
            assertEquals(name, id, loaded.manifest.id)
            assertEquals(name, "1.0.1", loaded.manifest.version)
            assertEquals(name, "0.1", loaded.manifest.specVersion)
            assertEquals(name, 1, loaded.manifest.protocol.min)
            assertEquals(name, 1, loaded.manifest.protocol.max)
            assertEquals(name, "assets/icon.png", loaded.manifest.icon)
            assertTrue(name, loaded.signature.present)
            assertTrue(name, loaded.signature.verified)
            assertEquals(name, "dev.w2in.pads", loaded.signature.keyId)
            assertEquals(
                name,
                "e03a55d8cc7471015acfecbfb3297ad490f6607a7058eca6081eca346aa2e82d",
                loaded.identity.signerKeySha256,
            )
            for (path in listOf("LICENSE", "NOTICE", "THIRD_PARTY_NOTICES.md", "content/license-data.js")) {
                assertTrue("$name: $path", loaded.files.containsKey(path))
            }
            assertEquals(name, sums[name], loaded.packageSha256)
            println(
                "$name: ${loaded.manifest.id} ${loaded.manifest.version} " +
                    "signer=${loaded.signature.keyId} fingerprint=${loaded.identity.signerKeySha256}"
            )
        }
    }
}
