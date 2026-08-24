from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.auth import router as auth_router
from app.routes.members import router as members_router
from app.routes.transactions import router as transactions_router
from app.routes.ai import router as ai_router
from app.routes.clubs import router as clubs_router
from app.routes.statistics import router as statistics_router
from app.startup import initialize_vector_database

app = FastAPI()


# =====================================
# CORS
# =====================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000"
    ],

    allow_credentials=True,

    allow_methods=["*"],

    allow_headers=["*"],
)


# =====================================
# ROUTES
# =====================================

app.include_router(auth_router)

app.include_router(members_router)

app.include_router(transactions_router)

app.include_router(ai_router)

app.include_router(clubs_router)

app.include_router(statistics_router)

@app.on_event("startup")
def startup():

    initialize_vector_database()

# =====================================
# HOME
# =====================================

@app.get("/")
def home():

    return {
        "message":
            "Smart Ledger AI Backend Running"
    }