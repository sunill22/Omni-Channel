from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database.db import SessionLocal
from app.models.category import Category
from pydantic import BaseModel
from typing import List

router = APIRouter()


# -------------------------------
# DATABASE CONNECTION
# -------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -------------------------------
# SCHEMA
# -------------------------------
class CategoryCreate(BaseModel):
    name: str


class CategoryResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True


# -------------------------------
# CREATE CATEGORY
# -------------------------------
@router.post("/categories", response_model=CategoryResponse)
def create_category(category: CategoryCreate, db: Session = Depends(get_db)):

    # check duplicate category
    existing = db.query(Category).filter(Category.name == category.name).first()

    if existing:
        raise HTTPException(status_code=400, detail="Category already exists")

    new_category = Category(name=category.name)

    db.add(new_category)
    db.commit()
    db.refresh(new_category)

    return new_category


# -------------------------------
# GET ALL CATEGORIES
# -------------------------------
@router.get("/categories", response_model=List[CategoryResponse])
def get_categories(db: Session = Depends(get_db)):

    categories = db.query(Category).all()

    return categories
