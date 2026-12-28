from odoo import _, http
from odoo.exceptions import AccessError
from odoo.http import request


class ErrorAiAnalysisController(http.Controller):
    @http.route("/error_ai_analysis/analyze", type="json", auth="user")
    def analyze(
        self,
        error_name=None,
        message=None,
        traceback=None,
        model=None,
        action_name=None,
        view_type=None,
    ):
        if not request.env.user.has_group("base.group_user"):
            raise AccessError(_("Only internal users can analyse errors."))
        return request.env["error.ai.analyzer"]._analyze(
            {
                "error_name": error_name,
                "message": message,
                "traceback": traceback,
                "model": model,
                "action_name": action_name,
                "view_type": view_type,
            }
        )
