# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "Error AI Analysis",
    "summary": "Let users have Claude explain validation and server errors",
    "version": "16.0.1.0.0",
    "category": "Tools",
    "author": "The Open Source Company (TOSC)",
    "website": "https://tosc.nl",
    "license": "AGPL-3",
    "depends": ["web", "base_setup"],
    "external_dependencies": {"python": ["anthropic"]},
    "data": ["views/res_config_settings_views.xml"],
    "assets": {
        "web.assets_backend": [
            "error_ai_analysis/static/src/error_ai_analysis/*",
        ],
    },
    "installable": True,
    "application": False,
}
