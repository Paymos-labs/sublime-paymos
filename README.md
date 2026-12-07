# Paymos for Sublime Text

Official Sublime Text 4 developer toolkit for the [Paymos](https://paymos.io) crypto payment gateway API — accept 4 stablecoins (USDT, USDC, USD1, DAI) and gold-backed XAUT across 13 mainnet networks for deposits (11 networks for withdrawals).

## Features

- **Paymos: Sign Webhook Payload (`X-Webhook-Signature`)** — Generate a valid `t=<unix>,v1=<hmac_sha256>` header for the current selection or buffer and copy it to your clipboard.
- **Paymos: Verify Webhook Signature** — Constant-time HMAC-SHA256 verification supporting dual-secret (`v1`) rotation and 300-second replay timestamp tolerance.
- **Paymos: Insert API / SDK Snippet** — Quick-insert TypeScript, Python, and cURL templates for invoice creation and webhook verification.
- **Paymos: Open Developer / MCP Documentation** — Jump straight to Paymos API and MCP docs from the Command Palette.

## Installation

Install via [Package Control](https://packagecontrol.io):

1. Open Command Palette (`Ctrl+Shift+P` / `Cmd+Shift+P`).
2. Run **Package Control: Install Package**.
3. Search for **Paymos**.

## Documentation & Links

- [Paymos Website](https://paymos.io)
- [API & SDK Documentation](https://paymos.io/docs/overview)
- [MCP Server Documentation](https://paymos.io/docs/mcp)

## License

MIT — see [LICENSE](LICENSE).
