# Architecture: Parcel pickup notifications

## System Overview

Lockers report deliveries to a backend. The backend stores the parcel, sends a text message through an SMS provider and serves a public pickup page. Support staff use an internal console.

```mermaid
graph TD
    L["Locker"] --> A["Backend API"]
    A --> D["PostgreSQL"]
    A --> S["SMS provider"]
    R["Recipient's phone"] --> P["Pickup page"]
    P --> A
    C["Support console"] --> A
```

## Component Architecture

### Backend API
- **Responsibility**: Receives deliveries, stores parcels, creates pickup codes, serves the pickup page's data.
- **Dependencies**: PostgreSQL, SMS provider.
- **Interface**: `POST /deliveries` (lockers), `GET /p/{parcel_id}` (pickup page), `GET /support/parcels`, `POST /support/parcels/{parcel_id}/resend` (console).

### Lockers
- **Responsibility**: Report a delivery and check a pickup code typed on the keypad.
- **Interface**: Each locker has its own client certificate; `POST /deliveries` requires mutual TLS.

### Pickup page
- **Responsibility**: Shows the recipient's name, the locker's address and the six-digit pickup code.
- **Interface**: `https://pickup.example/p/{parcel_id}`, the link in the text message. No sign-in (FR-3).

### Support console
- **Responsibility**: Search parcels, resend a message.
- **Interface**: Internal network only, company single sign-on, role `support`. Every lookup is logged with the staff id.

## Data Model

- `parcels(parcel_id bigserial, recipient_name, phone, locker_id, pickup_code, delivered_at, collected_at)`
- `parcel_id` is the primary key, assigned by the database in delivery order. It is short, which keeps the text message within one SMS segment.
- `pickup_code` is six random digits from a cryptographic generator. A compartment locks for 15 minutes after five wrong codes.

Rows are deleted 30 days after collection.

## Security Considerations

- **Transport**: HTTPS only, with HSTS. Lockers use mutual TLS.
- **Pickup page**: served with `Cache-Control: no-store` and `noindex`, so that the page is not kept by browsers or search engines. The page is rate limited to 300 requests a minute per IP address, to stay usable behind shared mobile gateways.
- **Injection**: all queries are parameterized; the recipient's name is escaped on output.
- **Secrets**: the SMS provider's key and the database password come from the platform's secret store.
- **Support console**: single sign-on with two-factor authentication; lookups are logged.
- **SMS provider**: receives the phone number and the link only, never the pickup code.

## Error Handling Strategy

An unknown `parcel_id` answers 404. Errors return a generic message and a request id.
