package com.rafgittools.terminal

import kotlinx.coroutines.test.runTest
import org.eclipse.jgit.api.Git
import org.junit.Assert.*
import org.junit.Test
import java.io.File
import java.nio.file.Files

class HostedGitCommandTest {
    @Test fun actualRepositoryCommandsWithoutExternalGit() = runTest {
        val root = Files.createTempDirectory("rafgit-hosted-fixture").toFile()
        try {
            Git.init().setDirectory(root).call().use { git ->
                File(root, "sample.txt").writeText("hello fixture\n")
                git.add().addFilepattern("sample.txt").call()
                git.commit().setMessage("initial fixture").setAuthor("Fixture", "fixture@example.invalid").call()
            }
            suspend fun cmd(command: String) = TerminalEmulator.executeCommand(command, root)
            assertEquals(0, cmd("git status").exitCode)
            assertTrue(cmd("git branch").output.contains("* "))
            assertTrue(cmd("git log --oneline -10").output.contains("initial fixture"))
            assertEquals(40, cmd("git rev-parse HEAD").output.trim().length)
            assertTrue(cmd("git ls-files").output.contains("sample.txt"))
            assertTrue(cmd("git grep hello").output.contains("hello fixture"))
            assertTrue(cmd("git show HEAD:sample.txt").output.contains("hello fixture"))
            assertTrue(cmd("git blame sample.txt").output.contains("hello fixture"))
            File(root, "sample.txt").appendText("second\n")
            assertTrue(cmd("git diff").output.contains("+second"))
            assertNotEquals(0, cmd("git branch -D main").exitCode)
        } finally {
            root.deleteRecursively()
        }
    }
}
