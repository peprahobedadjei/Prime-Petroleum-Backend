# routers/auth.py
import bcrypt
from fastapi import APIRouter, HTTPException
from core.database import get_admin_db
from core.auth import create_access_token
from models.schemas import RegisterRequest, LoginRequest, AuthResponse

router = APIRouter(prefix="/auth", tags=["Authentication"])


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, hashed: str) -> bool:
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


@router.post("/register", response_model=AuthResponse, status_code=201)
async def register(body: RegisterRequest):
    db = get_admin_db()

    existing = db.table("users").select("id").eq("email", body.email).execute()
    if existing.data:
        raise HTTPException(status_code=409, detail="Email already registered")

    hashed_pw = hash_password(body.password)

    result = (
        db.table("users")
        .insert({
            "email": body.email,
            "hashed_password": hashed_pw,
            "full_name": body.full_name,
            "role": body.role,
        })
        .execute()
    )

    user = result.data[0]
    token = create_access_token(user["id"], user["email"])

    return AuthResponse(
        access_token=token,
        user_id=user["id"],
        full_name=user["full_name"],
        email=user["email"],
    )


@router.post("/login", response_model=AuthResponse)
async def login(body: LoginRequest):
    db = get_admin_db()

    result = db.table("users").select("*").eq("email", body.email).execute()
    if not result.data:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    user = result.data[0]
    if not verify_password(body.password, user["hashed_password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(user["id"], user["email"])

    return AuthResponse(
        access_token=token,
        user_id=user["id"],
        full_name=user["full_name"],
        email=user["email"],
    )