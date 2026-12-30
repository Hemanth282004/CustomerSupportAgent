from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.routes.chat import router as chat_router

# 1. Create FastAPI application
app = FastAPI(
    title="Customer Support Agent API",
    version="1.0.0"
)

# 2. Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173",
                   "https://witty-forest-0edc25800.4.azurestaticapps.net"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Register chat router
app.include_router(chat_router)

# 4. Health check endpoint
@app.get("/health")
def health_check():
    return {"status": "healthy"}