from fastapi import FastAPI

app = FastAPI(title="Factory Document AI Assistant")


@app.get("/")
def root():
    return {"message": "Factory Document AI Assistant is running"}


@app.get("/health")
def health():
    return {"status": "ok"}