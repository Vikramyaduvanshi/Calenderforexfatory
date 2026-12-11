from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI
from calendersc import weakcalender,daycalender
from websearch import getebsearch,company_snapshot
from pydantic import BaseModel
from dotenv import load_dotenv
import os


api_key = os.getenv("SCRAPER_API_KEY")

app = FastAPI()

@app.get("/")
async def read_root():
    return {"message": "Hello, FastAPI!"}


@app.get("/weak_calender")
async def read_item(weak:str=""):
    result= weakcalender(weak)
    res= f"weak is {weak}"
    return {"data":result,"weak":res}


@app.get("/day_calender")
async def read_item(day:str=""):
    result= daycalender(day)
    res= f"weak is {day}"
    return {"data":result,"weak":res}



class User(BaseModel):
    userinput: str = ""




# rec ltd nse share price analyses financial price target
@app.get("/expert_analyses")
async def read_item(company:str="",language:str="english"):
    result= company_snapshot(company,language)
    return {"data":result}

# rec ltd nse share price



@app.post("/nse_code")
async def read_item(res: User):
    print("Input:", res.userinput)
    result = await getebsearch(res.userinput)
    return {"data": result}



 






