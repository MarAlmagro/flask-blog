# API Reference

[← Back to README](../README.md)

---

## Table of Contents

- [General Information](#general-information)
- [Authentication](#authentication)
- [Rate Limiting](#rate-limiting)
- [Endpoints](#endpoints)
  - [POST /ai/summary](#post-aisummary)
  - [POST /ai/tags](#post-aitags)
  - [POST /ai/linkedin](#post-ailinkedin)
  - [POST /ai/twitter](#post-aitwitter)
- [AI Providers](#ai-providers)
- [Error Codes](#error-codes)
- [Swagger UI](#swagger-ui)

---

## General Information

The AI API provides JSON endpoints for automatically generating content from blog posts. All endpoints are under the `/ai/` prefix.

- **Base URL**: `http://localhost:5000/ai`
- **Format**: JSON (`Content-Type: application/json`)
- **Authentication**: User session (session cookie after OAuth login)
- **CSRF**: Exempt (AI endpoints do not require a CSRF token)

---

## Authentication

All endpoints require the user to be authenticated via session. The user must have signed in through Google OAuth before making API requests.

Additionally, each user can only access AI endpoints for **their own posts**. Attempting to access another user's post returns `403 Forbidden`.

---

## Rate Limiting

AI endpoints implement a **persistent rate limiting** system per user and per endpoint:

| Parameter | Value |
|-----------|-------|
| **Max requests** | 10 per window |
| **Time window** | 1 hour (3600 seconds) |
| **Persistence** | Database (`rate_limit` table) |
| **Granularity** | Per user and per endpoint |

### Behavior

1. Each user + endpoint combination has its own counter
2. When the limit is exceeded, `429 Too Many Requests` is returned with remaining time
3. The window resets automatically after expiration
4. The counter is incremented **after** a successful AI call

### Example response when the limit is exceeded

```json
{
  "error": "Rate limit exceeded. Try again in 45 minutes."
}
```

---

## Endpoints

### POST /ai/summary

Generates a 2-3 sentence summary of a post's content.

#### Request

```json
{
  "post_id": 1
}
```

| Field | Type | Required | Description |
|-------|------|:--------:|-------------|
| `post_id` | integer | Yes | ID of the post to summarize |

#### Response — Success (200)

```json
{
  "summary": "This article explores the fundamentals of Flask...",
  "cached": false
}
```

| Field | Type | Description |
|-------|------|-------------|
| `summary` | string | Generated summary text |
| `cached` | boolean | `true` if the result comes from cache |

#### Caching

- The summary is stored in the post's `summary_cached` field
- Subsequent requests return the cached result without consuming the AI API
- To regenerate, the cache must be cleared manually from the database

---

### POST /ai/tags

Generates 3-5 relevant tag suggestions for a post.

#### Request

```json
{
  "post_id": 1
}
```

| Field | Type | Required | Description |
|-------|------|:--------:|-------------|
| `post_id` | integer | Yes | ID of the post to generate tags for |

#### Response — Success (200)

```json
{
  "tags": "Python, Flask, Web Development, Tutorial, API",
  "cached": false
}
```

| Field | Type | Description |
|-------|------|-------------|
| `tags` | string | Comma-separated suggested tags |
| `cached` | boolean | `true` if the result comes from cache |

#### Caching

- Suggestions are stored in the post's `ai_tags_cached` field
- Same caching behavior as the summary endpoint

---

### POST /ai/linkedin

Converts a post's content into a format optimized for LinkedIn.

#### Request

```json
{
  "post_id": 1
}
```

| Field | Type | Required | Description |
|-------|------|:--------:|-------------|
| `post_id` | integer | Yes | ID of the post to convert |

#### Response — Success (200)

```json
{
  "linkedin": "🚀 Excited to share my latest insights on Flask development...\n\n#Flask #Python #WebDev"
}
```

| Field | Type | Description |
|-------|------|-------------|
| `linkedin` | string | LinkedIn-formatted content |

#### Persistence

- Generated content is saved in the `social_post` table with `platform = "linkedin"`
- If a social post already exists for that post and platform, it is updated
- **No read cache**: each request generates new content

---

### POST /ai/twitter

Converts a post's content into a Twitter thread format.

#### Request

```json
{
  "post_id": 1
}
```

| Field | Type | Required | Description |
|-------|------|:--------:|-------------|
| `post_id` | integer | Yes | ID of the post to convert |

#### Response — Success (200)

```json
{
  "twitter": "1/ 🧵 Thread: Getting Started with Flask\n\n2/ Flask is a lightweight framework...\n\n3/ Key features include..."
}
```

| Field | Type | Description |
|-------|------|-------------|
| `twitter` | string | Twitter thread content |

#### Persistence

- Same behavior as the LinkedIn endpoint
- Saved in `social_post` with `platform = "twitter"`

---

## AI Providers

The application supports two AI providers with **automatic fallback**:

### Priority Order

1. **OpenAI** (GPT-3.5 Turbo) — Tried first
2. **Google Gemini** (Gemini Pro) — Used if OpenAI is not configured or fails

### Configuration

| Environment Variable | Provider | Required |
|---------------------|----------|:--------:|
| `OPENAI_API_KEY` | OpenAI GPT-3.5 Turbo | No* |
| `GEMINI_API_KEY` | Google Gemini Pro | No* |

> *At least one of the two keys must be configured for AI features to work.

### Generation Parameters (OpenAI)

| Parameter | Value |
|-----------|-------|
| Model | `gpt-3.5-turbo` |
| Max tokens | 500 |
| Temperature | 0.7 |

### Fallback Behavior

```
Request → Try OpenAI
            ├─ Success → Return result
            └─ Failure/Not configured → Try Gemini
                                          ├─ Success → Return result
                                          └─ Failure → Error 500 or 503
```

- If no API key is configured → `503 Service Unavailable`
- If both providers fail with errors → `500 Internal Server Error`

---

## Error Codes

All endpoints may return the following error responses:

| Code | Meaning | Example Response |
|------|---------|-----------------|
| **400** | Invalid request (missing `post_id`) | `{"error": "post_id required"}` |
| **403** | Access denied (another user's post) | `{"error": "Access denied"}` |
| **404** | Post not found | `{"error": "Post not found"}` |
| **429** | Rate limit exceeded | `{"error": "Rate limit exceeded. Try again in 45 minutes."}` |
| **500** | AI provider error | `{"error": "AI service error: OpenAI API error: ..."}` |
| **503** | AI API not configured | `{"error": "AI service not configured. Please contact administrator."}` |

### Exception Hierarchy

```
AIServiceError (base)
├── MissingAPIKeyError   → 503
├── RateLimitExceededError → 429
└── AIProviderError      → 500
```

---

## Swagger UI

Interactive API documentation is available at:

```
http://localhost:5000/api/docs/
```

### Features

- **Explore endpoints**: Lists all endpoints with detailed descriptions
- **Try requests**: Send real requests from the browser
- **View schemas**: Request/response formats with examples
- **OpenAPI specification**: Available at `/apispec.json`

> **Note**: To test endpoints from Swagger UI, you must be authenticated (signed in via OAuth in another tab of the same browser).

---

[← Development Guide](development.md) | [Back to README](../README.md) | [Architecture →](architecture.md)
