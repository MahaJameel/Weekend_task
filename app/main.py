# from fastapi import FastAPI, HTTPException, Depends, Header
# from fastapi.staticfiles import StaticFiles
# from pydantic import BaseModel, EmailStr, Field
# from typing import Optional, Dict, Any
# from app.deps import supabase
# import pathlib

# app = FastAPI(title="Supabase Auth (FastAPI)")

# # ---------- Models ----------
# class SignUpIn(BaseModel):
#     email: EmailStr
#     password: str = Field(min_length=8, max_length=72)

# class ProfileUpdate(BaseModel):
#     full_name: Optional[str] = None

# # ---------- Auth helper ----------
# class CurrentSession(BaseModel):
#     user: Dict[str, Any]
#     token: str

# def get_current_session(authorization: Optional[str] = Header(None)) -> CurrentSession:
#     """
#     Expect Authorization: Bearer <access_token>
#     Validate JWT with Supabase, and attach JWT to PostgREST so RLS sees the user.
#     """
#     if not authorization or not authorization.startswith("Bearer "):
#         raise HTTPException(status_code=401, detail="Missing bearer token")

#     token = authorization.split(" ", 1)[1].strip()

#     # Validate token against Supabase Auth
#     result = supabase.auth.get_user(token)
#     if result is None or getattr(result, "user", None) is None:
#         raise HTTPException(status_code=401, detail="Invalid token")

#     # Attach this JWT to the PostgREST client for this request.
#     # (Lets RLS know who the caller is.)
#     supabase.postgrest.auth(token)
#     return CurrentSession(user=result.user.model_dump(), token=token)

# # ---------- API routes (prefix /api) ----------
# @app.post("/api/auth/signup")
# def signup(payload: SignUpIn):
#     data = supabase.auth.sign_up({"email": payload.email, "password": payload.password})
#     # If "Confirm Email" is ON, session will be None until user clicks email link.
#     if getattr(data, "error", None):
#         raise HTTPException(status_code=400, detail=str(data.error))

#     return {
#         "message": "Signed up. Check your email to confirm (if required).",
#         "user": data.user.model_dump() if data.user else None,
#         "session": data.session.model_dump() if data.session else None,
#     }

# @app.post("/api/auth/login")
# def login(payload: SignUpIn):
#     data = supabase.auth.sign_in_with_password({"email": payload.email, "password": payload.password})
#     if getattr(data, "error", None):
#         raise HTTPException(status_code=400, detail=str(data.error))

#     return {
#         "user": data.user.model_dump(),
#         "session": data.session.model_dump() if data.session else None
#     }

# @app.post("/api/auth/logout")
# def logout():
#     # This just clears the client; tokens are stateless JWTs.
#     supabase.auth.sign_out()
#     return {"message": "Signed out"}

# @app.get("/api/me")
# def me(sess: CurrentSession = Depends(get_current_session)):
#     # Example protected route
#     user = sess.user
#     return {"id": user["id"], "email": user["email"]}

# @app.get("/api/profile")
# def get_profile(sess: CurrentSession = Depends(get_current_session)):
#     user_id = sess.user["id"]
#     res = supabase.table("profiles").select("*").eq("id", user_id).single().execute()
#     # If the row doesn't exist, return empty profile (frontend may create one)
#     return {"profile": (res.data if res.data else {"id": user_id, "full_name": None})}

# @app.patch("/api/profile")
# def update_profile(update: ProfileUpdate, sess: CurrentSession = Depends(get_current_session)):
#     user_id = sess.user["id"]
#     payload = update.model_dump(exclude_none=True)
#     if not payload:
#         return {"updated": []}

#     res = supabase.table("profiles").update(payload).eq("id", user_id).execute()
#     return {"updated": res.data}

# # ---------- Serve frontend (static) ----------
# front_dir = pathlib.Path(__file__).resolve().parent.parent / "frontend"
# app.mount("/", StaticFiles(directory=str(front_dir), html=True), name="frontend")


from fastapi import FastAPI, HTTPException, Depends, Header
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr, Field
from typing import Optional, Dict, Any
from app.deps import supabase
import pathlib

app = FastAPI(title="Supabase Auth (FastAPI)")

# ---------- Models ----------
class SignUpIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

class ProfileUpdate(BaseModel):
    full_name: Optional[str] = None

# ---------- Auth helper ----------
class CurrentSession(BaseModel):
    user: Dict[str, Any]
    token: str

def get_current_session(authorization: Optional[str] = Header(None)) -> CurrentSession:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")

    token = authorization.split(" ", 1)[1].strip()
    result = supabase.auth.get_user(token)

    if result is None or getattr(result, "user", None) is None:
        raise HTTPException(status_code=401, detail="Invalid token")

    supabase.postgrest.auth(token)
    return CurrentSession(user=result.user.model_dump(), token=token)

# ---------- API routes (prefix /api) ----------
@app.post("/api/auth/signup")
def signup(payload: SignUpIn):
    try:
        data = supabase.auth.sign_up({"email": payload.email, "password": payload.password})
        print("DEBUG SIGNUP RESPONSE:", data)  # 👈 this will show in your backend logs/terminal
        if getattr(data, "error", None):
            raise HTTPException(status_code=400, detail=str(data.error))

        return {
            "message": "Signed up. Check your email to confirm (if required).",
            "user": data.user.model_dump() if data.user else None,
            "session": data.session.model_dump() if data.session else None,
        }
    except Exception as e:
        print("DEBUG SIGNUP ERROR:", str(e))  # 👈 this will show in backend logs
        raise HTTPException(status_code=500, detail="Signup failed")

@app.post("/api/auth/login")
def login(payload: SignUpIn):
    data = supabase.auth.sign_in_with_password({"email": payload.email, "password": payload.password})
    if getattr(data, "error", None):
        raise HTTPException(status_code=400, detail=str(data.error))
    return {
        "user": data.user.model_dump(),
        "session": data.session.model_dump() if data.session else None
    }

@app.post("/api/auth/logout")
def logout():
    supabase.auth.sign_out()
    return {"message": "Signed out"}

@app.get("/api/me")
def me(sess: CurrentSession = Depends(get_current_session)):
    user = sess.user
    return {"id": user["id"], "email": user["email"]}

@app.get("/api/profile")
def get_profile(sess: CurrentSession = Depends(get_current_session)):
    user_id = sess.user["id"]
    res = supabase.table("profiles").select("*").eq("id", user_id).single().execute()
    return {"profile": res.data if res.data else {"id": user_id, "full_name": None}}

@app.patch("/api/profile")
def update_profile(update: ProfileUpdate, sess: CurrentSession = Depends(get_current_session)):
    user_id = sess.user["id"]
    payload = update.model_dump(exclude_none=True)
    if not payload:
        return {"updated": []}
    res = supabase.table("profiles").update(payload).eq("id", user_id).execute()
    return {"updated": res.data}

# 🔹 NEW: Delete account + profile
@app.delete("/api/profile")
def delete_profile(sess: CurrentSession = Depends(get_current_session)):
    user_id = sess.user["id"]

    # Delete profile
    supabase.table("profiles").delete().eq("id", user_id).execute()
    
    # Delete user from auth
    try:
        supabase.auth.admin.delete_user(user_id)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete user: {str(e)}")

    return {"message": "Account and profile deleted."}

# ---------- Serve frontend (static) ----------
front_dir = pathlib.Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=str(front_dir), html=True), name="frontend")
