package com.rafgittools.terminal

import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import kotlinx.coroutines.runBlocking
import org.eclipse.jgit.api.Git
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File
import java.util.UUID

@RunWith(AndroidJUnit4::class)
class TerminalRuntimeInstrumentedTest {
    @Test fun gitRuntimeWorksInAndroidAppSandbox() = runBlocking {
        val context = InstrumentationRegistry.getInstrumentation().targetContext
        val root = File(context.cacheDir, "raf-terminal-test-" + UUID.randomUUID())
        assertTrue(root.mkdirs())
        try {
            Git.init().setDirectory(root).call().use { git ->
                File(root, "fixture.txt").writeText("android fixture\n")
                git.add().addFilepattern("fixture.txt").call()
                git.commit().setMessage("android commit").setAuthor("Fixture", "fixture@example.invalid").call()
            }
            assertEquals(0, TerminalEmulator.executeCommand("git status", root).exitCode)
            assertTrue(TerminalEmulator.executeCommand("git branch", root).output.contains("* "))
            assertTrue(TerminalEmulator.executeCommand("git log --oneline -10", root).output.contains("android commit"))
            assertTrue(TerminalEmulator.executeCommand("git show HEAD:fixture.txt", root).output.contains("android fixture"))
            assertNotEquals(0, TerminalEmulator.executeCommand("git push", root).exitCode)
        } finally {
            root.deleteRecursively()
        }
    }
}
