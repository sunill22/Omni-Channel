from fastapi import Depends, HTTPException
from app.utils.jwt_handler import get_current_user

def require_role(roles: list):

    def role_checker(user = Depends(get_current_user)):
        if user.role not in roles:
            raise HTTPException(status_code=403, detail="Not authorized")
        return user

    return role_checker