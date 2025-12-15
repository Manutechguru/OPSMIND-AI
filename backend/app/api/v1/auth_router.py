
from fastapi import APIRouter

router = APIRouter()

@router.post("/register")
def register():
    return {"msg": "register placeholder"}

@router.post("/login")
def login():
    return {"msg": "login placeholder"}
