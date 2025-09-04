from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
from app.models import RecipeResponse, Recipe
from app.scraping import search_recipes, get_recipe_details
from app.openai import extract_keywords  
from dotenv import load_dotenv
load_dotenv()

app = FastAPI(
    title="AI Recipe App",
    description="Arama + Tarif Detayları API",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class Prompt(BaseModel):
    text: str

@app.get("/")
def root():
    return {"message": "Hello AI Recipe App 🚀"}

@app.post("/recipes", response_model=RecipeResponse, summary="Tarif Ara")
def fetch_recipes(prompt: Prompt):
    keywords = extract_keywords(prompt.text)
    
    scraped = search_recipes(keywords)
    recipes = [Recipe(**r) for r in scraped]
    return RecipeResponse(keywords=keywords, recipes=recipes)

@app.get("/recipe/details", summary="Tarif Detayları")
def fetch_recipe_details(
    url: str = Query(..., description="Tarif detay linki (nefisyemektarifleri.com)")
):
    details = get_recipe_details(url)
    return details
