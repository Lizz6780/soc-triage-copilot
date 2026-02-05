from fastapi import APIRouter, HTTPException, status, Depends
from app.auth.models import LoginRequest, TokenResponse, UserProfile, RefreshRequest, RoleUpdate, CreateUser, AuditEntry
from app.auth.security import (
    create_access_token,
    create_refresh_token,
    verify_password,
    get_current_user,
    store_refresh_token,
    validate_refresh_token,
    revoke_refresh_token,
    require_role,
)
from app.auth.users import (
    get_user_by_username,
    list_users,
    update_user_role,
    ALLOWED_ROLES,
    create_user,
    log_audit,
    list_audit_logs,
)

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest):
    user = get_user_by_username(payload.username)
    if not user or not verify_password(payload.password, user["password_hash"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

    access_token = create_access_token({"sub": user["username"], "role": user["role"]})
    refresh_token = create_refresh_token({"sub": user["username"], "role": user["role"]})
    store_refresh_token(user["id"], refresh_token)

    profile = UserProfile(username=user["username"], role=user["role"])
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=profile,
    )


@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshRequest):
    user = validate_refresh_token(payload.refresh_token)
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token")

    access_token = create_access_token({"sub": user["username"], "role": user["role"]})
    refresh_token = create_refresh_token({"sub": user["username"], "role": user["role"]})
    store_refresh_token(user["id"], refresh_token)
    revoke_refresh_token(payload.refresh_token)

    profile = UserProfile(username=user["username"], role=user["role"])
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=profile,
    )


@router.get("/me", response_model=UserProfile)
def me(user=Depends(get_current_user)):
    return UserProfile(username=user["sub"], role=user["role"])


@router.post("/logout")
def logout(payload: RefreshRequest):
    revoke_refresh_token(payload.refresh_token)
    return {"status": "ok"}


@router.get("/users", response_model=list[UserProfile], dependencies=[Depends(require_role(["Lead"]))])
def users():
    return [UserProfile(username=u["username"], role=u["role"]) for u in list_users()]


@router.patch("/users/{username}/role", response_model=UserProfile, dependencies=[Depends(require_role(["Lead"]))])
def set_role(username: str, payload: RoleUpdate, user=Depends(get_current_user)):
    if payload.role not in ALLOWED_ROLES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role")
    updated = update_user_role(username, payload.role)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    log_audit(user.get("sub", "lead"), "role_update", username, f"role={payload.role}")
    return UserProfile(username=updated["username"], role=updated["role"])


@router.post("/users", response_model=UserProfile, dependencies=[Depends(require_role(["Lead"]))])
def add_user(payload: CreateUser, user=Depends(get_current_user)):
    if payload.role not in ALLOWED_ROLES:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid role")
    created = create_user(payload.username, payload.password, payload.role)
    if not created:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User already exists")
    log_audit(user.get("sub", "lead"), "user_create", payload.username, f"role={payload.role}")
    return UserProfile(username=created["username"], role=created["role"])


@router.get("/audit", response_model=list[AuditEntry], dependencies=[Depends(require_role(["Lead"]))])
def audit():
    return list_audit_logs()

