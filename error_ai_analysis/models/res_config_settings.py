from odoo import fields, models

from .error_ai_analyzer import DEFAULT_MODEL


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    error_ai_api_key = fields.Char(
        string="Claude API key",
        config_parameter="error_ai_analysis.api_key",
    )
    error_ai_model = fields.Selection(
        [
            ("claude-opus-5-6", "Claude Opus 5.6"),
            ("claude-sonnet-5-6", "Claude Sonnet 5.6"),
            ("claude-haiku-5-5", "Claude Haiku 5.5"),
        ],
        string="Claude model",
        default=DEFAULT_MODEL,
        config_parameter="error_ai_analysis.model",
    )
    error_ai_support_email = fields.Char(
        string="Support email",
        config_parameter="error_ai_analysis.support_email",
    )
    error_ai_support_phone = fields.Char(
        string="Support phone",
        config_parameter="error_ai_analysis.support_phone",
    )
    error_ai_support_url = fields.Char(
        string="Support website",
        config_parameter="error_ai_analysis.support_url",
    )
