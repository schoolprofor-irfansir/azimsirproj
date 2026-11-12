from datetime import datetime, timedelta
from jose import jwt, JWTError
from fastapi import Depends, HTTPException, status
from dotenv import load_dotenv
import os
from typing import Dict
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session as DBSession
from app.database import get_db
from app.models import Admin, Student, Teacher, Parent, CanteenAdmin

load_dotenv()

KEY = os.getenv("SECRET_KEY")

ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 1440

def create_access_token(data: Dict):

    to_encode = data.copy()

    expire = datetime.utcnow() + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update(
        {
            "exp":expire
        }
    )

    encoded_jwt = jwt.encode(
        to_encode,
        KEY,
        algorithm=ALGORITHM
    )

    return encoded_jwt

oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/login"
)

def get_current_user(
        token: str = Depends(oauth2_scheme),
        db: DBSession = Depends(get_db)
):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid Token"
    )

    try:
        payload = jwt.decode(
            token,
            KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("id")
        role = payload.get("role")

        if role == "teacher":

            teacher = (
                db.query(Teacher)
                .filter(Teacher.id==user_id)
                .first()
            )

            if not teacher:
                raise credentials_exception
            return teacher

        if role == "admin":

            admin = (
                db.query(Admin)
                .filter(Admin.id==user_id)
                .first()
            )

            if not admin:
                raise credentials_exception

            return admin

        if role == "student":

            student = (
                db.query(Student)
                .filter(Student.id==user_id)
                .first()
            )

            if not student:
                raise credentials_exception

            return student

        if role == "canteen_admin":

            canteen_admin = (
                db.query(CanteenAdmin)
                .filter(CanteenAdmin.id==user_id)
                .first()
            )

            if not canteen_admin:
                raise credentials_exception

            return canteen_admin

        if role == "parent":
        
            parent = (
                db.query(Parent)
                .filter(Parent.id==user_id)
                .first()
            )

            if not parent:
                raise credentials_exception

            return parent

        else:
            raise credentials_exception

    except JWTError:

        raise credentials_exception

def get_current_teacher(
        current_user = Depends(get_current_user)
):
    if not isinstance(current_user, Teacher):
        raise HTTPException(
            status_code=403,
            detail="teachers only"
        )

    return current_user

def get_current_student(
        current_user = Depends(get_current_user)
):
    if not isinstance(current_user, Student):
        raise HTTPException(
            status_code=403,
            detail="Students only"
        )

    return current_user

def get_current_admin(
        current_user = Depends(get_current_user)
):
    if not isinstance(current_user, Admin):
        raise HTTPException(
            status_code=403,
            detail="admins only"
        )

    return current_user


def get_current_admin_or_canteen_admin(
        current_user = Depends(get_current_user)
):
    if not isinstance(current_user, (Admin, CanteenAdmin)):
        raise HTTPException(
            status_code=403,
            detail="admins only"
        )

    return current_user

def get_current_canteen_admin(
        current_user = Depends(get_current_user)
):
    if not isinstance(current_user, CanteenAdmin):
        raise HTTPException(
            status_code=403,
            detail="canteen admins only"
        )

    return current_user

def get_current_parent(
        current_user = Depends(get_current_user)
):
    if not isinstance(current_user, Parent):
        raise HTTPException(
            status_code=403,
            detail="authorized parents only"
        )

    return current_user