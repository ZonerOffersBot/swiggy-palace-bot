# Swiggy Food & Instamart API — Reference

Base URL: `http://localhost:8080` (or your deployment host).

All endpoints return JSON. The response envelope is:

```json
{
  "statusCode": 0,
  "statusMessage": "done successfully",
  "status": true,
  "data": { }
}
```

Errors return the HTTP status code and the same envelope with `status: false`:

```json
{ "statusCode": 400, "statusMessage": "Your cart is empty", "status": false, "data": null }
```

## Headers

| Header | Required | Notes |
|---|---|---|
| `deviceId` | recommended | UUID identifying the device. If absent, the server reads the `deviceId` cookie or issues a new one (`Set-Cookie`). |
| `Authorization` | optional | `Bearer <token>` returned by `/dapi/auth/verify`. Takes precedence over `deviceId`. |
| `Content-Type` | for POST | `application/json` |

---

## Food

### GET /dapi/restaurants/list/v5

Restaurant listing for a location. Paged.

| Query | Description |
|---|---|
| `lat`, `lng` | Latitude / longitude |
| `page_type` | `DESKTOP_WEB_LISTING` |
| `offset` | Value of `data.pageOffset.nextOffset` from the previous page. Omit for the first page. |

Response `data` contains `cards[]` (restaurant widgets) and `pageOffset.nextOffset`.

```json
{
  "statusCode": 0,
  "data": {
    "statusMessage": "done successfully",
    "cards": [ { "card": { "card": { "gridElements": { "infoWithStyle": { "items": [ "…" ] } } } } } ],
    "pageOffset": { "nextOffset": "CJhlELQ4KIDw7ZX1qb+TMTCnEzgE" }
  }
}
```

### GET /mapi/menu/pl

Full menu for one restaurant.

| Query | Description |
|---|---|
| `restaurantId` | Restaurant id from the listing |
| `page-type` | `REGULAR_MENU` |
| `complete-menu` | `true` |
| `lat`, `lng` | Location |
| `submitAction` | `ENTER` |

Response `data.cards` contains the restaurant info card and
`groupedCard.cardGroupMap.REGULAR.cards[].card.card.itemCards[].card.info` with the dishes
(`id`, `name`, `price` in paise, `imageId`, `description`, `itemAttribute.vegClassifier`,
`variantsV2`, `isBestseller`).

### GET /dapi/restaurants/search/v3

| Query | Description |
|---|---|
| `str` | Search term (name, cuisine or area) |
| `lat`, `lng` | Location |

```json
{
  "statusCode": 0,
  "data": {
    "query": "biryani",
    "total": 5,
    "searchResults": [
      { "type": "restaurant", "restaurant": { "id": "375041", "name": "Andhra Gunpowder", "…": "…" } }
    ]
  }
}
```

### GET /dapi/restaurants/search/suggest

| Query | Description |
|---|---|
| `str` | Prefix / substring |
| `lat`, `lng` | Location |

```json
{
  "statusCode": 0,
  "data": {
    "query": "biry",
    "suggestions": [
      { "text": "Biryani", "type": "CUISINE", "id": null },
      { "text": "Biryani By Kilo", "type": "RESTAURANT", "id": "…" }
    ]
  }
}
```

### GET /dapi/landing/PRE_SEARCH

Pre-search landing widgets. Query: `lat`, `lng`.

---

## Food cart

### GET /dapi/cart

Optional query `restaurantId` — when it does not match the cart's restaurant an empty cart is
returned (carts hold a single restaurant).

```json
{
  "statusCode": 0,
  "data": {
    "cart": {
      "restaurantId": "375041",
      "restaurantName": "Andhra Gunpowder",
      "items": [
        { "id": "78315519", "name": "Hyderabadi Chicken Dum Family Bucket Biryani", "price": 1099, "qty": 2, "image": "…", "meta": null, "veg": false }
      ],
      "itemCount": 2,
      "subtotal": 2198,
      "deliveryFee": 0,
      "platformFee": 7,
      "taxes": 109.9,
      "total": 2314.9
    }
  }
}
```

### POST /dapi/cart

Replaces the food cart. Prices are always taken from the menu, never from the request.

```json
{
  "restaurantId": "375041",
  "items": [ { "id": "78315519", "qty": 2 } ]
}
```

An empty `items` array clears the cart. Unknown item ids return `400`.

### DELETE /dapi/cart

Clears the food cart.

---

## Orders

### POST /dapi/order/place

Places the food cart as an order and clears the cart.

```json
{
  "customer": {
    "name": "Aarav Sharma",
    "phone": "9876543210",
    "address": "14, 4th Cross, Koramangala 5th Block, Bengaluru",
    "payment": "UPI"
  }
}
```

Response:

```json
{
  "statusCode": 0,
  "statusMessage": "Order placed successfully",
  "status": true,
  "data": {
    "order": {
      "id": "SW300637597",
      "deviceId": "…",
      "kind": "food",
      "status": "confirmed",
      "createdAt": 1798300220828,
      "items": [ { "id": "78315519", "name": "…", "price": 1099, "qty": 2 } ],
      "itemCount": 2,
      "restaurantId": "375041",
      "restaurantName": "Andhra Gunpowder",
      "customer": { "name": "Aarav Sharma", "phone": "9876543210", "address": "…", "payment": "UPI" },
      "pricing": { "subtotal": 2198, "deliveryFee": 0, "platformFee": 7, "taxes": 109.9, "total": 2314.9 },
      "subtotal": 2198,
      "deliveryFee": 0,
      "platformFee": 7,
      "taxes": 109.9,
      "total": 2314.9,
      "eta": "28-33 mins"
    }
  }
}
```

