from fastapi import APIRouter, Depends, HTTPException, status
from app.schemas import UserRegister, UserLogin, TokenResponse, UserResponse
from app.auth import hash_password, verify_password, create_access_token, get_current_user
from app.database import get_db

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserRegister):
    with get_db() as db:
        existing = db.execute(
            "SELECT id FROM users WHERE email = ?", (user_data.email,)
        ).fetchone()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Email already registered",
            )

        password_hash = hash_password(user_data.password)
        cursor = db.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (user_data.name, user_data.email, password_hash),
        )
        user_id = cursor.lastrowid

        user = db.execute(
            "SELECT id, name, email, created_at FROM users WHERE id = ?", (user_id,)
        ).fetchone()

        token = create_access_token(user["id"], user["email"])
        return TokenResponse(
            access_token=token,
            user=UserResponse(
                id=user["id"],
                name=user["name"],
                email=user["email"],
                created_at=str(user["created_at"]),
            ),
        )


@router.post("/login", response_model=TokenResponse)
async def login(user_data: UserLogin):
    with get_db() as db:
        user = db.execute(
            "SELECT id, name, email, password_hash, created_at FROM users WHERE email = ?",
            (user_data.email,),
        ).fetchone()
        if not user or not verify_password(user_data.password, user["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid email or password",
            )

        token = create_access_token(user["id"], user["email"])
        return TokenResponse(
            access_token=token,
            user=UserResponse(
                id=user["id"],
                name=user["name"],
                email=user["email"],
                created_at=str(user["created_at"]),
            ),
        )


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: dict = Depends(get_current_user)):
    with get_db() as db:
        user = db.execute(
            "SELECT id, name, email, created_at FROM users WHERE id = ?",
            (current_user["id"],),
        ).fetchone()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return UserResponse(
            id=user["id"],
            name=user["name"],
            email=user["email"],
            created_at=str(user["created_at"]),
        )
