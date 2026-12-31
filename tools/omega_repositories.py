#!/usr/bin/env python3
"""Concrete Omega repository adapters.

These adapters implement repository semantics locally and keep transport
details separate from the lockfile/resolver. They never select an unpinned
coordinate and never silently fall back across repository classes.
"""
from __future__ import annotations

from dataclasses import dataclass
from urllib.parse import urljoin

from omega_supply_chain import ArtifactCoordinate, SupplyChainError


@dataclass(frozen=True)
class OmegaRepository:
    repository_id: str
    base_url: str

    def __post_init__(self):
        if not self.base_url.startswith("https://"):
            raise SupplyChainError("repozytorium Omega wymaga HTTPS")

    def artifact_url(self, coordinate: ArtifactCoordinate) -> str:
        return urljoin(self.base_url.rstrip("/") + "/", coordinate.repository_path)


class OmegaMavenRepository(OmegaRepository):
    """Maven Central-compatible repository adapter."""

    def __init__(self, base_url="https://repo.maven.apache.org/maven2"):
        super().__init__("omega-maven", base_url)


class OmegaGoogleMavenRepository(OmegaRepository):
    """Google Maven-compatible adapter restricted to Android/Google groups."""

    def __init__(self, base_url="https://dl.google.com/dl/android/maven2"):
        super().__init__("omega-google-maven", base_url)

    def artifact_url(self, coordinate: ArtifactCoordinate) -> str:
        if not (coordinate.group.startswith("androidx") or
                coordinate.group.startswith("com.google") or
                coordinate.group == "com.android.tools.build"):
            raise SupplyChainError(f"Google Maven nie obsługuje grupy {coordinate.group}")
        return super().artifact_url(coordinate)


class OmegaPluginPortalRepository(OmegaRepository):
    """Gradle Plugin Portal adapter, including plugin marker coordinates."""

    def __init__(self, base_url="https://plugins.gradle.org/m2"):
        super().__init__("omega-plugin-portal", base_url)

    def artifact_url(self, coordinate: ArtifactCoordinate) -> str:
        if coordinate.extension == "plugin":
            plugin_id = coordinate.name
            marker_name = f"{plugin_id}.gradle.plugin"
            path = (f"{plugin_id.replace('.', '/')}/{marker_name}/"
                    f"{coordinate.version}/{marker_name}-{coordinate.version}.pom")
            return urljoin(self.base_url.rstrip("/") + "/", path)
        return super().artifact_url(coordinate)


class OmegaRepositoryChain:
    """Deterministic routing equivalent for Maven/Google Maven/Plugin Portal."""

    def __init__(self, maven=None, google=None, plugins=None):
        self.maven = maven or OmegaMavenRepository()
        self.google = google or OmegaGoogleMavenRepository()
        self.plugins = plugins or OmegaPluginPortalRepository()

    def select(self, coordinate: ArtifactCoordinate) -> OmegaRepository:
        if coordinate.extension == "plugin":
            return self.plugins
        if (coordinate.group.startswith("androidx") or
                coordinate.group.startswith("com.google") or
                coordinate.group == "com.android.tools.build"):
            return self.google
        return self.maven

    def artifact_url(self, coordinate: ArtifactCoordinate) -> str:
        return self.select(coordinate).artifact_url(coordinate)

    def route(self, coordinate: str) -> dict:
        parsed = ArtifactCoordinate.parse(coordinate)
        repo = self.select(parsed)
        return {"coordinate": str(parsed), "repository": repo.repository_id,
                "url": repo.artifact_url(parsed)}
