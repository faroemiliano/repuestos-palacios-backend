from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.admin_auth_schemas import (
    GoogleLoginRequest,
    AdminTokenResponse,
)
from app.services.admin_auth_service import login_with_google


router = APIRouter(
    prefix="/api/admin/auth",
    tags=["Admin Auth"],
)


@router.post(
    "/google",
    response_model=AdminTokenResponse,
)
def login_google(
    data: GoogleLoginRequest,
    db: Session = Depends(get_db),
):
    try:
        token = login_with_google(
            db,
            data.credential,
        )

        return AdminTokenResponse(
            access_token=token,
        )

    except ValueError as error:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(error),
        )