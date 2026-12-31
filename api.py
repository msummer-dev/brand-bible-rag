from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from ask_docs import ask
import os

app = FastAPI()

# Lets your Next.js page (port 3000) call this API (port 8000), like AddCors in ASP.NET
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get("ALLOWED_ORIGINS", "http://localhost:3000").split(","),,
    allow_methods=["*"],
    allow_headers=["*"],
)


class AskRequest(BaseModel):
    question: str


@app.post("/ask")
def ask_endpoint(req: AskRequest):
    # call ask() with req.question
    answer, sources = ask(req.question)
    return {"answer": answer, "sources": sources}