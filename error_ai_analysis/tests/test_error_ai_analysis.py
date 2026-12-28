import json
import os
from types import SimpleNamespace
from unittest.mock import patch

from odoo.tests import TransactionCase, new_test_user, tagged

from odoo.addons.error_ai_analysis.models import error_ai_analyzer


def fake_response(stop_reason="end_turn", **values):
    text = json.dumps(values)
    return SimpleNamespace(
        stop_reason=stop_reason, content=[SimpleNamespace(type="text", text=text)]
    )


@tagged("post_install", "-at_install")
class TestErrorAiAnalysis(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = new_test_user(cls.env, "ai_user", groups="base.group_user")
        cls.admin = new_test_user(cls.env, "ai_admin", groups="base.group_system")
        cls.analyzer = cls.env["error.ai.analyzer"]
        params = cls.env["ir.config_parameter"].sudo()
        params.set_param("error_ai_analysis.api_key", "test-key")
        params.set_param("error_ai_analysis.support_email", "support@example.com")
        cls.own_file = os.path.abspath(error_ai_analyzer.__file__)

    def _patch_call(self, **kwargs):
        return patch.object(type(self.analyzer), "_call_claude", **kwargs)

    def test_analysis(self):
        response = fake_response(explanation="x", user_can_solve=False, steps=[])
        with self._patch_call(return_value=response):
            result = self.analyzer.with_user(self.user)._analyze({"message": "Oops"})
        self.assertEqual(result["analysis"]["explanation"], "x")
        self.assertEqual(result["support"]["email"], "support@example.com")

    def test_unusable_answer(self):
        with self._patch_call(return_value=fake_response(stop_reason="refusal")):
            result = self.analyzer._analyze({"message": "Oops"})
        self.assertTrue(result["error"])
        self.assertNotIn("analysis", result)

    def test_without_key_nothing_is_sent(self):
        self.env["ir.config_parameter"].sudo().set_param(
            "error_ai_analysis.api_key", False
        )
        with self._patch_call() as call:
            result = self.analyzer._analyze({"message": "Oops"})
        call.assert_not_called()
        self.assertTrue(result["error"])

    def test_technical_part_only_for_admin(self):
        for user, expected in ((self.user, False), (self.admin, True)):
            analyzer = self.analyzer.with_user(user)
            self.assertEqual(
                "technical_fix" in analyzer._output_schema()["properties"], expected
            )
            self.assertEqual("technical_fix" in analyzer._system_prompt(), expected)

    def test_prompt_contains_source(self):
        traceback = 'Traceback:\n  File "%s", line 1, in x\n    y\nError: z' % (
            self.own_file
        )
        prompt = self.analyzer.with_user(self.user)._user_prompt(
            {"message": "z", "traceback": traceback, "model": "res.partner"}
        )
        self.assertIn(">    1  import json", prompt)
        self.assertIn("res.partner (Contact)", prompt)

    def test_only_odoo_source_is_read(self):
        folder = os.path.dirname(self.own_file)
        for path in (
            "/etc/passwd",
            "/etc/odoo/settings.py",
            os.path.join(folder, "..", "requirements.txt"),
            os.path.join(folder, *[".."] * 30, "etc", "settings.py"),
        ):
            self.assertIsNone(self.analyzer._source_location(path), path)
        self.assertEqual(
            self.analyzer._source_location(self.own_file)[1], "error_ai_analysis"
        )

    def test_record_values_are_redacted(self):
        text = (
            'null value in column "name"\n'
            "DETAIL:  Failing row contains (1, Jane\n\nDoe, secret).\n"
            "\nDuring handling of the above exception, another exception occurred:\nEnd"
        )
        redacted = self.analyzer._redact(text)
        for value in ("Jane", "Doe", "secret"):
            self.assertNotIn(value, redacted)
        self.assertIn('column "name"', redacted)
        self.assertIn("another exception occurred:\nEnd", redacted)
