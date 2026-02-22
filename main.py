from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine,Column,Integer,String
from sqlalchemy.orm import sessionmaker,Session
from sqlalchemy.ext.declarative import declarative_base
from pydantic import BaseModel
from typing import List


engine=create_engine("sqlite:///users.db",connect_args={"check_same_thread": False})

sessionLocal=sessionmaker(autoflush=False, autocommit=False, bind=engine)
Base=declarative_base()

class Users(Base):
    __tablename__="user"
    id= Column(Integer, primary_key=True, index=True) 
    name=Column(String, nullable=False)
    email=Column(String, nullable=False)
    role=Column(String, nullable=False)

Users.metadata.create_all(bind=engine)


def get_db():
    db=sessionLocal()
    try:
        yield db
    finally:
        db.close()

class UserCreate(BaseModel):
    name: str
    email: str
    role: str


class UserResponse(BaseModel):
    id: int
    name:str
    email:str
    role:str

    class Config:
        from_attributes=True



app=FastAPI()

@app.get('/')
def home_route():
    return {"message": "home"}


@app.get('/users/{user_id}',response_model=UserResponse)
def read_user(user_id:int, session: Session=Depends(get_db)):
    user=session.query(Users).filter(Users.id==user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not Found")
    return user


@app.get('/users/',response_model=List[UserResponse])
def read_all(session: Session= Depends(get_db)):
    users=session.query(Users).all()
    return users

@app.post('/users/',response_model=UserResponse)
def create_user(user:UserCreate,session: Session=Depends(get_db)):
    if session.query(Users).filter(Users.email==user.email).first():
        raise HTTPException(status_code=400, detail="Email already has account")
    db_user=Users(**user.dict())
    session.add(db_user)
    session.commit()
    session.refresh(db_user)
    return db_user

@app.put('/users/{user_id}',response_model=UserResponse)
def update_user(user_id:int, new_user:UserCreate, session: Session=Depends(get_db)):
    real_user=session.query(Users).filter(Users.id==user_id).first()
    if not real_user:
        raise HTTPException(status_code=404, detail="User not Found")
    for field,value in new_user.dict().items():
        setattr(real_user, field, value)
    
    session.commit()
    session.refresh(real_user)
    return real_user


@app.delete('/users/{user_id}')
def delete_user(user_id: int, session: Session=Depends(get_db)):
    user=session.query(Users).filter(Users.id==user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    session.delete(user)
    session.commit()
    return {"message": "User has been deleted"}



