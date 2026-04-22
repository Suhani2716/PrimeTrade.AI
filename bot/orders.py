from typing import Dict, Any
from .client import BinanceFuturesClient, BinanceAPIError
from .validators import ValidatedOrder
from .logging_config import get_logger

logger = get_logger(__name__)

def place_order(client: BinanceFuturesClient, validated: ValidatedOrder) -> Dict[str, Any]:
    """
    Submits a previously validated order configuration utilizing a Binance client map.
    
    Args:
        client (BinanceFuturesClient): Initialized client instance.
        validated (ValidatedOrder): Fully validated order request context.
        
    Returns:
        Dict: Clean outcome dictionary summarizing the resulting order data.
        
    Raises:
        BinanceAPIError: On failing API operations.
    """
    logger.info(f"Preparing to place {validated.order_type} {validated.side} order for {validated.quantity} {validated.symbol}.")
    
    try:
        response = client.place_order(
            symbol=validated.symbol,
            side=validated.side,
            order_type=validated.order_type,
            quantity=validated.quantity,
            price=validated.price,
            stop_price=validated.stop_price
        )
        
        # Cleanly returned result summary mapping
        result = {
            "order_id": response.get("orderId"),
            "symbol": response.get("symbol"),
            "side": response.get("side"),
            "type": response.get("type"),
            "status": response.get("status"),
            "orig_qty": float(response.get("origQty", 0.0) or 0.0),
            "price": float(response.get("price", 0.0) or 0.0),
            "executed_qty": float(response.get("executedQty", 0.0) or 0.0),
            "avg_price": float(response.get("avgPrice", 0.0) or 0.0)
        }
        
        logger.info(f"Order successfully placed. Order ID: {result.get('order_id')}")
        return result
        
    except BinanceAPIError as e:
        logger.error(f"Failed to place {validated.order_type} order. Reason: {e.message}")
        raise e
