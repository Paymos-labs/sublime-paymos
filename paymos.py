"""Sublime Text 4 plugin for Paymos stablecoin payment development."""

from __future__ import annotations

import webbrowser

import sublime
import sublime_plugin

from .lib.paymos_core import sign_webhook, verify_webhook

SNIPPETS = {
    "TypeScript — Create Invoice": (
        'import { Paymos } from "@paymos/sdk";\n\n'
        'const paymos = new Paymos({\n'
        '  apiKey: process.env.PAYMOS_API_KEY!,\n'
        '  apiSecret: process.env.PAYMOS_API_SECRET!,\n'
        '});\n'
        'const invoice = await paymos.invoices.create({\n'
        '  projectId: process.env.PAYMOS_PROJECT_ID!,\n'
        '  amount: "49.00",\n'
        '  currency: "USD",\n'
        '  externalOrderId: "ORDER-1042",\n'
        '});\n'
        'console.log(invoice.paymentUrl);\n'
    ),
    "TypeScript — Verify Webhook": (
        'import { WebhookVerifier } from "@paymos/sdk";\n\n'
        'const verifier = new WebhookVerifier(process.env.PAYMOS_WEBHOOK_SECRET!);\n'
        'const event = verifier.constructEvent(signatureHeader, rawBody);\n'
        'console.log(event.eventType, event.eventId);\n'
    ),
    "Python — Create Invoice": (
        'from paymos import Paymos\n\n'
        'client = Paymos(api_key="pk_live_...", api_secret="sk_live_...")\n'
        'invoice = client.invoices.create(\n'
        '    project_id="prj_001",\n'
        '    amount="49.00",\n'
        '    currency="USD",\n'
        '    external_order_id="ORDER-1042",\n'
        ')\n'
        'print(invoice.payment_url)\n'
    ),
    "cURL — Create Hosted Invoice (HMAC-SHA256)": (
        '# Sign "{ts}\\nPOST\\n/v1/invoices\\n\\n{sha256_hex(body)}" with HMAC-SHA256 Base64\n'
        'curl -X POST https://api.paymos.io/v1/invoices \\\n'
        '  -H "Authorization: HMAC-SHA256 $PAYMOS_API_KEY:$PAYMOS_SIGNATURE" \\\n'
        '  -H "X-Request-Timestamp: $PAYMOS_TIMESTAMP" \\\n'
        '  -H "Content-Type: application/json" \\\n'
        '  -d \'{"project_id":"prj_001","amount":"49.00","currency":"USD","external_order_id":"ORDER-1042"}\'\n'
    ),
}


class PaymosSignWebhookCommand(sublime_plugin.TextCommand):
    """Generate a Paymos X-Webhook-Signature header for the selected body or buffer."""

    def run(self, edit):
        sel = self.view.sel()[0]
        raw_body = (
            self.view.substr(sel)
            if not sel.empty()
            else self.view.substr(sublime.Region(0, self.view.size()))
        )

        def on_secret(secret: str):
            if not secret.strip():
                return
            header = sign_webhook(raw_body, secret.strip())
            sublime.set_clipboard(header)
            sublime.status_message("Paymos: copied X-Webhook-Signature to clipboard")
            sublime.message_dialog(f"X-Webhook-Signature:\n\n{header}\n\n(Copied to clipboard)")

        self.view.window().show_input_panel("Paymos Webhook Secret:", "", on_secret, None, None)


class PaymosVerifyWebhookCommand(sublime_plugin.TextCommand):
    """Verify a Paymos X-Webhook-Signature header against the selected body or buffer."""

    def run(self, edit):
        sel = self.view.sel()[0]
        raw_body = (
            self.view.substr(sel)
            if not sel.empty()
            else self.view.substr(sublime.Region(0, self.view.size()))
        )
        window = self.view.window()

        def on_header(sig_header: str):
            if not sig_header.strip():
                return

            def on_secret(secret: str):
                ok = verify_webhook(raw_body, sig_header, secret)
                if ok:
                    sublime.status_message("Paymos: webhook signature VALID")
                    sublime.message_dialog("Paymos webhook signature is VALID.")
                else:
                    sublime.status_message("Paymos: webhook signature INVALID")
                    sublime.error_message("Paymos webhook signature is INVALID or expired.")

            window.show_input_panel("Paymos Webhook Secret:", "", on_secret, None, None)

        window.show_input_panel("X-Webhook-Signature header:", "", on_header, None, None)


class PaymosInsertSnippetCommand(sublime_plugin.TextCommand):
    """Insert a Paymos SDK or API code snippet at the cursor."""

    def run(self, edit):
        names = list(SNIPPETS.keys())

        def on_pick(idx: int):
            if idx < 0:
                return
            code = SNIPPETS[names[idx]]
            self.view.run_command("insert", {"characters": code})

        self.view.window().show_quick_panel(names, on_pick)


class PaymosOpenDocsCommand(sublime_plugin.ApplicationCommand):
    """Open the Paymos developer documentation in the default browser."""

    def run(self, url: str = "https://paymos.io/docs/overview"):
        webbrowser.open(url)