Pricing rules (food): delivery `₹29` under `₹199`, `₹19` under `₹499`, free above; platform fee
`₹7`; taxes 5% of subtotal.

### GET /dapi/order/list

Food orders for the device, newest first (max 50).

```json
{ "statusCode": 0, "data": { "orders": [ { "id": "SW300637597", "…": "…" } ] } }
```

### GET /dapi/order/{id}

Single order (food or Instamart) belonging to the device.

---

## Account

### POST /dapi/auth/otp

```json
{ "mobile": "9876543210" }
```

```json
{
  "statusCode": 0,
  "data": { "mobile": "9876543210", "resendAfter": 30, "otpLength": 6, "expiresIn": 300, "otp": "411320" }
}
```

The OTP is valid for 5 minutes. With `DEV_OTP_ECHO=0` the `otp` field is omitted (production);
integrate your SMS provider where the server prints `[auth] OTP for …`.

### POST /dapi/auth/verify

```json
{ "mobile": "9876543210", "otp": "411320", "name": "Aarav Sharma" }
```

```json
{
  "statusCode": 0,
  "data": {
    "token": "8f3c…",
    "mobile": "9876543210",
    "user": { "id": "U1A2B3C4D5E", "deviceId": "…", "mobile": "9876543210", "name": "Aarav Sharma", "createdAt": 1798300000000 }
  }
}
```

### GET /dapi/user/profile

Returns the user bound to the device / token.

### GET /dapi/address/v2/list

```json
{ "statusCode": 0, "data": { "addresses": [ { "id": "AD1234567", "label": "Home", "address": "…", "lat": null, "lng": null } ] } }
```

### POST /dapi/address/v2/add

```json
{ "label": "Home", "address": "14, 4th Cross, Koramangala 5th Block", "lat": 12.935, "lng": 77.624 }
```

Returns the updated address list.

---

## Instamart

### GET /api/instamart/home/v2

| Query | Description |
|---|---|
| `pageType` | `EXPLORE` |
| `lat`, `lng` | Location — the nearest city storefront is served |
| `clientId` | `INSTAMART-APP` |

```json
{
  "statusCode": 0,
  "data": {
    "statusMessage": "done successfully",
    "cards": [
      { "card": { "card": { "gridElements": { "infoWithStyle": { "info": [ "… banners …" ] } } } } },
      { "card": { "card": { "header": { "title": "Farm to Door" }, "gridElements": { "infoWithStyle": { "items": [ "… products …" ] } } } } }
    ]
  }
}
```

Each product item carries `displayName`, `brand`, `inStock`, and `variations[]` with
`skuId`, `spinId`, `quantityDescription`, `imageIds[]` and
`price: { mrp: { units }, offerPrice: { units }, unitLevelPrice, discountValue }` (units in rupees).

### POST /api/instamart/search/v2

```json
{ "query": "tomato" }
```

```json
{
  "statusCode": 0,
  "data": {
    "statusMessage": "done successfully",
    "total": 1,
    "cards": [
      {
        "card": {
          "card": {
            "id": "instamart-listing",
            "header": { "title": "Results for \"tomato\"", "subtitle": "", "query": "tomato" },
            "gridElements": { "infoWithStyle": { "viewType": "GRID", "items": [ "… product items …" ] } }
          }
        }
      }
    ]
  }
}
```

`cards[].card.card.gridElements.infoWithStyle.items` uses the same product shape as the home feed.

### GET /api/instamart/search/suggest-items/v2

Query: `query`. Returns `data.suggestions[] = { text, type: "PRODUCT", id }`.

### GET /api/instamart/category-listing/v2

- Without `categoryId`: returns `data.categories[] = { id, name, count }`.
- With `categoryId`: returns the same `cards` structure as search for that category.

### GET /api/instamart/collection/items

Query: `collectionId` (optional). Returns a product collection in the `cards` structure.

### GET /api/instamart/item/v2/{id}

`id` is a `skuId` or `spinId`. Returns `data.item` (product item) plus `data.skuId` / `data.spinId`.

### GET /api/instamart/im-footer

Query: `lat`, `lng`. Returns the Instamart footer links.

### GET /api/instamart/checkout/v2/cart

```json
{
  "statusCode": 0,
  "data": {
    "cart": {
      "items": [ { "id": "XMRVOLKZDC", "name": "Green Peas", "price": 28, "qty": 2, "image": "…", "meta": "Fruits and Vegetables · 500 g", "veg": null } ],
      "itemCount": 2,
      "subtotal": 56,
      "deliveryFee": 25,
      "platformFee": 4,
      "taxes": 2.8,
      "total": 87.8
    }
  }
}
```

### POST /api/instamart/checkout/v2/cart

```json
{ "items": [ { "skuId": "XMRVOLKZDC", "qty": 2 } ] }
```

Replaces the Instamart cart. Prices come from the catalogue.

### DELETE /api/instamart/checkout/v2/cart

Clears the Instamart cart.

### POST /api/instamart/checkout/v2/order

Places the Instamart cart. Same request body as `POST /dapi/order/place`.

Pricing (Instamart): delivery `₹25` under `₹199`, free above; handling fee `₹4`; taxes 5% of
subtotal. Order `kind` is `instamart`, `eta` is `12-18 mins`.

### GET /api/instamart/orders

Instamart orders for the device, newest first.

---

## Service

### GET /api/health

```json
{
  "statusCode": 0,
  "statusMessage": "done successfully",
  "status": true,
  "data": {
    "service": "swiggy-api",
    "version": "1.4.0",
    "status": "healthy",
    "time": 1798300200329,
    "catalog": { "restaurants": 26, "instamartProducts": 36 }
  }
}
```
