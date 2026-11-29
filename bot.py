import os, json, asyncio, websockets
TOKEN = os.getenv("DERIV_TOKEN")
APP_ID = 1089
SYMBOLS = {"frxEURUSD": "EUR/USD", "frxXAUUSD": "GOLD"}
STAKE = 1.0
async def get_rsi(ws, symbol):
    await ws.send(json.dumps({"ticks_history": symbol, "count": 15, "end": "latest", "style": "ticks"}))
    data = json.loads(await ws.recv())
    prices = [float(x) for x in data.get("history", {}).get("prices", [])]
    if len(prices) < 15: return 50
    gains = [max(0, prices[i]-prices[i-1]) for i in range(1, len(prices))]
    losses = [max(0, prices[i-1]-prices[i]) for i in range(1, len(prices))]
    ag = sum(gains)/len(gains); al = sum(losses)/len(losses)
    if al == 0: return 90
    rs = ag/al
    return 100 - (100/(1+rs))
async def trade(ws, symbol, direction):
    req = {"buy": 1, "price": STAKE, "parameters": {"amount": STAKE, "basis": "stake", "contract_type": direction, "currency": "USD", "duration": 5, "duration_unit": "t", "symbol": symbol}}
    await ws.send(json.dumps(req))
    print(await ws.recv())
async def main():
    trades = 0
    async with websockets.connect(f"wss://ws.binaryws.com/websockets/v3?app_id={APP_ID}") as ws:
        await ws.send(json.dumps({"authorize": TOKEN}))
        print(await ws.recv())
        print("PaulBot Auto CONNECTED DEMO")
        while trades < 10:
            for symbol in SYMBOLS:
                rsi = await get_rsi(ws, symbol)
                print(f"{SYMBOLS[symbol]} RSI {rsi:.1f}")
                if rsi < 30:
                    await trade(ws, symbol, "CALL"); trades += 1
                elif rsi > 70:
                    await trade(ws, symbol, "PUT"); trades += 1
                await asyncio.sleep(2)
            await asyncio.sleep(10)
asyncio.run(main())
