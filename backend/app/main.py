from dotenv import load_dotenv
from fastapi import FastAPI
load_dotenv()
from fastapi.middleware.cors import CORSMiddleware

from app.routes import medical

from app.routes.chat import router as chat_router

from app.routes import auth
from app.routes import conversations

app = FastAPI(
    title="DoctorAI",
    description="Backend de notre assistant IA",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials= True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    chat_router,
    prefix="/api",
    tags=["Chat"]
)

app.include_router(
    medical.router,
    prefix="/api/medical",
    tags=["Medical AI"]
)

app.include_router(
    auth.router, 
    prefix="/api"
)

app.include_router(
    conversations.router, 
    prefix="/api"
)


@app.get("/")
def home ():
    return {
        "message" : "DoctorAI API",
        "statuts" : "running"
    }