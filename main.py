from fastapi import FastAPI
from calendersc import weakcalender,daycalender
from websearch import getebsearch
api_key="42d09179d33c598df382b0ccc7c1e4c8"
app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "Hello, FastAPI!"}


@app.get("/weak_calender")
def read_item(weak:str=""):
    result= weakcalender(weak)
    res= f"weak is {weak}"
    return {"data":result,"weak":res}


@app.get("/day_calender")
def read_item(day:str=""):
    result= daycalender(day)
    res= f"weak is {day}"
    return {"data":result,"weak":res}

@app.get("/expert_analyses")
def read_item(day:str=""):
    result= getebsearch(day)
    return {"data":result}

@app.get("/nse_code")
def read_item(day:str=""):
    result= getebsearch(day)
    return {"data":result}



 






