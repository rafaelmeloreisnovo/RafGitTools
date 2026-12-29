package com.rafgittools.terminal

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.runInterruptible
import java.io.Reader
import java.util.concurrent.atomic.AtomicReference
import com.rafgittools.platform.ProcessWaitCompat
import java.io.File
import java.util.concurrent.TimeUnit

/**
 * Bounded command executor for local diagnostic and read-only Git operations.
 *
 * This is deliberately not presented as a PTY/VT100 terminal. It executes a
 * small, validated command vocabulary without invoking a shell. Interactive
 * programs, pipelines, redirects, command substitution and terminal escape
 * processing are out of scope.
 */
object TerminalEmulator {

    private val SUPPORTED_COMMANDS = setOf(
        "git", "ls", "cat", "head", "tail", "pwd", "echo", "grep", "find",
        "wc", "sort", "uniq", "diff", "stat", "file", "which", "date", "whoami"
    )

    private val READ_ONLY_GIT_SUBCOMMANDS = setOf(
        "status", "log", "diff", "show", "rev-parse", "ls-files", "grep", "blame", "branch"
    )

    private val FORBIDDEN_FIND_ARGUMENTS = setOf(
        "-exec", "-execdir", "-ok", "-okdir", "-delete", "-fls", "-fprint", "-fprint0", "-fprintf"
    )

    data class CommandResult(
        val output: String,
        val exitCode: Int,
        val timedOut: Boolean,
        val error: String? = null,
        val truncated: Boolean = false
    )

    /**
     * Execute a validated command and return its merged stdout/stderr.
     *
     * The output stream is drained concurrently with process execution. This
     * prevents the child process from blocking when the OS pipe buffer fills.
     */
    suspend fun executeCommand(
        command: String,
        workingDir: File? = null,
        timeoutMs: Long = 15_000L
    ): CommandResult = runInterruptible(Dispatchers.IO) {
        var child: Process? = null
        var readerThread: Thread? = null
        try {
            require(timeoutMs in 1L..300_000L) { "timeoutMs must be between 1 and 300000" }
            if (workingDir != null) {
                require(workingDir.isDirectory) { "Working directory is not a directory" }
            }
            val tokens = parseCommand(command)
            if (tokens.first().equals("git", ignoreCase = true)) {
                return@runInterruptible HostedGitCommand.execute(tokens.drop(1),
                    requireNotNull(workingDir) { "Open a repository first" }, timeoutMs)
            }
            val process = ProcessBuilder(tokens)
                .redirectErrorStream(true)
                .apply { if (workingDir != null) directory(workingDir.canonicalFile) }
                .start()
            child = process
            process.outputStream.close()
            val output = BoundedOutput()
            val readerFailure = AtomicReference<Exception?>()
            val reader = Thread({
                try {
                    process.inputStream.reader(Charsets.UTF_8).use { output.drain(it) }
                } catch (e: Exception) {
                    readerFailure.set(e)
                }
            }, "rafgittools-command-output").apply { isDaemon = true }
            readerThread = reader
            reader.start()
            val finished = ProcessWaitCompat.waitFor(process, timeoutMs, TimeUnit.MILLISECONDS)
            if (!finished) {
                ProcessWaitCompat.terminate(process)
                runCatching { process.inputStream.close() }
            }
            reader.join(1_000L)
            val error = when {
                !finished -> "Command timed out after ${timeoutMs}ms"
                reader.isAlive -> "Command output did not finish"
                readerFailure.get() != null -> "Command output could not be read"
                else -> null
            }
            val snapshot = output.snapshot()
            CommandResult(snapshot.first, if (finished) process.exitValue() else -1,
                !finished, error, snapshot.second)
        } catch (e: CancellationException) {
            throw e
        } catch (e: InterruptedException) {
            throw e
        } catch (e: IllegalArgumentException) {
            CommandResult("", -1, false, e.message ?: "Invalid command")
        } catch (e: Exception) {
            CommandResult("", -1, false, "Error executing command: ${e.message}")
        } finally {
            child?.let { process ->
                runCatching { ProcessWaitCompat.terminate(process) }
                runCatching { process.inputStream.close() }
                runCatching { process.outputStream.close() }
                runCatching { process.errorStream.close() }
            }
            readerThread?.let { if (it.isAlive) it.interrupt() }
        }
    }

