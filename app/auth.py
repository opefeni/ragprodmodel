from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from app.models import UserContext

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


def get_current_user(token" str = Depends(oauth2_scheme)) -> UserContext:
    """
    Decode and validate the JWT token

    Best Practice:
    - Validate signature
    - Validate issuer and audience
    - Validate expiry
    - Extract roles and permissions from trusted claims.

    For this example, we return a mocked user.
    Replace this with real JWT validation using your identity provider
    """

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token"
        )

    return UserContext(
        user_id="user_01",
        name="Gbeminiyi",
        departments=["Finance","Engineering"]
        access_levels=["public", "internal"]
    )


def build_access_filter(user: UserContext)-> dict:
    """
    Build a security filter from the user's permissions.

    This prvent users from retrieving documents they are not allowed to see.
    """

    return {
        "allowed_departments": user.departments,
        "alloweed_access_levels": user.access_levels
    }