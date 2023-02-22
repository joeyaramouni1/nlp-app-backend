from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from website.routers import auth, health, items, lingua

app = FastAPI()

# FIXME learn about security and update below
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(items.router)
app.include_router(lingua.router)
