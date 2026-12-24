package com.rafgittools.terminal

import org.eclipse.jgit.api.Git
import org.eclipse.jgit.lib.Constants
import org.eclipse.jgit.lib.FileMode
import org.eclipse.jgit.lib.Repository
import org.eclipse.jgit.revwalk.RevWalk
import org.eclipse.jgit.treewalk.TreeWalk
import org.eclipse.jgit.treewalk.FileTreeIterator
import org.eclipse.jgit.dircache.DirCacheIterator
import org.eclipse.jgit.diff.DiffFormatter
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.OutputStream

/** Bounded, read-only Android Git adapter. No subprocess, shell or external Git installation. */
internal object HostedGitCommand {
    private const val MAX_OUTPUT = 65_536
    private const val MAX_BLOB = 262_144
    private const val MAX_SCAN = 8_388_608L
    private const val MAX_ENTRIES = 10_000

    private class Budget(timeoutMs: Long) {
        private val start = System.nanoTime()
        private val nanos = timeoutMs * 1_000_000L
        fun check() {
            if (Thread.currentThread().isInterrupted) throw InterruptedException()
            if (System.nanoTime() - start >= nanos) throw Deadline()
        }
    }
    private class Deadline : RuntimeException()

    private class Capture : OutputStream() {
        private val bytes = ByteArrayOutputStream(4096)
        var truncated = false
            private set
        override fun write(value: Int) {
            if (bytes.size() < MAX_OUTPUT) bytes.write(value) else truncated = true
        }
        override fun write(b: ByteArray, off: Int, len: Int) {
            val n = minOf(len, MAX_OUTPUT - bytes.size())
            if (n > 0) bytes.write(b, off, n)
            if (n < len) truncated = true
        }
        fun line(text: String) {
            if (text.length > 4096) truncated = true
            write(text.take(4096).toByteArray(Charsets.UTF_8))
            write(10)
        }
        fun markPartial() { truncated = true }
        fun result(code: Int = 0, error: String? = null, timedOut: Boolean = false) =
            TerminalEmulator.CommandResult(bytes.toString("UTF-8"), code, timedOut, error, truncated)
    }

