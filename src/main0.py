from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from datetime import date
from typing import Literal, Annotated
from decimal import Decimal
from pydantic import StringConstraints, ConfigDict
from fastapi import HTTPException
import time
import asyncio
from database import get_db
from sqlalchemy import text
from sqlalchemy.orm import Session
from fastapi import Depends

app = FastAPI()


@app.get('/health')
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute('select 1')
        return {
            "status": "ok",
            "database": "ok"
        }
    except:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )


transactions = []
nxt_id = 1

class TransactionCreate(BaseModel):
    title: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1)
    ]
    amount: Decimal = Field(gt=0)
    type: Literal["expense", "income"]
    category: str
    transaction_date: date

class Transaction(BaseModel):
    id: int
    title: str
    amount: Decimal = Field(gt=0)
    type: Literal["expense", "income"]
    category: str
    transaction_date: date


class TransactionPreview(BaseModel): 
    model_config = ConfigDict(str_strip_whitespace=True)
    category_id: int
    title: str = Field(min_length=1)
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    type: Literal["income",'expense']
    transaction_date: date

@app.post('/preview-transaction', status_code=201)
def preview_transaction(transaction_data: TransactionPreview):
    return {
        "transaction": transaction_data, 
        "message": "transaction_data created"
    } 

@app.get('/')
def home(): 
    return {
        "message": "Hi this is Expense Tracker"
    }


@app.get('/hello/{name}')
def greeting(name: str):
    return {
        "message": f"hello {name}"
    }

#Post Transaction
@app.post('/transaction')
def create_transaction(transaction_data: TransactionCreate): 
    global nxt_id
    data = Transaction(
        id = nxt_id, 
        title=transaction_data.title.strip(), 
        amount=transaction_data.amount,
        type=transaction_data.type,
        category=transaction_data.category,
        transaction_date=transaction_data.transaction_date
    )

    nxt_id += 1
    transactions.append(data)
    return{
        "message": "Transaction Created Successfully", 
        "transaction":data
    }


@app.get('/items/{item_id}')
def get_item(item_id: int):
    return {
        "item": item_id
    }

@app.get('/slow-sync')
def slow_sync():
    time.sleep(8)
    return {
        "message": "slow-sync"
    }

@app.get('/slow-bad')
async def slow_bad(): 
    # this blocks the op
    time.sleep(8)
    return {
        "message": 'slow-bad'
    }

@app.get('/slow-good')
async def slow_good(): 
    await asyncio.sleep(8)
    return {
        "message": 'slow-good'
    }

@app.get("/boom")
def boom():
    result = 1 / 0
    return {"result": result}

@app.get('/tea-pot')
def tea_pot():
    raise HTTPException(
        status_code=404, 
        detail="Not Found"
    )