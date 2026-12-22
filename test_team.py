"""Test local and public profiles without accessing real student data."""

import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
import team


class TeamTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.private = Path(tmp.name) / ".streamlit" / "team.json"
        self.public = Path(tmp.name) / "team-public.json"
        for k, v in [("PRIVATE", self.private), ("PUBLIC", self.public)]:
            p = patch.object(team, k, v)
            p.start()
            self.addCleanup(p.stop)
        self.example = {
            "group": "07",
            "class_name": "Class A",
            "members": [{"name": "Example", "id": "00102"}],
        }

    @patch.object(team, "editable", return_value=True)
    def test_save_and_reload(self, _):
        team.store(self.example)
        self.assertEqual(team.load()["members"][0]["id"], "00102")
        self.assertEqual(len(team.load()["members"]), 3)
        self.assertEqual(team.load()["group"], "07")
        team.store({})
        self.assertEqual(team.load()["members"][0]["id"], "")

    @patch.object(team, "editable", return_value=False)
    def test_read_only(self, _):
        self.private.parent.mkdir()
        self.private.write_text(json.dumps(self.example))
        self.assertEqual(team.load()["group"], "")
        with self.assertRaises(PermissionError):
            team.store({})
        self.public.write_text(json.dumps({"group": "02"}))
        self.assertEqual(team.load()["group"], "02")
        self.assertEqual(team.load()["members"][0]["name"], "")

    @patch.object(team, "editable", return_value=True)
    def test_legacy_local_profile(self, _):
        self.private.parent.mkdir()
        self.private.with_name("tim.json").write_text(json.dumps({"kelas": "IE 2"}))
        self.assertEqual(team.load()["class_name"], "IE 2")
        team.store(self.example)
        self.assertEqual(team.load()["class_name"], "Class A")

    @patch.object(team, "editable", return_value=False)
    def test_legacy_public_profile(self, _):
        self.public.with_name("tim-publik.json").write_text(
            json.dumps({"kelas": "IE", "members": [{"id": "001028"}]})
        )
        self.assertEqual(team.load()["class_name"], "IE")
        self.assertEqual(team.load()["members"][0]["id"], "001028")

    def test_card_data(self):
        data = team.clean(
            {"class_name": "4", "members": [{"name": "A < B", "photo": "../file"}]}
        )
        html = team.cards(data)
        self.assertIn("A &lt; B", html)
        self.assertNotIn("../file", html)
        self.assertEqual(html.count("Industrial Engineering"), 3)
        self.assertEqual(html.count('class="portrait '), 3)
        self.assertNotIn("Student ID", html)
        for role in team.ROLES:
            self.assertIn(role, html)
