import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from tools.omega_network import coordinate_for
from tools.omega_supply_chain import ArtifactCoordinate


class OmegaNetworkTests(unittest.TestCase):
    def test_plugin_resolved_coordinate_is_used_for_local_mirror(self):
        record = {"coordinate": "plugin:com.android.application:8.7.3",
                  "resolved_artifact_coordinate": "com.android.tools.build:gradle:8.7.3"}
        self.assertEqual(str(coordinate_for(record)),
                         "com.android.tools.build:gradle:8.7.3")

    def test_virtual_bom_is_not_materialized_as_fake_artifact(self):
        record = {"coordinate": "androidx.compose.ui:ui:managed-by-bom"}
        self.assertIsNone(coordinate_for(record))


if __name__ == "__main__":
    unittest.main()
