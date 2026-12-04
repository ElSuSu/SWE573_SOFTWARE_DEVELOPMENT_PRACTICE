# Final API usage scenarios

[Swagger UI](https://indigenouscraft-swe573.onrender.com/docs) · [OpenAPI](https://indigenouscraft-swe573.onrender.com/openapi.json)

Set `BASE_URL` to the deployed URL or an isolated instance. Use test credentials to obtain a bearer token and substitute disposable craft and contribution IDs. Response bodies below illustrate the documented response shapes. IDs are examples.

## Save a multipart draft

**POST `/api/v1/products`** saves an incomplete contribution with independent named parts for later editing and publication.

```bash
curl -sS -X POST "$BASE_URL/api/v1/products" \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  --data '{
    "name": "Chess set draft",
    "product_type_id": 1,
    "status": "draft",
    "description_mode": "parts",
    "parts": [{"name":"Board"},{"name":"Pieces"}]
  }'
```

HTTP 201

```json
{
  "id": 101,
  "status": "draft"
}
```

The owner can reopen the draft through My Products. Unauthenticated detail requests for the draft return HTTP 404. [Implementation](../backend/products.py) · [Lifecycle tests](../backend/tests/test_auth_products.py)

## Add a community story

**POST `/api/v1/products/{product_id}/contributions`** lets a signed-in contributor add their own story to a published craft. Community contributions were added after the MVP.

```bash
curl -sS -X POST "$BASE_URL/api/v1/products/$CRAFT_ID/contributions" \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  --data '{
    "kind": "story",
    "body": "My family used a similar board at gatherings."
  }'
```

HTTP 201

```json
{
  "id": 32
}
```

[Implementation](../backend/contributions.py) · [Feature evidence](https://github.com/ElSuSu/SWE573_SOFTWARE_DEVELOPMENT_PRACTICE/issues/51)

## Report a community contribution

**POST `/api/v1/moderation/reports`** sends another contributor’s story to the admin queue for review. Reporting community contributions was added after the MVP.

```bash
curl -sS -X POST "$BASE_URL/api/v1/moderation/reports" \
  -H "Authorization: Bearer $REVIEWER_TOKEN" \
  -H 'Content-Type: application/json' \
  --data "{
    \"subject_type\": \"contribution\",
    \"subject_id\": $CONTRIBUTION_ID,
    \"reason\": \"Please review attribution for this test story.\"
  }"
```

HTTP 201

```json
{
  "id": 43,
  "status": "pending"
}
```

The reporter must use a different account from the story author. Use a disposable story during the demo. [Implementation](../backend/moderation.py) · [Moderation tests](../backend/tests/test_moderation.py)
