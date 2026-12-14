# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools import email_normalize

# Reminder email: addresses separated by ";" or "," (with or without
# spaces/newlines).
EXTRA_SEPARATOR_RE = re.compile(r"[;,\s]+")
EXTRA_DISPLAY_SEPARATOR = "; "

# Standard email field: only split on ";" or ",". No splitting on spaces,
# so notations like "John Doe <john@example.com>" stay intact.
EMAIL_SEPARATOR_RE = re.compile(r"[;,]")
# Odoo splits multiple addresses in the email field on commas when sending
# mail, so they are stored comma-separated.
EMAIL_DISPLAY_SEPARATOR = ", "


class ResPartner(models.Model):
    _inherit = "res.partner"

    email_extra = fields.Char(
        string="Reminder Email",
        help="Email addresses for reminders, separated by ; or ,\n"
        "For example: xyz@xyz.com; zyx@zyx.com",
    )

    # ------------------------------------------------------------------
    # Reminder email (email_extra)
    # ------------------------------------------------------------------
    @api.model
    def _split_email_extra(self, value):
        """Split a text on ; , or whitespace and return the separate parts."""
        if not value:
            return []
        return [part for part in EXTRA_SEPARATOR_RE.split(value) if part]

    @api.model
    def _clean_email_extra(self, value):
        """Normalize the input to 'a@x.com; b@y.com' without duplicates.

        Invalid addresses are kept as they are, so the constraint can raise
        a clear error message about them.
        """
        if not value:
            return False
        result = []
        seen = set()
        for part in self._split_email_extra(value):
            normalized = email_normalize(part) or part
            key = normalized.lower()
            if key not in seen:
                seen.add(key)
                result.append(normalized)
        return EXTRA_DISPLAY_SEPARATOR.join(result) or False

    def _get_email_extra_list(self):
        """Return the list of valid reminder email addresses of this contact."""
        self.ensure_one()
        emails = (email_normalize(e) for e in self._split_email_extra(self.email_extra))
        return [e for e in emails if e]

    # ------------------------------------------------------------------
    # Standard email field (email)
    # ------------------------------------------------------------------
    @api.model
    def _split_email_multi(self, value):
        """Split the standard email field on ; or , and return the parts."""
        if not value or not isinstance(value, str):
            return []
        return [part.strip() for part in EMAIL_SEPARATOR_RE.split(value) if part.strip()]

    @api.model
    def _clean_email_multi(self, value):
        """Turn 'a@x.com; b@y.com' or 'a@x.com,b@y.com' into 'a@x.com, b@y.com'.

        Only when the value contains a separator; a single address is kept
        exactly as Odoo provides it.
        """
        if not value or not isinstance(value, str) or not EMAIL_SEPARATOR_RE.search(value):
            return value
        result = []
        seen = set()
        for part in self._split_email_multi(value):
            key = (email_normalize(part) or part).lower()
            if key not in seen:
                seen.add(key)
                result.append(part)
        return EMAIL_DISPLAY_SEPARATOR.join(result) or False

    # ------------------------------------------------------------------
    # ORM
    # ------------------------------------------------------------------
    def _clean_email_vals(self, vals):
        vals = dict(vals)
        if "email_extra" in vals:
            vals["email_extra"] = self._clean_email_extra(vals["email_extra"])
        if "email" in vals:
            vals["email"] = self._clean_email_multi(vals["email"])
        return vals

    @api.model_create_multi
    def create(self, vals_list):
        vals_list = [self._clean_email_vals(vals) for vals in vals_list]
        return super().create(vals_list)

    def write(self, vals):
        if "email_extra" in vals or "email" in vals:
            vals = self._clean_email_vals(vals)
        return super().write(vals)

    @api.constrains("email_extra")
    def _check_email_extra(self):
        for partner in self:
            invalid = [
                part
                for part in self._split_email_extra(partner.email_extra)
                if not email_normalize(part)
            ]
            if invalid:
                raise ValidationError(
                    _(
                        "The following reminder email addresses of %(partner)s "
                        "are invalid: %(emails)s",
                        partner=partner.display_name,
                        emails=", ".join(invalid),
                    )
                )

    @api.constrains("email")
    def _check_email_multi(self):
        """Only validate when the field holds multiple addresses.

        A single address is left as in standard Odoo (no validation), so
        existing flows (website, incoming mail, imports) keep working.
        """
        for partner in self:
            parts = self._split_email_multi(partner.email)
            if len(parts) < 2:
                continue
            invalid = [part for part in parts if not email_normalize(part)]
            if invalid:
                raise ValidationError(
                    _(
                        "The following email addresses of %(partner)s "
                        "are invalid: %(emails)s",
                        partner=partner.display_name,
                        emails=", ".join(invalid),
                    )
                )
