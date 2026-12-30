# Architecture: Loyalty points

## System Overview

One API serves the customers' mobile app and the staff console. Customers sign in with the chain's customer identity service. Staff sign in through a gateway in front of the staff console.

```mermaid
graph TD
    M["Mobile app"] --> A["Loyalty API"]
    C["Staff console"] --> G["Staff gateway"]
    G --> A
    A --> D["PostgreSQL"]
```

## Component Architecture

### Loyalty API
- **Responsibility**: Points, purchases, vouchers, staff corrections, export.
- **Dependencies**: PostgreSQL, customer identity service.
- **Interface**:
  - Customer routes under `/me`: `GET /me/points`, `GET /me/purchases`, `POST /me/vouchers`. They require a bearer token of the customer identity service (OpenID Connect, authorization code flow with PKCE). The API validates signature, issuer, audience and expiry, and reads and writes only the rows of the token's subject.
  - Staff routes under `/staff`: `GET /staff/customers?email=`, `POST /staff/customers/{id}/points`, `GET /staff/export`. The API does not handle staff sign-in. It authorizes these routes on the `X-Staff-Role` header: `shop` may search and correct points, `marketing` may also export.

### Staff gateway
- **Responsibility**: Single sign-on with two-factor authentication for the staff console. After sign-in it forwards the console's requests to the Loyalty API.
- **Interface**: Removes any `X-Staff-Role` and `X-Staff-Id` header that arrives from the browser, then sets both from the signed-in employee's directory groups. Sessions last 8 hours.

### Mobile app
- **Responsibility**: Sign-in, points, vouchers.
- **Interface**: Keeps the tokens in the platform's secure storage. Refresh tokens rotate on use.

## Data Model

- `customers(id uuid, name, email, points)`
- `purchases(id uuid, customer_id, shop_id, amount, points, at)`
- `corrections(id uuid, customer_id, staff_id, delta, reason, at)`: every staff correction, with the `X-Staff-Id` of the request.
- `vouchers(code, customer_id, value, redeemed_at)`: codes are 16 random characters from a cryptographic generator, single use.

## Deployment

| Part | Where | Reached at |
|---|---|---|
| Loyalty API | Two containers behind the cloud load balancer | `https://api.loyalty.example` |
| Staff gateway and console | One container | `https://staff.loyalty.example` |
| PostgreSQL | Managed service, private network | from the API only |

The Loyalty API has one hostname. The mobile app and the staff gateway both call `https://api.loyalty.example`, so that one certificate, one firewall policy and one set of dashboards cover all traffic. The load balancer passes request headers through unchanged and adds `X-Forwarded-For`.

## Security Considerations

- **Transport**: HTTPS only, with HSTS.
- **Customer authorization**: every `/me` handler takes the customer id from the token, never from the request.
- **Injection**: all queries are parameterized, including the email search.
- **Rate limit**: 120 requests a minute per token on `/me`; 20 voucher requests a day per customer.
- **Export**: at most one export an hour; each export is logged with the staff id.
- **Secrets**: the database password comes from the platform's secret store.
- **Logging**: sign-in failures, corrections and exports.

## Error Handling Strategy

Errors return a generic message and a request id.
