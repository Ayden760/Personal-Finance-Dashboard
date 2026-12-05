from fastapi import FastAPI

app = FastAPI(
    title="Personal Finance Dashboard",
    description="API for managing personal finances",
    version="0.1.0",
)


@app.get("/")
def root():
    return {"message": "Personal Finance Dashboard API"}
