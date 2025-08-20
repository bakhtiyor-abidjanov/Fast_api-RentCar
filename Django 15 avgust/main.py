from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy import create_engine, Column, Integer, String, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pydantic import BaseModel
from typing import List, Optional

DATABASE_URL = "sqlite:///./sqlite.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class CategoryDB(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)


class CarDB(Base):
    __tablename__ = "cars"

    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, index=True)
    title = Column(String, index=True)
    deposit = Column(Integer)
    price_per_day = Column(Integer)
    daily_limit_km = Column(Integer)
    ac = Column(Boolean)
    seats = Column(Integer)
    image = Column(String)
    description = Column(String, nullable=True)


Base.metadata.create_all(bind=engine)

class Category(BaseModel):
    id: int
    title: str

    class Config:
        orm_mode = True


class Car(BaseModel):
    id: int
    category_id: int
    title: str
    zalog: int
    kuniga_narx: int
    kuniga_km: int
    ac: bool
    seats: int
    image: str
    description: Optional[str] = None

    class Config:
        orm_mode = True

app = FastAPI()
templates = Jinja2Templates(directory="templates")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/", response_class=HTMLResponse)
def read_root(request: Request, db: Session = Depends(get_db)):
    categories = db.query(CategoryDB).all()
    cars = db.query(CarDB).all()
    return templates.TemplateResponse("index.html", {"request": request, "categories": categories, "cars": cars})


@app.get("/car/{car_id}", response_class=HTMLResponse)
def car_detail(request: Request, car_id: int, db: Session = Depends(get_db)):
    car = db.query(CarDB).filter(CarDB.id == car_id).first()
    if not car:
        raise HTTPException(status_code=404, detail="Car not found")
    return templates.TemplateResponse("car_detail.html", {"request": request, "car": car})

@app.get("/api/categories", response_model=List[Category])
def get_categories(db: Session = Depends(get_db)):
    return db.query(CategoryDB).all()


@app.post("/api/categories", response_model=Category)
def add_category(category: Category, db: Session = Depends(get_db)):
    db_category = CategoryDB(id=category.id, title=category.title)
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category

@app.get("/api/cars", response_model=List[Car])
def get_cars(db: Session = Depends(get_db)):
    return db.query(CarDB).all()


@app.post("/api/cars", response_model=Car)
def add_car(car: Car, db: Session = Depends(get_db)):
    category = db.query(CategoryDB).filter(CategoryDB.id == car.category_id).first()
    if not category:
        raise HTTPException(status_code=400, detail="Category not found")

    db_car = CarDB(
        id=car.id,
        category_id=car.category_id,
        title=car.title,
        zalog=car.zalog,
        kuniga_narx=car.kuniga_narx,
        kuniga_km=car.kuniga_km,
        ac=car.ac,
        seats=car.seats,
        image=car.image,
        description=car.description
    )
    db.add(db_car)
    db.commit()
    db.refresh(db_car)
    return db_car

