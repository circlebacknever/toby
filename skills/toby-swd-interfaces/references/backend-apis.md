# Backend APIs

## REST search endpoint

A `GET /api/users` with eleven query parameters needs a ten-sentence comment defining allowed ranges, offsets, and legacy rules. Accept one filter object in the request and keep defaults and validation on the server:

```http
GET /api/users?filter=<url-encoded JSON>&page_token=...&page_size=50
```

> Lists users matching the filter, which combines optional fields with AND. Each response returns an opaque token for the next page. The default page size is 50, up to a maximum of 200. An expired page token returns a distinct status that tells the caller to restart paging.

The filter schema defines each field and can evolve independently of the endpoint. An opaque token lets the server change its paging strategy without exposing it to clients. Preserve any tokens that the server still accepts. If the filter can exceed URL length limits, accept the same object in `POST /api/users/search`. Check the cache behavior before relying on a browser or CDN to cache that response.

## Command and result objects

```java
Order placeOrder(UUID userId, List<LineItem> items, Address shipTo, Address billTo,
                 PaymentMethodId pm, String couponCode, boolean giftWrap,
                 String giftMessage, boolean skipTaxValidation, IdempotencyKey key);
```

This ten-argument signature requires callers to pass `null` and `false` for unused options. Group the input into a command record and return a sealed result:

```java
public sealed interface PlaceOrderResult {
    record Accepted(OrderId orderId) implements PlaceOrderResult {}
    record OutOfStock(List<Sku> unavailable) implements PlaceOrderResult {}
}

/**
 * Reserves available stock and durably accepts the order for payment.
 * Accepted means payment is pending. Read order status for capture or decline.
 * Repeating the same request with its IdempotencyKey returns the original result.
 */
PlaceOrderResult placeOrder(PlaceOrderCommand cmd);
```

Remove the `skipTaxValidation` flag and read tax-exemption status from the user's organization inside `placeOrder`.

Write the order, stock reservation, and payment intent in one database transaction. A worker processes the intent with the provider's idempotency mechanism and updates order status. An external payment and a database commit don't form one atomic operation. The interface must state the pending state and how callers observe completion (`toby-swd-hardening`'s `references/messages.md`).

## Go consumer interface

```go
// billing/invoicer.go declares only the method it calls.
type userDirectory interface {
    BillingContact(ctx context.Context, orgID OrgID) (Contact, error)
}
```

Each consumer declares an interface with the methods it calls. One `users.Service` can satisfy all those interfaces. Each consumer depends only on the methods it uses.

## gRPC messages

An `UpdateUser` RPC with 25 optional fields needs a long comment explaining `field_mask` rules and hidden side effects. Give each business action its own RPC and describe its side effects in its comment:

```protobuf
service UserService {
  // Changes the user's primary email and sends a verification link to the new address.
  rpc ChangeEmail(ChangeEmailRequest) returns (ChangeEmailResponse);
  // Deactivates the user, revokes all active sessions, and records an audit entry.
  rpc DeactivateUser(DeactivateUserRequest) returns (DeactivateUserResponse);
}
```
