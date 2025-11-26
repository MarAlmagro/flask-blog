"""Authentication routes module.

Handles OAuth login flow with Google and user session management.
"""

from flask import current_app, redirect, request, session, url_for
from flask_login import login_required, login_user, logout_user
from authlib.integrations.base_client.errors import OAuthError

from app.auth import auth_bp
from app.extensions import db, oauth
from app.models import User

# Route constants
MAIN_INDEX_ROUTE = "main.index"


@auth_bp.route("/login")
def login():
    """Start OAuth login flow.

    Redirects to Google OAuth authorization page.

    Returns:
        Response: Redirect to Google OAuth
    """
    redirect_uri = url_for("auth.callback_google", _external=True)
    return oauth.google.authorize_redirect(redirect_uri)


@auth_bp.route("/login/google")
def login_google():
    """Alternative route to start Google OAuth.

    Redirects to Google OAuth authorization page.

    Returns:
        Response: Redirect to Google OAuth
    """
    return login()


@auth_bp.route("/callback/google")
def callback_google():
    """Handle Google OAuth callback.

    Exchanges authorization code for tokens, fetches user profile,
    creates or updates user record, and creates session.

    In development mode, accepts a 'test_user' query parameter with an email
    to bypass OAuth and log in directly if the user exists.

    Returns:
        Response: Redirect to posts list page
    """
    # --- Development bypass for direct login ---
    # Works when FLASK_ENV or ENV is set to "development"
    env = current_app.config.get("ENV") or current_app.config.get("FLASK_ENV")
    if env == "development":
        test_email = request.args.get("test_user")
        if test_email:
            user = User.query.filter_by(email=test_email).first()
            if user:
                login_user(user)
                return redirect(url_for("posts.list_posts"))
            # If the email doesn't exist, no OAuth fallback; redirect home
            return redirect(url_for(MAIN_INDEX_ROUTE))

    try:
        token = oauth.google.authorize_access_token()
    except OAuthError:
        return redirect(url_for(MAIN_INDEX_ROUTE))

    user_info = token.get("userinfo")
    if not user_info:
        return redirect(url_for(MAIN_INDEX_ROUTE))

    google_sub = user_info.get("sub")
    email = user_info.get("email")
    name = user_info.get("name")
    avatar_url = user_info.get("picture")

    if not google_sub or not email or not name:
        return redirect(url_for(MAIN_INDEX_ROUTE))

    # Upsert user
    user = User.query.filter_by(google_sub=google_sub).first()
    if user:
        # Update existing user
        user.email = email
        user.name = name
        if avatar_url:
            user.avatar_url = avatar_url
    else:
        # Create new user
        user = User(
            google_sub=google_sub, email=email, name=name, avatar_url=avatar_url
        )
        db.session.add(user)

    db.session.commit()

    # Create session
    login_user(user)

    return redirect(url_for("posts.list_posts"))


@auth_bp.route("/logout")
@login_required
def logout():
    """Log out current user and clear session.

    Returns:
        Response: Redirect to main index page
    """
    logout_user()
    session.clear()
    return redirect(url_for(MAIN_INDEX_ROUTE))