    fun execute(args: List<String>, root: File, timeoutMs: Long): TerminalEmulator.CommandResult {
        val out = Capture()
        val budget = Budget(timeoutMs)
        try {
            val command = args.firstOrNull()?.lowercase() ?: throw IllegalArgumentException("Missing Git command")
            val options = args.drop(1)
            Git.open(root.canonicalFile).use { git ->
                val repo = git.repository
                budget.check()
                when (command) {
                    "status" -> {
                        require(options.all { it == "--short" || it == "-s" }) { "Unsupported status option" }
                        val status = git.status().call()
                        if (options.isEmpty()) out.line("On branch " + repo.branch)
                        for ((prefix, paths) in listOf("A " to status.added, "M " to status.changed,
                            "D " to status.removed, " M" to status.modified, " D" to status.missing,
                            "??" to status.untracked, "UU" to status.conflicting)) {
                            for (path in paths) {
                                budget.check()
                                if (out.truncated) break
                                out.line("$prefix $path")
                            }
                        }
                        if (status.isClean && options.isEmpty()) out.line("Working tree clean")
                    }
                    "branch" -> {
                        require(options.all { it == "--list" }) { "Only branch listing is allowed" }
                        for (ref in git.branchList().call()) {
                            budget.check()
                            if (out.truncated) break
                            out.line((if (ref.name == repo.fullBranch) "* " else "  ") + Repository.shortenRefName(ref.name))
                        }
                    }
                    "log" -> {
                        var count = 20
                        var compact = false
                        for (option in options) when {
                            option == "--oneline" -> compact = true
                            option.matches(Regex("-[0-9]{1,3}")) -> count = option.drop(1).toInt()
                            else -> throw IllegalArgumentException("Unsupported log option")
                        }
                        require(count in 1..100) { "Log limit is 1..100" }
                        for (commit in git.log().setMaxCount(count).call()) {
                            budget.check()
                            if (out.truncated) break
                            out.line(if (compact) commit.name.take(12) + " " + commit.shortMessage
                                else commit.name + " " + commit.authorIdent.name + " " + commit.shortMessage)
                        }
                    }
                    "rev-parse" -> {
                        require(options.size == 1 && !options[0].startsWith("-")) { "Use git rev-parse REF" }
                        out.line(repo.resolve(options[0])?.name ?: throw IllegalArgumentException("Unknown ref"))
                    }
                    "ls-files" -> {
                        require(options.isEmpty()) { "Unsupported ls-files option" }
                        val index = repo.readDirCache()
                        for (i in 0 until minOf(index.entryCount, MAX_ENTRIES)) {
                            budget.check()
                            if (out.truncated) break
                            out.line(index.getEntry(i).pathString)
                        }
                        if (index.entryCount > MAX_ENTRIES) out.markPartial()
                    }
                    "diff" -> {
                        require(options.isEmpty()) { "Use git diff for unstaged changes" }
                        DiffFormatter(out).use { formatter ->
                            formatter.setRepository(repo)
                            formatter.setDetectRenames(false)
                            formatter.setBinaryFileThreshold(MAX_BLOB)
                            val entries = formatter.scan(DirCacheIterator(repo.readDirCache()), FileTreeIterator(repo))
                            for (entry in entries) {
                                budget.check()
                                if (out.truncated) break
                                formatter.format(entry)
                            }
                            formatter.flush()
                        }
                    }
                    "show" -> {
                        require(options.size == 1 && !options[0].startsWith("-")) { "Use git show REF or REF:PATH" }
                        val id = repo.resolve(options[0]) ?: throw IllegalArgumentException("Unknown object")
                        val loader = repo.open(id)
                        if (loader.type == Constants.OBJ_COMMIT) {
                            RevWalk(repo).use { walk ->
                                val commit = walk.parseCommit(id)
                                out.line("commit " + commit.name)
                                out.line("Author: " + commit.authorIdent.name)
                                out.line(commit.fullMessage)
                            }
                        } else if (loader.type == Constants.OBJ_BLOB) {
                            require(loader.size <= MAX_BLOB) { "Blob exceeds terminal preview limit" }
                            out.write(loader.getBytes(MAX_BLOB))
                        } else throw IllegalArgumentException("Unsupported object type")
                    }
                    "grep" -> {
                        require(options.size == 1 && options[0].isNotEmpty() && !options[0].startsWith("-")) {
                            "Use git grep LITERAL (searches tracked HEAD blobs)"
                        }
                        var read = 0L
                        var entries = 0
                        var matches = false
                        RevWalk(repo).use { walk ->
                            val head = repo.resolve(Constants.HEAD) ?: throw IllegalArgumentException("No HEAD")
                            TreeWalk(repo).use { tree ->
                                tree.addTree(walk.parseCommit(head).tree)
                                tree.isRecursive = true
                                while (tree.next()) {
                                    budget.check()
                                    if (++entries > MAX_ENTRIES || out.truncated) { out.markPartial(); break }
                                    if (tree.getFileMode(0).objectType != Constants.OBJ_BLOB ||
                                        tree.getFileMode(0) == FileMode.SYMLINK) continue
                                    val loader = repo.open(tree.getObjectId(0), Constants.OBJ_BLOB)
                                    if (loader.size > MAX_BLOB || read + loader.size > MAX_SCAN) { out.markPartial(); break }
                                    read += loader.size
                                    val bytes = loader.getBytes(MAX_BLOB)
                                    if (bytes.any { it == 0.toByte() }) continue
                                    String(bytes, Charsets.UTF_8).lineSequence().forEachIndexed { i, line ->
                                        budget.check()
                                        if (line.contains(options[0]) && !out.truncated) {
                                            matches = true
                                            out.line(tree.pathString + ":" + (i + 1) + ":" + line.take(4096))
                                        }
                                    }
                                }
                            }
                        }
                        if (!matches && !out.truncated) return out.result(1)
                    }
                    "blame" -> {
                        require(options.size == 1 && !options[0].startsWith("-")) { "Use git blame PATH" }
                        val path = options[0]
                        require(!path.startsWith("/") && path.split('/').none { it == ".." }) { "Invalid path" }
                        val id = repo.resolve("HEAD:" + path) ?: throw IllegalArgumentException("Unknown tracked file")
                        require(repo.open(id, Constants.OBJ_BLOB).size <= MAX_BLOB) { "Blob exceeds blame limit" }
                        val result = git.blame().setFilePath(path).setStartCommit(repo.resolve(Constants.HEAD)).call()
                            ?: throw IllegalArgumentException("Blame unavailable")
                        val contents = result.resultContents
                        for (i in 0 until contents.size()) {
                            budget.check()
                            if (out.truncated) break
                            out.line((result.getSourceCommit(i)?.name?.take(12) ?: "?") + " " + (i + 1) + " " + contents.getString(i))
                        }
                    }
                    else -> throw IllegalArgumentException("Unsupported read-only Git command")
                }
                budget.check()
            }
            return out.result()
        } catch (_: Deadline) {
            return out.result(-1, "Git operation exceeded time budget", true)
        }
    }
}
