package com.rafgittools.terminal

import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFailsWith
import kotlin.test.assertTrue
import java.io.StringReader

class TerminalEmulatorTest {
    @Test
    fun `branch quick action is read only and sort cannot write`() {
        assertEquals(listOf("git", "branch"), TerminalEmulator.parseCommand("git branch"))
        assertFailsWith<IllegalArgumentException> { TerminalEmulator.parseCommand("git branch -D main") }
        assertFailsWith<IllegalArgumentException> { TerminalEmulator.parseCommand("sort -o out input") }
        assertFailsWith<IllegalArgumentException> { TerminalEmulator.parseCommand("find . -fprint0 out") }
    }

    @Test
    fun `bounded capture drains a giant line without storing it all`() {
        val reader = StringReader("x".repeat(200_000))
        val capture = TerminalEmulator.BoundedOutput(8192)
        capture.drain(reader)
        val (text, truncated) = capture.snapshot()
        assertEquals("x".repeat(8192), text)
        assertTrue(truncated)
        assertEquals(-1, reader.read())
    }

    @Test
    fun `exact boundary and empty output are not truncated`() {
        val capture = TerminalEmulator.BoundedOutput(4)
        capture.drain(StringReader("a\nbc"))
        assertEquals("a\nbc" to false, capture.snapshot())
        val empty = TerminalEmulator.BoundedOutput(4)
        empty.drain(StringReader(""))
        assertEquals("" to false, empty.snapshot())
    }


    @Test
    fun `parses quoted arguments without invoking a shell`() {
        assertEquals(
            listOf("grep", "hello world", "file.txt"),
            TerminalEmulator.parseCommand("grep 'hello world' file.txt")
        )
    }

    @Test
    fun `rejects unclosed quote`() {
        assertFailsWith<IllegalArgumentException> {
            TerminalEmulator.parseCommand("grep 'unfinished")
        }
    }

    @Test
    fun `rejects writable git subcommand`() {
        assertFailsWith<IllegalArgumentException> {
            TerminalEmulator.parseCommand("git push origin main")
        }
    }

    @Test
    fun `rejects find exec action`() {
        assertFailsWith<IllegalArgumentException> {
            TerminalEmulator.parseCommand("find . -exec cat {} ;")
        }
    }

    @Test
    fun `allows bounded read only git status`() {
        assertEquals(
            listOf("git", "status", "--short"),
            TerminalEmulator.parseCommand("git status --short")
        )
    }
}
