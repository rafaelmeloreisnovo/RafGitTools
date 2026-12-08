package com.rafgittools.bridge

import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertThrows
import org.junit.Test

class AgentWorkspaceExportGateTest {
    @Test fun unicodeExactReadback() {
        val output = ByteArrayOutputStream()
        val text = "∆∅ Ω 空"
        AgentWorkspaceExportGate.writeAndVerify(text, { output }, { ByteArrayInputStream(output.toByteArray()) })
        assertArrayEquals(text.toByteArray(Charsets.UTF_8), output.toByteArray())
    }

    @Test fun rejectsOversizedAndEmptyBeforeWrite() {
        for (text in listOf("", "x".repeat(16385))) {
            assertThrows(IllegalArgumentException::class.java) {
                AgentWorkspaceExportGate.writeAndVerify(text, { error("must not write") }, { null })
            }
        }
    }

    @Test fun rejectsMissingOutput() {
        assertThrows(IllegalStateException::class.java) {
            AgentWorkspaceExportGate.writeAndVerify("a", { null }, { error("must not read") })
        }
    }

    @Test fun rejectsMissingReadback() {
        assertThrows(IllegalStateException::class.java) {
            AgentWorkspaceExportGate.writeAndVerify("a", { ByteArrayOutputStream() }, { null })
        }
    }

    @Test fun rejectsAlteredTruncatedAndTrailingBytes() {
        for (actual in listOf("b", "", "aa")) {
            assertThrows(IllegalStateException::class.java) {
                AgentWorkspaceExportGate.writeAndVerify("a", { ByteArrayOutputStream() }, { ByteArrayInputStream(actual.toByteArray()) })
            }
        }
    }
}
