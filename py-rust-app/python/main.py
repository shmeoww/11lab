from fastapi import FastAPI
from pydantic import BaseModel
from py_rust_app import sum_squares

app = FastAPI(title="Rust Math API")

class NumbersInput(BaseModel):
    numbers: list[int]

class SumSquaresOutput(BaseModel):
    sum_squares: int

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/calculate", response_model=SumSquaresOutput)
async def calculate(data: NumbersInput):
    result = sum_squares(data.numbers)
    return {"sum_squares": result}