import re
import unittest
from pathlib import Path


class TestSetupAbcdeConf(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.repo_root = Path(__file__).resolve().parents[2]
        cls.abcde_conf = cls.repo_root / "setup/.abcde.conf"
        cls.docker_setup_script = cls.repo_root / "scripts/docker/runit/arm_user_files_setup.sh"
        cls.debian_installer_script = cls.repo_root / "scripts/installers/DebianInstaller.sh"

    def test_cddbmethod_default_is_musicbrainz_then_cddb(self):
        content = self.abcde_conf.read_text(encoding="utf-8")
        match = re.search(r"^\s*CDDBMETHOD=(.+)\s*$", content, re.MULTILINE)
        self.assertIsNotNone(match, "CDDBMETHOD setting must exist in setup/.abcde.conf")
        self.assertEqual(match.group(1), "musicbrainz,cddb")

    def test_cddbmethod_single_musicbrainz_value_is_not_present(self):
        content = self.abcde_conf.read_text(encoding="utf-8")
        self.assertIsNone(
            re.search(r"^\s*CDDBMETHOD=musicbrainz\s*$", content, re.MULTILINE),
            "Legacy single-provider default must not remain",
        )

    def test_docker_setup_uses_setup_abcde_conf_as_source(self):
        content = self.docker_setup_script.read_text(encoding="utf-8")
        self.assertIn(
            "cp /opt/arm/setup/.abcde.conf /etc/arm/config/abcde.conf",
            content,
        )

    def test_debian_installer_uses_setup_abcde_conf_as_source(self):
        content = self.debian_installer_script.read_text(encoding="utf-8")
        self.assertIn(
            "cp /opt/arm/setup/.abcde.conf /etc/arm/config/abcde.conf",
            content,
        )
        self.assertIn(
            "cp /opt/arm/setup/.abcde.conf /etc/arm/config/abcde.conf.default",
            content,
        )


if __name__ == "__main__":
    unittest.main()
