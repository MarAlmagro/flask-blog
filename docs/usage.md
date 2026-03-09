# Usage Guide

[← Back to README](../README.md)

---

## Table of Contents

- [Authentication](#authentication)
- [Post Management](#post-management)
- [Tagging System](#tagging-system)
- [AI Features](#ai-features)
- [API Documentation (Swagger)](#api-documentation-swagger)
- [Navigation & Pages](#navigation--pages)

---

## Authentication

The application uses **Google OAuth 2.0** for user authentication. There is no password-based registration; access is managed entirely through Google accounts.

### Sign In

1. Go to `http://localhost:5000`
2. Click the **Sign in with Google** button
3. Select your Google account and authorize the application
4. You will be automatically redirected to the application, already authenticated

### Sign Out

- Click **Sign out** in the navigation bar

### User Data

On first login, a profile is automatically created with:

- **Name**: Full name from your Google account
- **Email**: Google email address
- **Avatar**: Google profile picture

---

## Post Management

### Create a Post

1. Sign in to the application
2. Click **New Post** (or navigate to `/posts/new`)
3. Fill in the fields:
   - **Title**: Article title
   - **Content**: Write content in **Markdown** format
   - **Tags**: Add tags to categorize the post
4. Choose:
   - **Save as draft**: The post will not be publicly visible
   - **Publish**: The post will be visible to all users

### Markdown Support

The editor supports full Markdown. Examples:

```markdown
# Main heading
## Subheading

**Bold text** and *italic text*

- List item
- Another item

1. Numbered list
2. Second item

[Link](https://example.com)

![Image](https://example.com/image.png)

`inline code`

​```python
# Code block with syntax highlighting
def hello():
    print("Hello, World!")
​```

> Blockquote or note

| Column 1  | Column 2  |
|-----------|-----------|
| Data 1    | Data 2    |
```

Markdown content is automatically converted to HTML when the post is saved.

### Edit a Post

1. Navigate to the post you want to edit
2. Click **Edit** (only available if you are the author)
3. Modify the content
4. Save changes

### Drafts and Publishing

- **Drafts**: Only visible to the author. Allows working on content without publishing.
- **Publish**: Makes the post visible to all users.
- A published post can be reverted back to draft status.

### Friendly URLs (Slugs)

Each post automatically generates a friendly URL based on the title:

- Title: "Getting Started with Flask" → URL: `/posts/getting-started-with-flask`
- Slugs are unique; if there are duplicates, a numeric suffix is appended

---

## Tagging System

### Adding Tags to a Post

- When creating or editing a post, you can add tags separated by commas
- Tags are automatically normalized (duplicates are removed)
- Each tag generates its own slug for URLs

### Features

- **Automatic deduplication**: If you enter the same tag twice, only one is saved
- **Many-to-many relationship**: A post can have multiple tags, and a tag can be on multiple posts
- **Unique slugs**: Each tag has a friendly URL for filtering posts by tag

---

## AI Features

> **Requirement**: To use AI features, you need to configure at least one API key (`OPENAI_API_KEY` or `GEMINI_API_KEY`) in the `.env` file.

The application integrates **OpenAI** and **Google Gemini** to provide AI-assisted content generation.

### Generate Summary

- **Endpoint**: `POST /ai/summary`
- Generates a concise summary of a post's content
- The summary is cached in the database to avoid unnecessary API calls

### Suggest Tags

- **Endpoint**: `POST /ai/tags`
- Analyzes post content and suggests relevant tags
- Suggestions are cached in the database

### Convert to LinkedIn

- **Endpoint**: `POST /ai/linkedin`
- Transforms post content into a format optimized for LinkedIn publishing
- Generates professional content with relevant hashtags

### Convert to Twitter

- **Endpoint**: `POST /ai/twitter`
- Converts content into a Twitter thread format
- Adapts content to the platform's character limit

### Rate Limiting

AI features have a per-user **rate limiting** system:

- Controls the number of requests per time window
- Limits are stored in the database for persistence across restarts
- If the limit is exceeded, the API returns a `429 Too Many Requests` error

> For more technical details on AI endpoints, see the [API Reference](api.md).

---

## API Documentation (Swagger)

The application includes interactive API documentation available at:

```
http://localhost:5000/api/docs/
```

### Swagger UI Features

- **Explore endpoints**: View all available endpoints with descriptions
- **Try requests**: Send requests directly from the browser
- **View schemas**: See expected request and response formats
- **OpenAPI specification**: Available at `/apispec.json`

---

## Navigation & Pages

### Main Routes

| Route | Description | Auth Required |
|-------|-------------|:------------:|
| `/` | Home page with published post listing | No |
| `/auth/login` | Sign in page | No |
| `/auth/logout` | Sign out | Yes |
| `/posts/new` | Create new post | Yes |
| `/posts/<slug>` | View a single post | No |
| `/posts/<slug>/edit` | Edit a post | Yes (author) |
| `/ai/summary` | API: generate summary | Yes |
| `/ai/tags` | API: suggest tags | Yes |
| `/ai/linkedin` | API: convert to LinkedIn | Yes |
| `/ai/twitter` | API: convert to Twitter | Yes |
| `/api/docs/` | Swagger UI documentation | No |

### Error Pages

The application handles errors with custom pages:

- **400** — Bad Request: Malformed request
- **403** — Forbidden: No permission to access the resource
- **404** — Not Found: Page or resource not found
- **500** — Internal Server Error: Server-side error

---

[← Installation Guide](setup.md) | [Back to README](../README.md) | [Development Guide →](development.md)
