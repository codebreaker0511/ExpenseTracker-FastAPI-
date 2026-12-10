from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from datetime import date
from typing import Literal, Annotated
from decimal import Decimal
from pydantic import StringConstraints, ConfigDict

app = FastAPI()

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

@app.get('/health')
def health():
    return {
        "status": "ok"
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