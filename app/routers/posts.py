from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from .. import schemas, crud, dependencies

router = APIRouter(
    prefix="/posts",
    tags=["posts"],
)

@router.get("/", response_model=List[schemas.Post])
async def read_posts(
    skip: int = 0, 
    limit: int = 100, 
    db: AsyncSession = Depends(dependencies.get_db)
):
    posts = await crud.get_posts(db, skip=skip, limit=limit)
    return posts

@router.get("/{post_id}", response_model=schemas.Post)
async def read_post(post_id: int, db: AsyncSession = Depends(dependencies.get_db)):
    db_post = await crud.get_post(db, post_id=post_id)
    if db_post is None:
        raise HTTPException(status_code=404, detail="Post not found")
    return db_post

from sqlalchemy.exc import IntegrityError

@router.post("/", response_model=schemas.Post)
async def create_post(
    post: schemas.PostCreate, 
    db: AsyncSession = Depends(dependencies.get_db),
    current_user: schemas.User = Depends(dependencies.get_current_active_user)
):
    try:
        return await crud.create_post(db=db, post=post, user_id=current_user.id)
    except IntegrityError as e:
        if "ix_posts_slug" in str(e):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="A post with this slug already exists. Please change the title or slug."
            )
        raise e

@router.put("/{post_id}", response_model=schemas.Post)
async def update_post(
    post_id: int,
    post_update: schemas.PostUpdate,
    db: AsyncSession = Depends(dependencies.get_db),
    current_user: schemas.User = Depends(dependencies.get_current_active_user)
):
    db_post = await crud.get_post(db, post_id=post_id)
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")
    
    update_data = post_update.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        if key == 'tag_ids': continue
        setattr(db_post, key, value)
    
    await db.commit()
    await db.refresh(db_post)
    # Re-fetch to ensure relationships are loaded
    return await crud.get_post(db, post_id=post_id)

@router.delete("/{post_id}")

async def delete_post(
    post_id: int, 
    db: AsyncSession = Depends(dependencies.get_db),
    current_user: schemas.User = Depends(dependencies.get_current_active_user)
):
    # check ownership or admin
    db_post = await crud.get_post(db, post_id=post_id)
    if not db_post:
        raise HTTPException(status_code=404, detail="Post not found")
    await crud.delete_post(db, post_id=post_id)
    return {"message": "Post deleted successfully"}
