import requests
import yfinance as yf
from loguru import logger

class PriceFetcher:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        })
        self.cookies_initialized = False

    def _init_cookies(self):
        try:
            self.session.get("https://www.nseindia.com", timeout=10)
            self.cookies_initialized = True
        except Exception as e:
            logger.warning(f"Failed to initialize NSE cookies: {e}")

    def get_live_quote(self, symbol: str):
        if not self.cookies_initialized:
            self._init_cookies()
        
        url = f"https://www.nseindia.com/api/quote-equity?symbol={symbol.upper()}"
        try:
            response = self.session.get(url, timeout=5)
            if response.status_code == 200:
                data = response.json()
                price_info = data.get('priceInfo', {})
                return {
                    "symbol": symbol.upper(),
                    "LTP": price_info.get('lastPrice'),
                    "change%": price_info.get('pChange'),
                    "volume": data.get('marketDeptOrderBook', {}).get('tradeInfo', {}).get('totalTradedVolume'),
                    "52w_high": data.get('metadata', {}).get('high52'),
                    "52w_low": data.get('metadata', {}).get('low52'),
                    "source": "NSE Live JSON API"
                }
        except Exception as e:
            logger.warning(f"Primary NSE API failed for {symbol}, running Yahoo Finance fallback... {e}")
        
        try:
            ticker = yf.Ticker(f"{symbol.upper()}.NS")
            info = ticker.fast_info
            return {
                "symbol": symbol.upper(),
                "LTP": round(info.last_price, 2),
                "change%": round(((info.last_price - info.previous_close) / info.previous_close) * 100, 2) if info.previous_close else 0,
                "volume": info.last_volume,
                "52w_high": round(info.year_high, 2),
                "52w_low": round(info.year_low, 2),
                "source": "Yahoo Finance Fallback (15-min delay)"
            }
        except Exception as e:
            logger.error(f"All price discovery strategies failed: {e}")
            return {"error": "Price unavailable - check NSE directly."}