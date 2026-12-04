# Bestelpagina's (vangnet)

Kopie van twee velden uit Squarespace → Code-injectie, voor als ze per ongeluk gewist worden.

- `order-status-page.html` → veld **Order Status Page**: Sendcloud-pakketpuntkaart, mz-sendcloud-css, mz-sendcloud-auto, mz-track-carriers en mz-plausible-bestelling.
- `order-confirmation-page.html` → veld **Order Confirmation Page**: mz-plausible-bestelling.

Het Sendcloud-wachtwoord staat hier NIET in (dit project is openbaar). Op de plek staat `__SENDCLOUD_WACHTWOORD__`.
Het echte wachtwoord staat in de Squarespace-browser onder localStorage `mz-gouden-bestelpaginas`, of haal de code opnieuw op in Sendcloud (Squarespace-koppeling).

Terugzetten: alleen via de editor op /config/pages/code-injection (cm.setValue op editor 4 = Order Confirmation, 5 = Order Status, daarna Save). Nooit via SaveInjectionSettings: dat wist deze velden.

Stand: 4 december 2026.
