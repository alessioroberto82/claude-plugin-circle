# Architecture: Donation page

## System Overview

A public donation page, a small backend and a staff console. Card payments run through a payment provider. The backend learns the outcome from the provider's webhook.

```mermaid
graph TD
    V["Visitor's browser"] --> P["Donation page"]
    V --> Y["Payment provider"]
    P --> B["Backend"]
    Y --> B
    S["Staff console"] --> B
    B --> D["PostgreSQL"]
```

## Component Architecture

### Donation page
- **Responsibility**: Form for amount, name and email; card entry.
- **Interface**: The card fields are the payment provider's hosted fields, in the provider's own frames. Card numbers go from the browser to the provider and never reach the charity's servers (NFR-1).
- **Key in the page**: the page's source contains the provider's publishable key. This key is public by design: it can only start a payment to the charity's account.

### Backend
- **Responsibility**: Creates payment intents, receives the webhook, stores donations, sends receipts.
- **Interface**:
  - `POST /donations` (public, no login): amount between 1 and 5,000, name, email. Creates a payment intent with the provider and returns its client secret for this one payment.
  - `POST /webhooks/payments` (public, no login): called by the payment provider.
  - `GET /receipts/{token}` (public, no login): the receipt as PDF.
  - `/admin/*`: staff console routes.

### Webhook handling
- The provider signs each call with HMAC-SHA256 over the timestamp and the raw body. The backend recomputes the signature with the webhook secret, compares in constant time and rejects a timestamp older than five minutes.
- Each event id is stored; a repeated id is answered 200 and ignored.
- A call without a valid signature answers 400 and changes nothing. The amount and status are taken from the provider's API by event id, not from the body.

### Receipts
- The token in `GET /receipts/{token}` is 128 random bits from a cryptographic generator, stored hashed, valid for 30 days. The receipt shows name, amount and date, no address and no card details.

### Staff console
- **Responsibility**: List donations; refund.
- **Interface**: Company single sign-on with two-factor authentication; group `fundraising`. **Refunds move money out (critical function)**: a refund needs a second staff member's approval and goes back to the original card only. Both staff ids are logged.

## Data Model

- `donations(id uuid, name, email, amount, provider_payment_id, status)`
- `events(provider_event_id, received_at)`
- `receipts(token_hash, donation_id, expires_at)`

No card numbers, expiry dates or security codes are stored or logged.

## Security Considerations

- **Transport**: HTTPS only, with HSTS.
- **Donation form**: 10 requests a minute per IP address; after three declined payments from one address in an hour, a CAPTCHA is required. This limits card testing.
- **Injection**: all queries are parameterized. Names are escaped on output and in the PDF.
- **Headers**: Content-Security-Policy that allows scripts and frames only from the charity's origin and the payment provider.
- **CSRF**: the staff console's state-changing requests need the per-session token.
- **Secrets**: the provider's secret key and the webhook secret come from the platform's secret store. Only the publishable key is in the page.
- **Logging**: webhook rejections, refunds and staff sign-in.
- **Retention**: donor names and emails are deleted after seven years, as tax law requires.

## Error Handling Strategy

Errors return a generic message and a request id. Provider errors are logged without card data.
