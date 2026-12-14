# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import re

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError
from odoo.tools import email_normalize

# Herinneringsemail: scheiden door ";" of "," (met of zonder spaties/enters).
EXTRA_SEPARATOR_RE = re.compile(r"[;,\s]+")
EXTRA_DISPLAY_SEPARATOR = "; "

# Standaard e-mailveld: alleen splitsen op ";" of ",". Geen splitsing op
# spaties, zodat notaties als "Jan Jansen <jan@x.nl>" heel blijven.
EMAIL_SEPARATOR_RE = re.compile(r"[;,]")
# Odoo splitst meerdere adressen in het e-mailveld op komma's bij het
# versturen van mail; daarom slaan we ze op met een komma.
EMAIL_DISPLAY_SEPARATOR = ", "


class ResPartner(models.Model):
    _inherit = "res.partner"

    email_extra = fields.Char(
        string="Herinneringsemail",
        help="E-mailadressen voor herinneringen, gescheiden door ; of ,\n"
        "Bijvoorbeeld: xyz@xyz.com; zyx@zyx.com",
    )

    # ------------------------------------------------------------------
    # Herinneringsemail (email_extra)
    # ------------------------------------------------------------------
    @api.model
    def _split_email_extra(self, value):
        """Splitst een tekst op ; , of witruimte en geeft de losse delen terug."""
        if not value:
            return []
        return [part for part in EXTRA_SEPARATOR_RE.split(value) if part]

    @api.model
    def _clean_email_extra(self, value):
        """Normaliseert de invoer naar 'a@x.nl; b@y.nl' zonder dubbele adressen.

        Ongeldige adressen blijven ongewijzigd staan, zodat de constraint
        er een duidelijke foutmelding over kan geven.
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
        """Lijst met geldige herinneringsadressen van dit contact."""
        self.ensure_one()
        emails = (email_normalize(e) for e in self._split_email_extra(self.email_extra))
        return [e for e in emails if e]

    # ------------------------------------------------------------------
    # Standaard e-mailveld (email)
    # ------------------------------------------------------------------
    @api.model
    def _split_email_multi(self, value):
        """Splitst het standaard e-mailveld op ; of , en geeft de delen terug."""
        if not value or not isinstance(value, str):
            return []
        return [part.strip() for part in EMAIL_SEPARATOR_RE.split(value) if part.strip()]

    @api.model
    def _clean_email_multi(self, value):
        """Maakt van 'a@x.nl; b@y.nl' of 'a@x.nl,b@y.nl' -> 'a@x.nl, b@y.nl'.

        Alleen als er een scheidingsteken in staat; een enkel adres laten we
        precies zoals Odoo het aanlevert.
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
        """Alleen controleren als er meerdere adressen in staan.

        Een enkel adres laten we zoals standaard Odoo (geen controle), zodat
        bestaande processen (website, inkomende mail, imports) niet breken.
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
