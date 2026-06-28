from pydantic import BaseModel

class Footballers(BaseModel):
    name: str
    country: str
    club: str
    position:str
    number: int