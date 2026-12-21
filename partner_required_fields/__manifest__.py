# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Partner Required Fields",
    "summary": "Configure which contact fields are required for individuals "
    "and companies",
    "version": "16.0.1.0.0",
    "category": "Contacts",
    "author": "The Open Source Company (TOSC)",
    "website": "https://tosc.nl",
    "license": "AGPL-3",
    "depends": ["contacts"],
    "data": [
        "security/security.xml",
        "security/ir.model.access.csv",
        "views/partner_required_field_views.xml",
    ],
    "installable": True,
    "application": False,
}
