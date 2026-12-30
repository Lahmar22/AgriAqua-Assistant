from fastapi import FastAPI

from app.config.settings import settings

from app.routers import auth, query, history


app = FastAPI(
    title=settings.APP_NAME,
    debug=settings.DEBUG
)


app.include_router(auth.router)
app.include_router(query.router)
app.include_router(history.router)


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": settings.APP_NAME
    }