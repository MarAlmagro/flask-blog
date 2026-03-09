TEST_USER_1_DATA = {
    "google_sub": "test_1_google_sub_123",
    "email": "test1@example.com",
    "name": "Test User 1",
    "avatar_url": "https://example.com/avatar1.jpg",
}

TEST_USER_2_DATA = {
    "google_sub": "test_2_google_sub_456",
    "email": "test2@example.com",
    "name": "Test User 2",
    "avatar_url": "https://example.com/avatar2.jpg",
}

POST_DATA = {
    "user_id": None,
    "title": "Test Post",
    "slug": "test-post",
    "body_markdown": "# Test Content\n\nThis is a test post.",
    "body_html": "<h1>Test Content</h1>\n<p>This is a test post.</p>",
    "is_draft": False,
}

DRAFT_POST_DATA = {
    "user_id": None,
    "title": "Draft Post",
    "slug": "draft-post",
    "body_markdown": "# Draft Content",
    "body_html": "<h1>Draft Content</h1>",
    "is_draft": True,
}

# Tag test data (as list of dicts)
TAGS_DATA = [
    {"name": "python", "slug": "python"},
    {"name": "flask", "slug": "flask"},
    {"name": "testing", "slug": "testing"},
]