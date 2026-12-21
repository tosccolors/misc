import ast
import logging

from lxml import etree

from odoo import api, models
from odoo.exceptions import ValidationError
from odoo.osv import expression

_logger = logging.getLogger(__name__)

# Changing one of these fields can change which rules apply to a partner.
TYPE_TRIGGER_FIELDS = {"is_company", "company_type", "parent_id"}
BYPASS_GROUP = "partner_required_fields.group_partner_required_bypass"


class ResPartner(models.Model):
    _inherit = "res.partner"

    # ------------------------------------------------------------------
    # Form view: make configured fields dynamically required
    # ------------------------------------------------------------------
    @api.model
    def _get_view(self, view_id=None, view_type="form", **options):
        arch, view = super()._get_view(view_id, view_type, **options)
        if view_type == "form":
            self._prf_apply_required_rules(arch)
        return arch, view

    @api.model
    def _prf_top_level_field_nodes(self, arch, name=None):
        """Field nodes of res.partner itself, skipping inline sub-views
        (e.g. the child_ids form inside the partner form)."""
        xpath = "//field[@name='%s']" % name if name else "//field"
        return [
            node
            for node in arch.xpath(xpath)
            if not any(anc.tag == "field" for anc in node.iterancestors())
        ]

    @api.model
    def _prf_get_form_field_names(self):
        arch = etree.fromstring(self.get_view(view_type="form")["arch"])
        return {node.get("name") for node in self._prf_top_level_field_nodes(arch)}

    @api.model
    def _prf_apply_required_rules(self, arch):
        rules = self.env["partner.required.field"].sudo().search([])
        if not rules:
            return
        domains_by_field = {}
        for rule in rules:
            domains_by_field.setdefault(rule.field_id.name, []).append(
                rule._get_form_domain()
            )

        applied = False
        for field_name, domains in domains_by_field.items():
            domain = expression.OR(domains)
            for node in self._prf_top_level_field_nodes(arch, field_name):
                applied |= self._prf_set_required(node, domain)

        if applied:
            # The required-domains use these fields: make sure they are in the view.
            present = {n.get("name") for n in self._prf_top_level_field_nodes(arch)}
            for helper in ("is_company", "parent_id"):
                if helper not in present:
                    etree.SubElement(arch, "field", name=helper, invisible="1")

    @api.model
    def _prf_set_required(self, node, domain):
        """Merge ``domain`` into the node's ``attrs['required']``.
        Returns True when the node was changed."""
        if node.get("required") in ("1", "True", "true"):
            return False
        if node.get("invisible") in ("1", "True", "true"):
            return False

        attrs = {}
        if node.get("attrs"):
            try:
                attrs = ast.literal_eval(node.get("attrs").strip())
            except (ValueError, SyntaxError):
                _logger.warning(
                    "partner_required_fields: cannot parse attrs of field %s, skipped",
                    node.get("name"),
                )
                return False

        existing = attrs.get("required")
        if existing is True or existing == 1:
            return False
        if isinstance(existing, (list, tuple)) and existing:
            domain = expression.OR([list(existing), domain])

        # A required field that is hidden would block saving: only require it when visible.
        invisible = attrs.get("invisible")
        if invisible is True or invisible == 1:
            return False
        if isinstance(invisible, (list, tuple)) and invisible:
            domain = expression.AND(
                [domain, ["!"] + expression.normalize_domain(list(invisible))]
            )

        attrs["required"] = domain
        node.set("attrs", repr(attrs))
        return True

    # ------------------------------------------------------------------
    # Server-side check (only for rules with "Enforce Everywhere")
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        partners = super().create(vals_list)
        partners._prf_check_required_fields()
        return partners

    def write(self, vals):
        res = super().write(vals)
        self._prf_check_required_fields(set(vals))
        return res

    def _prf_check_required_fields(self, changed_fields=None):
        if not self or self.env.context.get("skip_partner_required_check"):
            return
        if self.env.user.has_group(BYPASS_GROUP):
            return
        rules = self.env["partner.required.field"].sudo().search(
            [("enforce_server_side", "=", True)]
        )
        if not rules:
            return
        type_changed = changed_fields is None or bool(changed_fields & TYPE_TRIGGER_FIELDS)

        errors = []
        for partner in self:
            for rule in rules:
                if not type_changed and rule.field_id.name not in changed_fields:
                    continue
                if rule._applies_to_partner(partner) and rule._is_missing_on(partner):
                    errors.append(rule._get_error_message(partner))
        if errors:
            raise ValidationError("\n".join(errors))
