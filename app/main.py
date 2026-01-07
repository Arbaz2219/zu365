from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from .routers import auth, posts, images, seo
from .database import engine, Base
from sqlalchemy import text
import os



app = FastAPI(title="SEO Blog API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

current_dir = os.path.dirname(os.path.abspath(__file__))
static_dir = os.path.join(current_dir, "..", "static")

app.mount("/static", StaticFiles(directory=static_dir), name="static")

app.include_router(auth.router, prefix="/api/v1")
app.include_router(posts.router, prefix="/api/v1")
app.include_router(images.router, prefix="/api/v1")
app.include_router(seo.router)

from . import security, crud, schemas
from .database import AsyncSessionLocal

@app.on_event("startup")
async def startup():
    # Create tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    # Create initial admin user if not exists
    async with AsyncSessionLocal() as db:
        user = await crud.get_user_by_email(db, "admin@gmail.com")
        if not user:
            # Create new admin with proper hash
            admin_user = schemas.UserCreate(email="admin@gmail.com", password="admin")
            await crud.create_user(db, admin_user)
        elif user.hashed_password == "admin":
            # Fix broken user from previous failed init
            # Hash the password properly
            # note: crud.create_user hashes it, but we are updating. 
            # We can just delete and let the next restart (or this block) fix it, or update here.
            # Simpler to just update the hash.
            user.hashed_password = security.get_password_hash("admin")
            await db.commit()

@app.get("/")
async def root():
    return {"message": "Welcome to the SEO Blog API"}
