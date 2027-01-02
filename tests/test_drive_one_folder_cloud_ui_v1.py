"""Legacy SAF scanner stays testable; active navigation must use cloud Drive REST.

No second picker/login/write button; no mobile-local destination.
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "app/src/main/kotlin/com/rafgittools/ui/screens/setupwizard/DriveFirstRunIndexCard.kt"
HOME = ROOT / "app/src/main/kotlin/com/rafgittools/ui/screens/home/HomeScreen.kt"
SETUP = ROOT / "app/src/main/kotlin/com/rafgittools/ui/screens/setupwizard/SetupWizardScreen.kt"
WORKFLOW = ROOT / ".github/workflows/rafaelia-agent-workspace-scoped.yml"


class DriveOneFolderCloudUiTests(unittest.TestCase):
    def test_one_folder_picker_runs_scan_and_publish_automatically(self):
        text = UI.read_text(encoding="utf-8").split("fun DriveLegacyAdvancedIndexCard()", 1)[0]
        self.assertEqual(1, text.count("ActivityResultContracts.OpenDocumentTree()"))
        self.assertIn("NovoexportSafInventory.scan(", text)
        self.assertIn("DriveAtlasSafPublisherV3.publish(", text)
        self.assertIn("DriveAtlasSafPublisherV3.publish(resolver, uri, inventory)", text)
        self.assertNotIn("privateDestinationConfirmed", text)
        self.assertNotIn("GoogleDriveCloudCard()", text)

    def test_active_navigation_is_remote_cloud_not_local_picker(self):
        home = HOME.read_text(encoding="utf-8")
        setup = SETUP.read_text(encoding="utf-8")
        self.assertIn("HomeViewModel.HomeTab.REMOTE ->", home)
        self.assertIn("HomeViewModel.HomeTab.LOCAL -> LocalRepositoryList(", home)
        self.assertIn("HomeViewModel.HomeTab.DRIVE -> DriveWorkspace(", home)
        self.assertNotIn("HomeViewModel.HomeTab.DRIVE, HomeViewModel.HomeTab.LOCAL ->", home)
        self.assertIn("GoogleDriveCloudCard()", home)
        self.assertIn("DriveBridgeContent(", home)
        self.assertIn('TabRow(selectedTabIndex = selectedSection.coerceIn(0, 1))', home)
        self.assertIn("GoogleDriveCloudCard()", setup)
        self.assertNotIn("DriveFirstRunIndexCard()", home.split("private fun DriveBridgeContent", 1)[0])
        self.assertNotIn("DriveFirstRunIndexCard()", setup)
        self.assertIn('Text(if (busy) "Indexando no Google Drive…" else "Selecionar pasta do Google Drive")',
                      UI.read_text(encoding="utf-8"))
        self.assertNotIn("showLocalFallback", home[:home.index("private suspend fun stageDriveDocument")])

    def test_local_tab_is_a_separate_workbench_not_a_drive_alias(self):
        home = HOME.read_text(encoding="utf-8")
        vm = (ROOT / "app/src/main/kotlin/com/rafgittools/ui/screens/home/HomeViewModel.kt").read_text(encoding="utf-8")
        self.assertIn("HomeViewModel.HomeTab.LOCAL -> LocalRepositoryList(", home)
        self.assertIn("repositories = localRepositories", home)
        self.assertIn("onRepositoryClick = onLocalRepositoryClick", home)
        self.assertIn("enum class HomeTab { REMOTE, LOCAL, DRIVE }", vm)
        self.assertIn('Text("Local (${localRepositories.size})"', home)

    def test_cloud_write_requires_provider_confirmed_folder_capability(self):
        card = (ROOT / "app/src/main/kotlin/com/rafgittools/ui/screens/setupwizard/GoogleDriveCloudCard.kt").read_text(encoding="utf-8")
        repository = (ROOT / "app/src/main/kotlin/com/rafgittools/data/drive/GoogleDriveCloudRepository.kt").read_text(encoding="utf-8")
        self.assertIn("item.id, item.name, item.canAddChildren", card)
        self.assertIn("current.canAddChildren == true", card)
        publish = repository.split("suspend fun publish(", 1)[1]
        self.assertLess(publish.index("requireWritableDestination(destination)"),
                        publish.index("val rows = inventory(token, source)"))
        self.assertIn("BLOCKED_DRIVE_DESTINATION_NOT_WRITABLE", repository)

    def test_repository_tools_have_contextual_navigation_entries(self):
        main = (ROOT / "app/src/main/kotlin/com/rafgittools/MainActivity.kt").read_text(encoding="utf-8")
        home = HOME.read_text(encoding="utf-8")
        issues = (ROOT / "app/src/main/kotlin/com/rafgittools/ui/screens/issues/IssueListScreen.kt").read_text(encoding="utf-8")
        self.assertIn("onNavigateToLocalRepositoryManager", home)
        self.assertIn("Screen.RepositoryList.route", main)
        self.assertIn("Gerenciar repositórios locais e clonar", home)
        self.assertIn("onNavigateToPullRequests", issues)
        self.assertIn("onNavigateToReleases", issues)
        self.assertIn("Screen.PullRequestList.createRoute(owner, repo)", main)
        self.assertIn("Screen.Releases.createRoute(owner, repo)", main)
        self.assertIn("onNavigateToAgentWorkspace", home)
        self.assertIn("AgentWorkspaceActivity", main)

    def test_scoped_workflow_covers_direct_picker_changes(self):
        flow = WORKFLOW.read_text(encoding="utf-8")
        self.assertIn("DriveFirstRunIndexCard.kt", flow)
        self.assertIn("assembleDevDebug", flow)


if __name__ == "__main__":
    unittest.main()
