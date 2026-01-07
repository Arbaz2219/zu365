from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import update, delete
from . import models, schemas
from .security import get_password_hash

async def get_user_by_email(db: AsyncSession, email: str):
    result = await db.execute(select(models.User).where(models.User.email == email))
    return result.scalars().first()

async def create_user(db: AsyncSession, user: schemas.UserCreate):
    hashed_password = get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

async def get_posts(db: AsyncSession, skip: int = 0, limit: int = 100):
    result = await db.execute(
        select(models.Post)
        .options(
            selectinload(models.Post.tags), 
            selectinload(models.Post.category),
            selectinload(models.Post.author)
        )
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()

async def get_post(db: AsyncSession, post_id: int):
    result = await db.execute(
        select(models.Post)
        .options(
            selectinload(models.Post.tags), 
            selectinload(models.Post.category),
            selectinload(models.Post.author)
        )
        .where(models.Post.id == post_id)
    )
    return result.scalars().first()

async def create_post(db: AsyncSession, post: schemas.PostCreate, user_id: int):
    db_post = models.Post(**post.model_dump(exclude={'tag_ids'}), author_id=user_id)
    
    if post.tag_ids:
        result = await db.execute(select(models.Tag).where(models.Tag.id.in_(post.tag_ids)))
        tags = result.scalars().all()
        db_post.tags = tags
        
    db.add(db_post)
    await db.commit()
    await db.refresh(db_post)
    
    # Re-fetch the post with eager loaded relationships to avoid MissingGreenlet during serialization
    return await get_post(db, db_post.id)

async def delete_post(db: AsyncSession, post_id: int):
    await db.execute(delete(models.Post).where(models.Post.id == post_id))
    await db.commit()
