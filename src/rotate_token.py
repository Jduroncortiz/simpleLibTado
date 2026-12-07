try:
    from .auth_manager import refresh_access_token
except ImportError:
    from auth_manager import refresh_access_token


def rotate_token():
    """Force an OAuth2 refresh-token rotation to keep unattended sessions alive."""
    return refresh_access_token()


if __name__ == "__main__":
    try:
        rotate_token()
        print("✅ Token rotated successfully")
    except Exception as e:
        print("❌ Token rotation failed:", e)
