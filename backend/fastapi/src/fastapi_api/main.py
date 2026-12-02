from fastapi import FastAPI 

app = FastAPI(
    title="FastAPI Demo",
    description="FastAPI application for Git Hooks Demo",
    version="1.0.0",
)


@app.get("/api/health")
def health_check():
    return {
        "status": "Healthy",
        "service": "fastapi",
        "message": "FastAPI is running successfully!",
    }