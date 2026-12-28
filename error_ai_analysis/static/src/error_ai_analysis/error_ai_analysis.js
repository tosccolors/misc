/** @odoo-module **/

import { browser } from "@web/core/browser/browser";
import {
    ErrorDialog,
    RedirectWarningDialog,
    WarningDialog,
} from "@web/core/errors/error_dialogs";
import { useService } from "@web/core/utils/hooks";
import { session } from "@web/session";

import { Component, useState } from "@odoo/owl";

// Access errors are deliberate and solved by granting rights, not by analysis.
const EXCLUDED_EXCEPTIONS = ["odoo.exceptions.AccessError", "odoo.exceptions.AccessDenied"];

export class ErrorAiAnalysis extends Component {
    setup() {
        this.rpc = useService("rpc");
        this.actionService = useService("action");
        this.state = useState({
            status: "idle", // idle | loading | done | failed
            analysis: null,
            error: "",
            support: {},
            copied: false,
        });
    }

    get isVisible() {
        const { exceptionName } = this.props.errorProps;
        // WarningDialog also shows plain onchange warnings: those have no exception name.
        return Boolean(
            session.error_ai_analysis_enabled &&
                (this.props.technical || exceptionName) &&
                !EXCLUDED_EXCEPTIONS.includes(exceptionName)
        );
    }

    get showSupport() {
        const { status, analysis } = this.state;
        return status === "failed" || (status === "done" && !analysis.user_can_solve);
    }

    get errorDetails() {
        const { data, exceptionName, message, name, traceback } = this.props.errorProps;
        const controller = this.actionService.currentController;
        const action = (controller && controller.action) || {};
        return {
            error_name: exceptionName || name || "",
            message: String((data && data.message) || message || ""),
            traceback: String((data && data.debug) || traceback || "")
                .split(browser.location.origin)
                .join(""),
            model: action.res_model || "",
            action_name: action.name || "",
            view_type: (controller && controller.view && controller.view.type) || "",
        };
    }

    async analyze() {
        this.state.status = "loading";
        try {
            const result = await this.rpc("/error_ai_analysis/analyze", this.errorDetails, {
                silent: true,
            });
            this.state.support = result.support;
            this.state.analysis = result.analysis || null;
            this.state.error = result.error || "";
            this.state.status = result.analysis ? "done" : "failed";
        } catch (_error) {
            // Never open an error dialog about the error dialog.
            this.state.error = this.env._t("The AI analysis is currently unavailable.");
            this.state.status = "failed";
        }
    }

    async copyForSupport() {
        const { error_name, message, traceback, action_name, model } = this.errorDetails;
        const analysis = this.state.analysis || {};
        const text = [
            `${error_name}\n${message}`,
            `${action_name} (${model})`,
            analysis.explanation,
            analysis.technical_cause,
            analysis.technical_fix,
            traceback,
        ];
        try {
            await browser.navigator.clipboard.writeText(text.filter(Boolean).join("\n\n"));
            this.state.copied = true;
        } catch (_error) {
            // The clipboard needs HTTPS and permission; the text stays selectable.
            this.state.copied = false;
        }
    }
}
ErrorAiAnalysis.template = "error_ai_analysis.ErrorAiAnalysis";
ErrorAiAnalysis.props = {
    errorProps: Object,
    technical: { type: Boolean, optional: true },
};

for (const dialog of [ErrorDialog, WarningDialog, RedirectWarningDialog]) {
    dialog.components = { ...dialog.components, ErrorAiAnalysis };
}
