# Puzzle Book Storefront

A responsive static website for an English-language collection of hand-drawn puzzle and activity books.

## Preview

Open `index.html` directly, or run a local static server:

```powershell
python -m http.server 5500
```

Then visit `http://localhost:5500`.

## Integrations to replace

- Free-pack form: update `FORMS_ENDPOINT` in `script.js` with a MailerLite, Brevo, or ConvertKit form endpoint.
- PDF purchase links: replace `https://payhip.com/your-shop` placeholders in `index.html`.
- Paperback links: replace `https://amazon.com/your-book-placeholder` placeholders in `index.html`.
- Privacy and Terms: review `privacy.html` and `terms.html` with the store owner's legal details.

All lead-magnet and purchase links are intentionally editable placeholders.
