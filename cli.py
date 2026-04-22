import sys
import typer
from typing import Optional
from rich.console import Console
from rich.table import Table
import httpx

from bot import (
    BinanceFuturesClient, 
    BinanceAPIError, 
    validate_order_input, 
    place_order
)

app = typer.Typer(help="Binance Futures CLI Trading Bot")
console = Console()

@app.command("place")
def place(
    symbol: str = typer.Option(..., "--symbol", help="Trading pair symbol (e.g., BTCUSDT)"),
    side: str = typer.Option(..., "--side", help="BUY or SELL"),
    order_type: str = typer.Option(..., "--type", help="MARKET, LIMIT, or STOP"),
    qty: float = typer.Option(..., "--qty", help="Quantity to trade"),
    price: Optional[float] = typer.Option(None, "--price", help="Target price for LIMIT/STOP orders"),
    stop_price: Optional[float] = typer.Option(None, "--stop-price", help="Trigger stop price for STOP orders")
):
    """
    Submits a new order onto the Binance Futures Testnet based on provided CLI rules.
    """
    
    table = Table(title="📋 Order Request Summary")
    table.add_column("Field", style="cyan", no_wrap=True)
    table.add_column("Value", style="magenta")
    
    table.add_row("Symbol", symbol)
    table.add_row("Side", side)
    table.add_row("Type", order_type)
    table.add_row("Quantity", str(qty))
    table.add_row("Price", str(price) if price else "N/A")
    table.add_row("Stop Price", str(stop_price) if stop_price else "N/A")
    console.print(table)

    try:
        # Format mapping correctly.
        validated_order = validate_order_input(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=qty,
            price=price,
            stop_price=stop_price
        )
    except ValueError as ve:
        console.print(f"[bold red]Validation Error:[/bold red] {ve}")
        raise typer.Exit(code=1)

    try:
        client = BinanceFuturesClient()
        result = place_order(client, validated_order)
        
        status = result.get('status')
        if status in ("NEW", "FILLED", "PARTIALLY_FILLED"):
            console.print(f"✅ [bold green]Success:[/bold green] Order ID {result['order_id']} | Status: {status} | Executed Qty: {result['executed_qty']} | Avg Price: {result['avg_price']}")
        else:
            console.print(f"❌ [bold yellow]Result:[/bold yellow] Order ID {result.get('order_id', 'N/A')} | Status: {status} | Executed Qty: {result.get('executed_qty', 0.0)} | Avg Price: {result.get('avg_price', 0.0)}")
            
    except BinanceAPIError as api_err:
        console.print(f"[bold red]Binance API Error:[/bold red] {api_err.message}")
        console.print(f"[yellow]Status Code:[/yellow] {api_err.status_code}")
        console.print(f"[dim]Body: {api_err.response_body}[/dim]")
        raise typer.Exit(code=1)
    except httpx.RequestError:
        console.print("[bold red]Network Error:[/bold red] Network failure occurred connecting to Binance.")
        raise typer.Exit(code=1)
    except ValueError as e:
        # e.g., missing secrets
        console.print(f"[bold red]Configuration Error:[/bold red] {e}")
        raise typer.Exit(code=1)

if __name__ == "__main__":
    app()
