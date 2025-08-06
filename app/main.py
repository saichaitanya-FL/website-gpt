from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes.user_route import router as user_router
from app.routes.chat_history_route import router as chat_history_router
import uvicorn


app=FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(user_router,prefix="/api")
app.include_router(chat_history_router,prefix="/api")


if __name__ == "__main__":
    uvicorn.run("app.main:app",port=8001,host="127.0.0.1",reload=True)