    /** Drain in bounded chunks even if a single line is larger than the budget. */
    internal class BoundedOutput(private val limit: Int = 65_536) {
        init { require(limit > 0) }
        private val text = StringBuilder(minOf(limit, 4096))
        private var truncated = false

        fun drain(reader: Reader) {
            val buffer = CharArray(4096)
            while (true) {
                val count = reader.read(buffer)
                if (count < 0) break
                if (count == 0) continue
                synchronized(this) {
                    val accepted = minOf(count, limit - text.length)
                    if (accepted > 0) text.append(buffer, 0, accepted)
                    if (accepted < count) truncated = true
                }
            }
        }

        @Synchronized
        fun snapshot(): Pair<String, Boolean> = text.toString() to truncated
    }

    /** Visible to unit tests; it never invokes a shell. */
    internal fun parseCommand(input: String): List<String> {
        require(input.length <= 8192) { "Command exceeds input limit" }
        require(input.indexOf('\u0000') < 0) { "NUL byte is not allowed" }
        require(!input.contains('\n') && !input.contains('\r')) { "Multiple commands are not allowed" }

        val tokens = mutableListOf<String>()
        val current = StringBuilder()
        var inSingleQuote = false
        var inDoubleQuote = false
        var escaped = false

        for (char in input.trim()) {
            when {
                escaped -> {
                    current.append(char)
                    escaped = false
                }
                char == '\\' && !inSingleQuote -> escaped = true
                char == '\'' && !inDoubleQuote -> inSingleQuote = !inSingleQuote
                char == '"' && !inSingleQuote -> inDoubleQuote = !inDoubleQuote
                char.isWhitespace() && !inSingleQuote && !inDoubleQuote -> {
                    if (current.isNotEmpty()) {
                        tokens.add(current.toString())
                        current.clear()
                    }
                }
                else -> current.append(char)
            }
        }

        require(!escaped) { "Command ends with an incomplete escape" }
        require(!inSingleQuote && !inDoubleQuote) { "Command contains an unclosed quote" }
        if (current.isNotEmpty()) tokens.add(current.toString())
        require(tokens.isNotEmpty()) { "No command provided" }

        val base = tokens.first().lowercase()
        require(base in SUPPORTED_COMMANDS) { "Command '$base' not allowed" }

        if (base == "git") {
            require(tokens.size >= 2) { "A read-only git subcommand is required" }
            require(tokens.drop(1).none { it == "-c" || it.startsWith("--config-env") || it.startsWith("--exec-path") }) {
                "Git runtime configuration overrides are not allowed"
            }
            val subcommand = tokens[1].lowercase()
            require(subcommand in READ_ONLY_GIT_SUBCOMMANDS) {
                "Git subcommand '$subcommand' is not allowed in the bounded executor"
            }
        }

        if (base == "git" && tokens[1].equals("branch", ignoreCase = true)) {
            require(tokens.drop(2).all { it == "--list" }) { "Only read-only branch listing is allowed" }
        }
        if (base == "sort") {
            require(tokens.drop(1).none { it == "-o" || it.startsWith("-o") || it.startsWith("--output") ||
                (it.startsWith("-") && !it.startsWith("--") && 'o' in it.drop(1)) }) {
                "sort output files are not allowed"
            }
        }
        if (base == "find") {
            require(tokens.drop(1).none { it.lowercase() in FORBIDDEN_FIND_ARGUMENTS }) {
                "find actions that execute or modify files are not allowed"
            }
        }

        return tokens
    }
}
