from fastapi import FastAPI

app = FastAPI(title="NotifyFlow API")

@app.get("/")
def root():
    return {"message": "Welcome to NotifyFlow"}

@app.get("/health")
def health():
    return {"status": "healthy"}