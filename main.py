from fastapi import FastAPI
from calendersc import weakcalender,daycalender
from websearch import getebsearch,company_snapshot
from pydantic import BaseModel
api_key="42d09179d33c598df382b0ccc7c1e4c8"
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



 






