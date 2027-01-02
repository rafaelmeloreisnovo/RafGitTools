package com.rafgittools.data.drive

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test

class GoogleDriveCloudRepositoryTest {
    @Test fun safeFailureCodesPreserveDiagnosticsWithoutLeakingProviderPayload() {
        assertEquals("BLOCKED_DRIVE_HTTP_401",
            GoogleDriveCloudRepository.safeFailureCode(java.io.IOException("BLOCKED_DRIVE_HTTP_401"), "BLOCKED_DRIVE_UNKNOWN"))
        assertEquals("BLOCKED_WORK_PLAN_DRIFT",
            GoogleDriveCloudRepository.safeFailureCode(IllegalArgumentException("BLOCKED_WORK_PLAN_DRIFT"), "BLOCKED_WORK_UNKNOWN"))
        assertEquals("BLOCKED_DRIVE_UNKNOWN",
            GoogleDriveCloudRepository.safeFailureCode(java.io.IOException("private path or provider payload"), "BLOCKED_DRIVE_UNKNOWN"))
    }

    @Test fun rootAndRealIdsAreAccepted() {
        assertEquals("root", GoogleDriveCloudRepository.checkedId("root"))
        assertEquals("1aBc_-9", GoogleDriveCloudRepository.checkedId("1aBc_-9"))
    }

    @Test fun invalidFolderIdFailsClosed() {
        for (id in listOf("", "' or trashed = false", "a/b", "a b", "https://drive.google.com")) {
            assertThrows(IllegalArgumentException::class.java) {
                GoogleDriveCloudRepository.checkedId(id)
            }
        }
    }

    @Test fun pathSegmentsCannotEscapeOrBreakJsonlStructure() {
        for (name in listOf("", "\u0000")) {
            assertThrows(IllegalArgumentException::class.java) {
                GoogleDriveCloudRepository.checkedName(name)
            }
        }
        assertEquals("NOVOexport.zip", GoogleDriveCloudRepository.checkedName("NOVOexport.zip"))
        assertEquals("a%2Fb", GoogleDriveCloudRepository.encodedSegment("a/b"))
        assertEquals("a%5Cb", GoogleDriveCloudRepository.encodedSegment("a\\b"))
        assertEquals("%2E%2E", GoogleDriveCloudRepository.encodedSegment(".."))
    }

    @Test fun pageBudgetsRejectUnboundedEmptyPageSequences() {
        GoogleDriveCloudRepository.checkPageBudget(512, 10_000)
        for ((folder, total) in listOf(513 to 513, 1 to 10_001, 0 to 1, 1 to 0)) {
            assertThrows(IllegalArgumentException::class.java) {
                GoogleDriveCloudRepository.checkPageBudget(folder, total)
            }
        }
    }

    @Test fun sizeMustBeNonNegativeExactLongWithoutCoercion() {
        assertEquals(0L, GoogleDriveCloudRepository.checkedSize("0"))
        assertEquals(Long.MAX_VALUE, GoogleDriveCloudRepository.checkedSize("9223372036854775807"))
        for (size in listOf("-1", "1.5", "1e3", "9223372036854775808", "", "true")) {
            assertThrows(IllegalArgumentException::class.java) {
                GoogleDriveCloudRepository.checkedSize(size)
            }
        }
    }

    @Test fun indexDestinationMustBeExplicitlyWritableAndNonRoot() {
        GoogleDriveCloudRepository.requireWritableDestination(
            GoogleDriveCloudRepository.Selection("folder-1", "Writable", true)
        )
        for (destination in listOf(
            GoogleDriveCloudRepository.Selection("folder-2", "Read only", false),
            GoogleDriveCloudRepository.Selection("folder-3", "Unknown", null),
            GoogleDriveCloudRepository.Selection("root", "Meu Drive", true)
        )) {
            assertThrows(IllegalArgumentException::class.java) {
                GoogleDriveCloudRepository.requireWritableDestination(destination)
            }
        }
    }

    @Test fun restrictedDriveScopeIsAnExplicitAuthorizationBoundary() {
        assertEquals("https://www.googleapis.com/auth/drive", GoogleDriveCloudRepository.SCOPE)
        assertEquals(5000, GoogleDriveCloudRepository.MAX_DOCUMENTS)
    }
}
