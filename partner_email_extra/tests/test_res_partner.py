# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestPartnerEmailExtra(TransactionCase):
    # Reminder email (email_extra)
    def test_extra_normalize_on_create(self):
        partner = self.env["res.partner"].create(
            {"name": "Test", "email_extra": " XYZ@xyz.com ;zyx@zyx.com,, xyz@xyz.com "}
        )
        self.assertEqual(partner.email_extra, "xyz@xyz.com; zyx@zyx.com")
        self.assertEqual(
            partner._get_email_extra_list(), ["xyz@xyz.com", "zyx@zyx.com"]
        )

    def test_extra_normalize_on_write(self):
        partner = self.env["res.partner"].create({"name": "Test"})
        partner.write({"email_extra": "a@a.nl,b@b.nl"})
        self.assertEqual(partner.email_extra, "a@a.nl; b@b.nl")

    def test_extra_empty(self):
        partner = self.env["res.partner"].create({"name": "Test", "email_extra": " ; "})
        self.assertFalse(partner.email_extra)
        self.assertEqual(partner._get_email_extra_list(), [])

    def test_extra_invalid_address(self):
        with self.assertRaises(ValidationError):
            self.env["res.partner"].create(
                {"name": "Test", "email_extra": "valid@example.com; not-an-address"}
            )

    # Standard email field (email)
    def test_email_single_untouched(self):
        partner = self.env["res.partner"].create(
            {"name": "Test", "email": "John Doe <john@example.com>"}
        )
        self.assertEqual(partner.email, "John Doe <john@example.com>")

    def test_email_semicolon_to_comma(self):
        partner = self.env["res.partner"].create(
            {"name": "Test", "email": "a@a.nl;b@b.nl ; A@a.nl"}
        )
        self.assertEqual(partner.email, "a@a.nl, b@b.nl")

    def test_email_comma_on_write(self):
        partner = self.env["res.partner"].create({"name": "Test", "email": "a@a.nl"})
        partner.write({"email": "a@a.nl,b@b.nl"})
        self.assertEqual(partner.email, "a@a.nl, b@b.nl")

    def test_email_multi_invalid(self):
        with self.assertRaises(ValidationError):
            self.env["res.partner"].create(
                {"name": "Test", "email": "a@a.nl; not-an-address"}
            )
