#!/usr/bin/env python3
"""Synthetic falsifiers for the Android compileSdk minor-level and START CI contract.

Source gates only: no Android build, SDK installation, network, secrets or device.
The real AAR admission is checked by the independent Android/CodeQL CI jobs.
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app" / "build.gradle"
START = ROOT / ".github" / "workflows" / "START.yml"
AGENT = ROOT / ".github" / "workflows" / "rafaelia-agent-workspace-scoped.yml"
CANARY = ROOT / ".github" / "workflows" / "rafgittools-apk-canary.yml"
SDK_PACKAGE = "sdkmanager 'platforms;android-37.1' 'build-tools;36.0.0'"
SDK_OBSOLETE = "sdkmanager 'platforms;android-37.0' 'build-tools;36.0.0'"
MINOR_BLOCK = re.compile(
    r"(?m)^\s*compileSdk\s*\{\s*version\s*=\s*release\(37\)"
    r"\s*\{\s*minorApiLevel\s*=\s*1\s*\}\s*\}"
)


class ContractError(ValueError):
    pass


def verify_contract(app: str, workflow: str, agent=None, canary=None) -> None:
    if len(MINOR_BLOCK.findall(app)) != 1 or re.search(
        r"(?m)^\s*compileSdk\s+37\s*$", app
    ):
        raise ContractError("COMPILE_SDK_37_1_CONTRACT_MISSING")
    if len(re.findall(r"(?m)^\s*minSdk\s+24\s*$", app)) != 1:
        raise ContractError("MIN_SDK_CHANGED")
    if len(re.findall(r"(?m)^\s*targetSdk\s+34\s*$", app)) != 1:
        raise ContractError("TARGET_SDK_CHANGED")
    if workflow.count(SDK_PACKAGE) != 2 or SDK_OBSOLETE in workflow:
        raise ContractError("ANDROID_CODEQL_SDK_INSTALL_MISMATCH")
    if ("Install Android API 37.1 required by Compose 1.13 AARs"
            not in workflow or
            "Install Android API 37.1 for Java/Kotlin CodeQL build"
            not in workflow):
        raise ContractError("ANDROID_CODEQL_JOB_SCOPE_MISSING")
    agent = AGENT.read_text(encoding="utf-8") if agent is None else agent
    canary = CANARY.read_text(encoding="utf-8") if canary is None else canary
    for name, source in (("AGENT_WORKSPACE", agent), ("APK_CANARY", canary)):
        if (source.count(SDK_PACKAGE) != 1 or SDK_OBSOLETE in source
                or "'platforms;android-37'" in source):
            raise ContractError(name + "_SDK_INSTALL_MISMATCH")
    if ("Android API 37.1 for shared Compose app" not in agent or
            "Install Android platforms for compileSdk 37.1" not in canary):
        raise ContractError("SCOPED_WORKFLOW_LABEL_MISMATCH")


class MinorSdkContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = APP.read_text(encoding="utf-8")
        cls.workflow = START.read_text(encoding="utf-8")

    def test_repository_source(self):
        verify_contract(self.app, self.workflow)

    def test_missing_minor_level(self):
        with self.assertRaisesRegex(ContractError, "COMPILE_SDK"):
            verify_contract(self.app.replace("minorApiLevel = 1",
                                             "minorApiLevel = 0"), self.workflow)

    def test_old_major_only_declaration(self):
        old = MINOR_BLOCK.sub("compileSdk 37", self.app)
        with self.assertRaisesRegex(ContractError, "COMPILE_SDK"):
            verify_contract(old, self.workflow)

    def test_only_one_ci_job_upgraded(self):
        with self.assertRaisesRegex(ContractError, "SDK_INSTALL_MISMATCH"):
            verify_contract(self.app, self.workflow.replace(
                SDK_PACKAGE, SDK_OBSOLETE, 1))

    def test_missing_both_ci_sdks(self):
        with self.assertRaisesRegex(ContractError, "SDK_INSTALL_MISMATCH"):
            verify_contract(self.app, self.workflow.replace(
                SDK_PACKAGE, SDK_OBSOLETE))

    def test_missing_codeql_job_label(self):
        with self.assertRaisesRegex(ContractError, "JOB_SCOPE_MISSING"):
            verify_contract(self.app, self.workflow.replace(
                "Install Android API 37.1 for Java/Kotlin CodeQL build",
                "Install unrelated SDK for CodeQL build"))

    def test_min_sdk_guard(self):
        with self.assertRaisesRegex(ContractError, "MIN_SDK_CHANGED"):
            verify_contract(self.app.replace("minSdk 24", "minSdk 26"),
                            self.workflow)

    def test_target_sdk_guard(self):
        with self.assertRaisesRegex(ContractError, "TARGET_SDK_CHANGED"):
            verify_contract(self.app.replace("targetSdk 34", "targetSdk 37"),
                            self.workflow)

    def test_agent_workspace_fallback_rejected(self):
        agent = AGENT.read_text(encoding="utf-8").replace(SDK_PACKAGE, SDK_OBSOLETE)
        with self.assertRaisesRegex(ContractError, "AGENT_WORKSPACE_SDK_INSTALL_MISMATCH"):
            verify_contract(self.app, self.workflow, agent=agent)

    def test_apk_canary_fallback_rejected(self):
        canary = CANARY.read_text(encoding="utf-8").replace(SDK_PACKAGE, SDK_OBSOLETE)
        with self.assertRaisesRegex(ContractError, "APK_CANARY_SDK_INSTALL_MISMATCH"):
            verify_contract(self.app, self.workflow, canary=canary)

    def test_agent_invalid_unversioned_platform_rejected(self):
        agent = AGENT.read_text(encoding="utf-8") + "\n'platforms;android-37'\n"
        with self.assertRaisesRegex(ContractError, "AGENT_WORKSPACE_SDK_INSTALL_MISMATCH"):
            verify_contract(self.app, self.workflow, agent=agent)

    def test_duplicate_install_guard(self):
        with self.assertRaisesRegex(ContractError, "SDK_INSTALL_MISMATCH"):
            verify_contract(self.app, self.workflow + "\n" + SDK_PACKAGE)


if __name__ == "__main__":
    unittest.main()
