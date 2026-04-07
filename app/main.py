from fastapi import FastAPI
from app.routers import auth, notes

app = FastAPI(title="SecureVault API", version="1.0.0")

app.include_router(auth.router)
app.include_router(notes.router)

@app.get("/")
def root():
    return {"message": "SecureVault API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}