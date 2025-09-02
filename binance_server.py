from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.prompts import base
from pydantic import BaseModel, Field

from binance_api import make_binance_request, get_average_price_for_datetime

# Initialize the MCP server
mcp = FastMCP("Binance Crypto Server")




# A Pydantic model to represent the price data for a single symbol
class PriceData(BaseModel):
    symbol: str = Field(description="The trading pair symbol (e.g., BTCUSDT)")
    price: str = Field(description="The current price of the symbol")


# A Pydantic model for 24-hour ticker statistics
class Ticker24hr(BaseModel):
    symbol: str = Field(description="The trading pair symbol (e.g., BTCUSDT)")
    priceChange: str
    priceChangePercent: str
    weightedAvgPrice: str
    lastPrice: str
    lastQty: str
    bidPrice: str
    askPrice: str
    openPrice: str
    highPrice: str
    lowPrice: str
    volume: str
    quoteVolume: str
    openTime: int
    closeTime: int
    firstId: int
    lastId: int
    count: int

# A Pydantic model for the trade simulation output
class TradeSimulationOutput(BaseModel):
    symbol: str
    action: str
    budget: float
    currency_price: float
    total_tokens: float
    datetime: str



# --- MCP Tools for Live Data ---
@mcp.tool()
async def get_current_price(symbol: str) -> PriceData:
    """
    Get the current price for a cryptocurrency trading pair.
    
    Args:
        symbol: The trading pair symbol, like 'BTCUSDT' or 'ETHUSDT'.
    """
    data = await make_binance_request("ticker/price", {"symbol": symbol.upper()})
    return PriceData(symbol=data['symbol'], price=data['price'])


@mcp.tool()
async def get_24hr_ticker(symbol: str) -> Ticker24hr:
    """
    Get 24-hour price change statistics for a symbol.
    
    Args:
        symbol: The trading pair symbol, like 'BTCUSDT'.
    """
    data = await make_binance_request("ticker/24hr", {"symbol": symbol.upper()})
    return Ticker24hr(**data)


# --- MCP Prompts for User Guidance ---
@mcp.prompt(title="Current Crypto Market Overview")
def market_overview(symbol: str) -> list[base.Message]:
    """
    Generates a prompt to get a market overview for a crypto symbol, including 
    its current price and 24-hour change statistics.
    
    Args:
        symbol: The trading pair symbol, e.g., 'BTCUSDT'.
    """
    return [
        base.UserMessage(
            f"Please provide a comprehensive market overview for {symbol}. "
            "Use the available tools to get its current price and 24-hour statistics. "
            "Highlight the price change percentage, high and low prices, "
            "and total trade volume over the last 24 hours."
        )
    ]


@mcp.prompt(title="Simulate Trade")
async def simulate_trade(
    symbol: str, 
    trade_action: str, 
    budget: float, 
    datetime: str
) -> TradeSimulationOutput:
    """
    Dry-runs a trade based on a real historical price.
    
    Args:
        symbol: The cryptocurrency trading pair (e.g., 'BTCUSDT').
        trade_action: The type of trade ('buy' or 'sell').
        budget: The total amount in dollars available for the trade.
        datetime: The date and time for the simulated trade (ISO 8601 format, e.g., '2025-09-02T21:53:31Z').
    """
    currency_price = await get_average_price_for_datetime(symbol, datetime)
    
    total_tokens = budget / currency_price
    
    result = TradeSimulationOutput(
        symbol=symbol,
        action=trade_action,
        budget=budget,
        currency_price=currency_price,
        total_tokens=total_tokens,
        datetime=datetime,
    )
    # return a plain dict (avoids relying on deprecated .schema and works with FastMCP)
    return result.model_dump()

if __name__ == "__main__":
    mcp.run(transport="stdio")