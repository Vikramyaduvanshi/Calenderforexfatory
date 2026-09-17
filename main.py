from fastapi import FastAPI
from calendersc import weakcalender,daycalender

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






