import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional
from dotenv import load_dotenv

from bot import (
    BinanceFuturesClient, 
    BinanceAPIError, 
    validate_order_input, 
    place_order
)
from bot.logging_config import get_logger

load_dotenv()
logger = get_logger("server")

app = FastAPI(title="Binance Futures Web Dashboard")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure static dir exists
os.makedirs("static", exist_ok=True)

# Mount static folder
app.mount("/static", StaticFiles(directory="static"), name="static")

class OrderRequest(BaseModel):
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None

@app.get("/", response_class=HTMLResponse)
async def read_root():
    try:
        with open("static/dashboard.html", "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="Dashboard HTML not found in static folder. Have you created static/dashboard.html?", status_code=404)

@app.post("/api/place-order")
async def api_place_order(req: OrderRequest):
    try:
        validated_order = validate_order_input(
            symbol=req.symbol,
            side=req.side,
            order_type=req.order_type,
            quantity=req.quantity,
            price=req.price,
            stop_price=req.stop_price
        )
        
        client = BinanceFuturesClient()
        result = place_order(client, validated_order)
        return JSONResponse(content={"success": True, "result": result})
        
    except ValueError as ve:
        return JSONResponse(content={"success": False, "error": str(ve)})
    except BinanceAPIError as api_err:
        return JSONResponse(content={
            "success": False, 
            "error": api_err.message
        })
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return JSONResponse(content={"success": False, "error": "Internal server error connecting to exchange"})

@app.get("/api/logs")
async def get_logs():
    log_path = os.path.join("logs", "trading_bot.log")
    if not os.path.exists(log_path):
        return JSONResponse(content=[])
        
    try:
        with open(log_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
            
        # Get last 50 lines
        last_lines = lines[-50:]
        return JSONResponse(content=[line.strip() for line in last_lines])
    except Exception as e:
        logger.error(f"Error reading logs: {e}")
        return JSONResponse(content=[])
