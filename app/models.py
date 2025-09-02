from pydantic import BaseModel
from typing import List
from typing import Optional

class Recipe(BaseModel):
    title: str
    link: str
    image: Optional[str] = None 

class RecipeResponse(BaseModel):
    keywords: List[str]
    recipes: List[Recipe]
