from dotenv import load_dotenv
load_dotenv()
from fastapi import FastAPI,HTTPException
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
async def expert_analyses(company: str = "", language: str = "english"):
    company = company.strip()
    if not company:
        raise HTTPException(status_code=400, detail="company is required")

    try:
        result = await company_snapshot(company, language)
    except Exception as e:
        print("expert_analyses error:", e)
        raise HTTPException(status_code=500, detail=str(e))

    return {"data": result}
# rec ltd nse share price



@app.post("/nse_code")
async def nse_code(res: User):
    print("Input:", res.userinput)
    result = await getebsearch(res.userinput)
    return {"data": result}



 






