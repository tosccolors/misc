from odoo import models


class IrHttp(models.AbstractModel):
    _inherit = "ir.http"

    def session_info(self):
        result = super().session_info()
        # Only tells the web client whether to show the button, never the key.
        result["error_ai_analysis_enabled"] = bool(
            self.env.user.has_group("base.group_user")
            and self.env["error.ai.analyzer"]._get_param("api_key")
        )
        return result
