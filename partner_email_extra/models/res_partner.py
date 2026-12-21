# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import re

from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    email_extra = fields.Char(string="Herinneringsemail")

    @api.model
    def _clean_email(self, value):
        """Store 'a@x.com; b@y.com' or 'a@x.com,b@y.com' as 'a@x.com, b@y.com'.

        Odoo splits multiple addresses in the email field on commas when
        sending mail. A single address is left untouched.
        """
        if not isinstance(value, str) or not re.search(r"[;,]", value):
            return value
        parts = [part.strip() for part in re.split(r"[;,]", value) if part.strip()]
        return ", ".join(parts) or False

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if "email" in vals:
                vals["email"] = self._clean_email(vals["email"])
        return super().create(vals_list)

    def write(self, vals):
        if "email" in vals:
            vals = dict(vals, email=self._clean_email(vals["email"]))
        return super().write(vals)
