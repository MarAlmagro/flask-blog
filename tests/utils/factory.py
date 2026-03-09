from app.models import User, Post, Tag

def add_user(db, user_data):  # pylint: disable=redefined-outer-name
    """Create user

    Args:
        db: Database fixture
        user_data: dict
    Returns:
        User: user data
    """
    user = User(**user_data)
    db.session.add(user)
    db.session.commit()
    
    return user

def add_post(db, post_data):
    """Create post

    Args:
        db: Database fixture
        post_data: dict with post fields

    Returns:
        Post: created post
    """
    post = Post(**post_data)
    db.session.add(post)
    db.session.commit()
    return post

def add_tags(db, tags_data):
    """Create multiple tags

    Args:
        db: Database fixture
        tags_data: list of dicts

    Returns:
        list[Tag]: list of created Tag objects
    """
    tags = [Tag(**data) for data in tags_data]
    db.session.add_all(tags)
    db.session.commit()
    return tags