import jwt
from fastapi import Header, HTTPException

# TODO put secret key in env variable
SECRET = "secretkey"


def check_token_validity(authorization: str = Header(None)) -> None:
    try:
        jwt.decode(authorization, SECRET, algorithms=["HS256"])
    except (jwt.DecodeError, jwt.ExpiredSignatureError):
        raise HTTPException(status_code=401, detail="Please sign in.")
