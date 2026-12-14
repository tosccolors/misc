from odoo import _, api, fields, models
from odoo.osv import expression
from odoo.tools import is_html_empty

# Field types that cannot meaningfully be "required" or cannot be edited in the form.
UNSUPPORTED_TTYPES = [
    "boolean",
    "binary",
    "reference",
    "many2one_reference",
    "properties",
    "properties_definition",
    "json",
]
# Numeric fields always hold a value (0), so Odoo considers them always filled.
NUMERIC_TTYPES = ("integer", "float", "monetary")


class PartnerRequiredField(models.Model):
    _name = "partner.required.field"
    _description = "Partner Required Field Rule"
    _order = "applies_to, sequence, id"
    _rec_name = "field_id"

    sequence = fields.Integer(default=10)
    active = fields.Boolean(default=True)
    applies_to = fields.Selection(
        selection=[("person", "Individual"), ("company", "Company")],
        required=True,
        default="person",
        help="Type of contact this rule applies to.",
    )
    field_id = fields.Many2one(
        comodel_name="ir.model.fields",
        string="Field",
        required=True,
        ondelete="cascade",
        domain=(
            "[('model', '=', 'res.partner'), ('store', '=', True), "
            "('readonly', '=', False), ('ttype', 'not in', %s)]" % UNSUPPORTED_TTYPES
        ),
    )
    field_name = fields.Char(related="field_id.name", string="Technical Name")
    field_type = fields.Selection(related="field_id.ttype", string="Field Type")
    include_child_contacts = fields.Boolean(
        string="Also for Child Contacts",
        help="If set, the field is also required for contacts and addresses "
        "linked to a parent company (invoice/delivery addresses, employees). "
        "By default only main contacts are checked.",
    )
    enforce_server_side = fields.Boolean(
        string="Enforce Everywhere",
        help="By default the field is only required in the contact form. "
        "If set, it is also checked on every save: imports, API, website, "
        "portal and other modules. Users in the group "
        "'Bypass Partner Required Fields' are exempt.",
    )
    message = fields.Char(
        string="Error Message",
        translate=True,
        help="Optional message shown when the field is missing (server-side check only).",
    )
    on_form_view = fields.Boolean(
        string="On Form",
        compute="_compute_on_form_view",
        help="Whether the field is present on the contact form. "
        "If not, users cannot fill it in from the form.",
    )

    _sql_constraints = [
        (
            "field_applies_to_uniq",
            "unique(field_id, applies_to)",
            "There is already a rule for this field and contact type.",
        ),
    ]

    @api.depends("field_id")
    def _compute_on_form_view(self):
        names = self.env["res.partner"]._prf_get_form_field_names()
        for rule in self:
            rule.on_form_view = rule.field_id.name in names

    # ------------------------------------------------------------------
    # CRUD: views are cached, so flush them whenever the configuration changes
    # ------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        self.clear_caches()
        return records

    def write(self, vals):
        res = super().write(vals)
        self.clear_caches()
        return res

    def unlink(self):
        res = super().unlink()
        self.clear_caches()
        return res

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    def _get_form_domain(self):
        """Domain (evaluated by the web client) for when the field is required."""
        self.ensure_one()
        domain = [("is_company", "=", self.applies_to == "company")]
        if not self.include_child_contacts:
            domain = expression.AND([domain, [("parent_id", "=", False)]])
        return domain

    def _applies_to_partner(self, partner):
        self.ensure_one()
        if partner.is_company != (self.applies_to == "company"):
            return False
        if not self.include_child_contacts and partner.parent_id:
            return False
        return True

    def _is_missing_on(self, partner):
        self.ensure_one()
        ttype = self.field_id.ttype
        if ttype in NUMERIC_TTYPES:
            return False
        value = partner[self.field_id.name]
        if ttype == "html":
            return is_html_empty(value)
        if isinstance(value, str):
            return not value.strip()
        return not value

    def _get_error_message(self, partner):
        self.ensure_one()
        if self.message:
            return "%s: %s" % (partner.display_name, self.message)
        partner_type = dict(self._fields["applies_to"]._description_selection(self.env))[
            self.applies_to
        ]
        return _(
            '%(partner)s: the field "%(field)s" is required for %(type)s contacts.',
            partner=partner.display_name or _("New contact"),
            field=self.field_id.field_description,
            type=partner_type.lower(),
        )
