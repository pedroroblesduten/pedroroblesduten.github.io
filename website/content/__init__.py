"""Content layer: turns the YAML files, Markdown posts and the files folder into objects for templates."""
from .assets import CVInfo, file_url, find_cv, find_photo, last_updated, photo_url
from .loader import ContentError, load_data
from .posts import MONTHS, Post, get_posts, group_posts, posts_by_month
from .profile import Profile, get_profile
from .publications import Publication, get_publications, group_by_year

__all__ = [
    "MONTHS",
    "CVInfo",
    "ContentError",
    "Post",
    "Profile",
    "Publication",
    "file_url",
    "find_cv",
    "find_photo",
    "get_posts",
    "get_profile",
    "get_publications",
    "group_by_year",
    "group_posts",
    "last_updated",
    "load_data",
    "photo_url",
    "posts_by_month",
]
