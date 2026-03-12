from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from core.database import get_db
from core.auth import hash_password, verify_password, create_token, decode_token
from models.admin import Admin, AdminCRUD
from schemas.auth import LoginRequest, RegisterRequest, TokenResponse, AdminsExistResponse

router = APIRouter(prefix="/auth", tags=["auth"])
security = HTTPBearer(auto_error=False)


def get_admin_from_token(credentials: HTTPAuthorizationCredentials | None, db: Session):
    if not credentials:
        return None
    payload = decode_token(credentials.credentials)
    if not payload:
        return None
    admin_id = int(payload.get("sub", 0))
    return AdminCRUD.get_by_id(db, admin_id)


@router.get("/admins-exist", response_model=AdminsExistResponse)
def admins_exist(db: Session = Depends(get_db)):
    count = AdminCRUD.count(db)
    return AdminsExistResponse(count=count, can_register=count == 0)


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    admin = AdminCRUD.get_by_username(db, data.username)
    if not admin or not verify_password(data.password, admin.password_hash):
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")
    token = create_token(admin.username, admin.id)
    return TokenResponse(access_token=token)


@router.post("/register", response_model=TokenResponse)
def register(data: RegisterRequest, db: Session = Depends(get_db)):
    if AdminCRUD.count(db) > 0:
        raise HTTPException(status_code=403, detail="Регистрация отключена")
    existing = AdminCRUD.get_by_username(db, data.username)
    if existing:
        raise HTTPException(status_code=400, detail="Пользователь уже существует")
    admin = AdminCRUD.create(db, data.username, hash_password(data.password))
    token = create_token(admin.username, admin.id)
    return TokenResponse(access_token=token)


def get_current_admin(
    credentials: HTTPAuthorizationCredentials | None = Depends(security),
    db: Session = Depends(get_db),
):
    admin = get_admin_from_token(credentials, db)
    if not admin:
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    return admin


@router.get("/me")
def me(admin: Admin = Depends(get_current_admin)):
    return {"id": admin.id, "username": admin.username}
