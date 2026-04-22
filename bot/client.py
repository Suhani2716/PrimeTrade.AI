import os
import time
import urllib.parse
import hmac
import hashlib
import httpx
from typing import Optional, Dict, Any
from dotenv import load_dotenv

from .logging_config import get_logger

load_dotenv()

class BinanceAPIError(Exception):
    """Custom exception raised for Binance API errors."""
    def __init__(self, message: str, status_code: int, response_body: str):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.response_body = response_body

class BinanceFuturesClient:
    """HTTP client wrapper for the Binance Futures REST API (Testnet)."""

    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self):
        """Initializes the client using API credentials from environment variables."""
        self.api_key = os.environ.get("BINANCE_API_KEY")
        self.api_secret = os.environ.get("BINANCE_API_SECRET")
        self._logger = get_logger(__name__)

        if not self.api_key or not self.api_secret:
            self._logger.warning("BINANCE_API_KEY or BINANCE_API_SECRET environment variables are missing.")

        self._client = httpx.Client(
            base_url=self.BASE_URL,
            headers={"X-MBX-APIKEY": self.api_key} if self.api_key else {}
        )

    def _sign_request(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Signs the request parameters with an HMAC SHA256 signature using the API secret.
        
        Args:
            params (Dict[str, Any]): The payload parameters to be signed.
            
        Returns:
            Dict[str, Any]: The payload with the timestamp and signature included.
            
        Raises:
            ValueError: If the secret is not available.
        """
        if not self.api_secret:
            raise ValueError("API secret not configured.")
            
        params_with_ts = params.copy()
        params_with_ts['timestamp'] = int(time.time() * 1000)
        
        query_string = urllib.parse.urlencode(params_with_ts, doseq=True)
        signature = hmac.new(
            self.api_secret.encode('utf-8'),
            msg=query_string.encode('utf-8'),
            digestmod=hashlib.sha256
        ).hexdigest()
        
        params_with_ts['signature'] = signature
        return params_with_ts

    def _request(self, method: str, endpoint: str, params: Optional[Dict[str, Any]] = None, signed: bool = False) -> Dict[str, Any]:
        """
        Executes HTTP requests wrapping `httpx`, handling signatures and logging.
        
        Args:
            method (str): HTTP method (e.g., GET, POST).
            endpoint (str): The API path.
            params (Optional[Dict]: Parameters to include in the query string or body.
            signed (bool): Whether to sign the request.
            
        Returns:
            Dict: JSON response body parsed as a dictionary.
            
        Raises:
            BinanceAPIError: If a non-2xx status code is returned.
        """
        payload = params or {}
        if signed:
            payload = self._sign_request(payload)

        # Log out-going without logging signature if possible (or truncate signature).
        sanitized_params = {k: ("***" if k == "signature" else v) for k, v in payload.items()}
        self._logger.info(f"Sending {method} {endpoint} with params: {sanitized_params}")
        
        try:
            if method.upper() == "GET":
                response = self._client.request(method, endpoint, params=payload)
            else:
                # Binance Futures POST endpoints expect parameters as query string usually, or form
                response = self._client.request(method, endpoint, params=payload)
        except httpx.RequestError as exc:
            self._logger.error(f"Network error while requesting {exc.request.url!r}.")
            raise exc

        # Truncate response for log
        body_snippet = response.text[:200] + "..." if len(response.text) > 200 else response.text
        self._logger.info(f"Response: {response.status_code} - {body_snippet}")

        if not response.is_success:
            error_msg = f"Binance API operation failed: {response.reason_phrase}"
            try:
                data = response.json()
                if "msg" in data:
                    raw_msg = data["msg"]
                    # User-friendly translations
                    if "notional must be no smaller than" in raw_msg.lower():
                        error_msg = "Order size is too small. The total trade value (Quantity × Price) must be at least $50 USDT."
                    elif "margin is insufficient" in raw_msg.lower():
                        error_msg = "Insufficient testnet balance to place this order. Try a smaller quantity."
                    elif "order type not supported" in raw_msg.lower():
                        error_msg = "This specific order configuration is not supported. Try using a standard MARKET or LIMIT order."
                    else:
                        error_msg = raw_msg
            except Exception:
                pass
                
            raise BinanceAPIError(
                message=error_msg,
                status_code=response.status_code,
                response_body=response.text
            )

        return response.json()

    def get_exchange_info(self, symbol: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieves exchange routing and rules details.
        
        Args:
            symbol: Single symbol to query exclusively (optional).
            
        Returns:
            Dict: Complete exchange/symbol rules response.
        """
        params = {}
        if symbol:
            params['symbol'] = symbol
        return self._request("GET", "/fapi/v1/exchangeInfo", params=params, signed=False)

    def place_order(
        self,
        symbol: str, 
        side: str, 
        order_type: str, 
        quantity: float, 
        price: Optional[float] = None, 
        stop_price: Optional[float] = None, 
        time_in_force: str = "GTC"
    ) -> Dict[str, Any]:
        """
        Places a new order in the Binance Futures testnet.
        
        Args:
            symbol (str): Trading pair symbol.
            side (str): BUY or SELL.
            order_type (str): MARKET, LIMIT, STOP.
            quantity (float): Trade quantity.
            price (float, optional): Exact price.
            stop_price (float, optional): Trigger price.
            time_in_force (str): GTC / IOC / FOK. Default GTC.
            
        Returns:
            Dict: Created order payload containing order ID and execution state.
        """
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity
        }
        
        if order_type in ("LIMIT", "STOP"):
            params["timeInForce"] = time_in_force
            if price is not None:
                params["price"] = price

        if order_type == "STOP":
            if stop_price is not None:
                params["stopPrice"] = stop_price

        return self._request("POST", "/fapi/v1/order", params=params, signed=True)

    def get_order(self, symbol: str, order_id: int) -> Dict[str, Any]:
        """
        Retrieves state about a previously placed order.
        
        Args:
            symbol (str): The symbol for the queried order.
            order_id (int): Valid system order identifier.
            
        Returns:
            Dict: Order state payload.
        """
        params = {
            "symbol": symbol,
            "orderId": order_id
        }
        return self._request("GET", "/fapi/v1/order", params=params, signed=True)
