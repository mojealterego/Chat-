import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from omega_gradle import OmegaGradle
from omega_repositories import (
    OmegaGoogleMavenRepository,
    OmegaPluginPortalRepository,
    OmegaRepositoryChain,
)
from omega_materialize import _pom_dependencies, artifact_extension, material_coordinate
from omega_supply_chain import ArtifactCoordinate, SupplyChainError


class OmegaRepositoriesGradleTests(unittest.TestCase):
    def test_google_maven_routes_androidx_only(self):
        repo = OmegaGoogleMavenRepository()
        coordinate = ArtifactCoordinate.parse("androidx.core:core-ktx:1.17.0")
        self.assertIn("dl.google.com", repo.artifact_url(coordinate))
        with self.assertRaises(SupplyChainError):
            repo.artifact_url(ArtifactCoordinate.parse("com.squareup.okhttp3:okhttp:4.12.0"))

    def test_plugin_portal_resolves_marker_coordinate(self):
        coordinate = ArtifactCoordinate.parse("plugin:com.android.application:9.4.0")
        url = OmegaPluginPortalRepository().artifact_url(coordinate)
        self.assertIn("com/android/application/com.android.application.gradle.plugin/9.4.0", url)

    def test_chain_selects_three_repository_classes(self):
        chain = OmegaRepositoryChain()
        self.assertEqual(chain.route("androidx.core:core-ktx:1.17.0")["repository"],
                         "omega-google-maven")
        self.assertEqual(chain.route("com.squareup.okhttp3:okhttp:4.12.0")["repository"],
                         "omega-maven")
        self.assertEqual(chain.route("plugin:com.android.application:9.4.0")["repository"],
                         "omega-plugin-portal")

    def test_gradle_plan_is_offline_and_deterministic(self):
        runner = OmegaGradle(ROOT)
        first = runner.plan(("assemble", "test"))
        second = runner.plan(("assemble", "test"))
        self.assertEqual(first, second)
        self.assertTrue(first.offline)
        self.assertEqual(first.dependencies, 24)
        self.assertTrue(all("--offline" in command for command in first.commands))

    def test_materializer_uses_real_repository_artifact_types(self):
        self.assertEqual(artifact_extension(ArtifactCoordinate.parse(
            "androidx.core:core-ktx:1.17.0")), "aar")
        self.assertEqual(artifact_extension(ArtifactCoordinate.parse(
            "androidx.compose:compose-bom:2026.09.00")), "pom")
        self.assertEqual(artifact_extension(ArtifactCoordinate.parse(
            "plugin:org.jetbrains.kotlin.android:2.0.21")), "pom")
        self.assertEqual(material_coordinate(ArtifactCoordinate.parse(
            "com.squareup.okhttp3:okhttp:4.12.0")).extension, "jar")
        self.assertEqual(str(material_coordinate(ArtifactCoordinate.parse(
            "plugin:com.android.application:9.4.0"))),
                         "com.android.tools.build:gradle:9.4.0")
        self.assertEqual(str(material_coordinate(ArtifactCoordinate.parse(
            "plugin:org.jetbrains.kotlin.plugin.compose:2.2.10"))),
                         "org.jetbrains.kotlin:compose-compiler-gradle-plugin:2.2.10")

    def test_bom_parser_returns_exact_managed_versions(self):
        pom = b'''<project xmlns="http://maven.apache.org/POM/4.0.0"><dependencyManagement><dependencies>
        <dependency><groupId>androidx.compose.ui</groupId><artifactId>ui</artifactId><version>1.12.1</version></dependency>
        </dependencies></dependencyManagement></project>'''
        self.assertEqual(_pom_dependencies(pom)[("androidx.compose.ui", "ui")], "1.12.1")


if __name__ == "__main__":
    unittest.main()
