from fastapi import FastAPI

app = FastAPI(title="DevSecOps Demo API")


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/")
def home():
    return {"message": "Welcome to DevSecOps CI/CD"}
