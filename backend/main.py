from backend.api.chat import router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="A2Z Medical Clinic Assistant")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "Welcome to A2Z Medical Clinic!",
        "assistant": "Ask me about location, parking, insurance, hours, or visit preparation!",
    }
