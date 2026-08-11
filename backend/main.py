from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import posts
# from database import engine
# from sqlalchemy import text



app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(posts.router)

@app.get("/health")
def health():
    return {"status": "ok"}


# @app.get("/health/db")
# def db_health():
#     try:
#         with engine.connect() as conn:
#             conn.execute(text("SELECT 1"))
#         return {"db": "connected"}
#     except Exception as e:
#         return {"db": "error", "detail": str(e)}