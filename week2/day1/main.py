from fastapi import FastAPI

app = FastAPI(title="Hello API")


@app.get("/")
def root():
    return {"message": "API is running. Try /hello, /add?a=2&b=3 or /greet/Asha"}


@app.get("/hello")
def hello():
    return {"message": "Hello, world!"}


@app.get("/add")
def add(a: int, b: int):
    return {"a": a, "b": b, "result": a + b}


@app.get("/greet/{name}")
def greet(name: str):
    return {"message": f"Hello, {name}!"}