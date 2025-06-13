from auth_manager import refresh_access_token

# Simply call to refresh and rotate the token weekly
try:
    refresh_access_token()
    print("✅ Token rotated successfully")
except Exception as e:
    print("❌ Token rotation failed:", e)
