from dataclasses import dataclass
from typing import Optional

@dataclass
class ValidatedOrder:
    """Dataclass holding normalized, validated order inputs."""
    symbol: str
    side: str
    order_type: str
    quantity: float
    price: Optional[float] = None
    stop_price: Optional[float] = None

def validate_order_input(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None
) -> ValidatedOrder:
    """
    Validates rules for Binance Futures testnet order inputs.
    
    Args:
        symbol: Trading pair symbol (e.g., BTCUSDT).
        side: Direction (BUY or SELL).
        order_type: Type (MARKET, LIMIT, or STOP).
        quantity: Trade quantity.
        price: Required for LIMIT and STOP.
        stop_price: Required for STOP.
        
    Returns:
        ValidatedOrder: A dataclass with clean and normalized field values.
        
    Raises:
        ValueError: When any validation rule fails.
    """
    if not isinstance(symbol, str) or not symbol.endswith("USDT"):
        raise ValueError("Symbol must be a non-empty string ending with 'USDT' (e.g., 'BTCUSDT').")
    
    symbol_upper = symbol.upper()
    side_upper = side.upper()
    order_type_upper = order_type.upper()

    if side_upper not in ("BUY", "SELL"):
        raise ValueError(f"Side must be 'BUY' or 'SELL'. Got: '{side}'.")
        
    if order_type_upper not in ("MARKET", "LIMIT", "STOP"):
        raise ValueError(f"Order type must be 'MARKET', 'LIMIT', or 'STOP'. Got: '{order_type}'.")
        
    if quantity <= 0:
        raise ValueError("Quantity must be a positive float.")
        
    # Max 6 decimal places check - formatting cleanly
    qty_str = str(quantity)
    if "." in qty_str and len(qty_str.split(".")[1]) > 6:
        raise ValueError("Quantity can have a maximum of 6 decimal places.")

    if order_type_upper in ("LIMIT", "STOP"):
        if price is None or price <= 0:
            raise ValueError(f"Price is required and must be positive for {order_type_upper} orders.")
            
    if order_type_upper == "STOP":
        if stop_price is None or stop_price <= 0:
            raise ValueError("Stop price is required and must be positive for STOP orders.")

    return ValidatedOrder(
        symbol=symbol_upper,
        side=side_upper,
        order_type=order_type_upper,
        quantity=quantity,
        price=price,
        stop_price=stop_price
    )
