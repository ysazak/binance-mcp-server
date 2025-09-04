import httpx
from datetime import datetime, timezone
import os

# Constants for the Binance API
BINANCE_API_URL = os.getenv("BINANCE_API_URL", "https://api.binance.com/api/v3/")
USER_AGENT = "mcp-binance-server/1.0"

# --- API Helper Functions ---
async def make_binance_request(endpoint: str, params: dict = None) -> dict:
    """Makes an asynchronous request to the Binance API."""
    headers = {"User-Agent": USER_AGENT}
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                f"{BINANCE_API_URL}{endpoint}", headers=headers, params=params
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPError as e:
            raise RuntimeError(f"API request failed: {e}")
        except Exception as e:
            raise RuntimeError(f"An unexpected error occurred: {e}")
        

async def get_average_price_for_datetime(symbol: str, datetime_str: str) -> float:
    """
    Fetches 1-minute candlestick data from Binance API and calculates the average price.
    The average price is the midpoint of the high and low prices for that minute.
    """
    try:
        # Convert ISO 8601 string to Unix timestamp in milliseconds
        dt_object = datetime.fromisoformat(datetime_str.replace('Z', '+00:00'))
        start_time_ms = int(dt_object.timestamp() * 1000)
        end_time_ms = start_time_ms + 60000 # 1 minute window

        params = {
            'symbol': symbol.upper(),
            'interval': '1m',
            'startTime': start_time_ms,
            'endTime': end_time_ms
        }
        
        candlesticks = await make_binance_request("klines", params)
        
        if not candlesticks or len(candlesticks) == 0:
            raise ValueError("No candlestick data found for the specified datetime.")

        # Candlestick data format: [open_time, open_price, high_price, low_price, ...]
        candlestick = candlesticks[0]
        high_price = float(candlestick[2])
        low_price = float(candlestick[3])
        
        average_price = (high_price + low_price) / 2
        return average_price
        
    except Exception as e:
        raise RuntimeError(f"Failed to get average price for {symbol}: {e}")

make_binance_request = make_binance_request
get_average_price_for_datetime = get_average_price_for_datetime