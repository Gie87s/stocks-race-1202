import os
import sys
import statistics
from collections import deque

# Ensure vendor is on path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

# Constants
CORE_POSITION_SIZE = 245_000_000  # 245 USDC core position size
MICRO_SIZE = 2_000_000   # 2 USDC micro position size
MICRO_EVERY = 30
MICRO_HOLD = 4
SYMBOLS = ["NVDAX", "QQQX", "SPYX", "TSLAX"]

# State
hist = {s: deque(maxlen=60) for s in SYMBOLS}
micro_lots = {} # symbol -> {seq, qty}
last_micro_seq = -1

def zof(history, n):
    if len(history) < n:
        return 0
    data = list(history)[-n:]
    mean = statistics.mean(data)
    stdev = statistics.stdev(data)
    if stdev == 0:
        return 0
    return (data[-1] - mean) / stdev

def get_micro_qty(symbol, state, target_val):
    price = state.close(symbol)
    if price is None or price == 0:
        return 0
    
    # qty = MICRO_SIZE * 10 ** (qty_scale + price_scale) // (close * 10 ** quote_scale)
    s = state.symbols[symbol]
    qty = target_val * 10**(s["qty_scale"] + s["price_scale"]) // (price * 10**state.hello["capital"]["quote_scale"])
    return qty

def on_batch(state, batch):
    global last_micro_seq
    
    orders = []
    
    # Update history
    for bar in batch["bars"]:
        if bar["symbol"] in hist:
            hist[bar["symbol"]].append(int(bar["c"]))
            
    if state.warming_up:
        return []
    
    # CORE SLEEVE
    if state.seq == state.warmup_bars:
        for s in SYMBOLS:
            # We need to figure out the qty for 245 USDC
            price = state.close(s)
            if price:
                # Based on the formula in SDK:
                # value = qty * price * 10 ** quote_scale // 10 ** (qty_scale + price_scale)
                # qty = value * 10 ** (qty_scale + price_scale) // (price * 10 ** quote_scale)
                s_info = state.symbols[s]
                qty = CORE_POSITION_SIZE * 10**(s_info["qty_scale"] + s_info["price_scale"]) // (price * 10**state.hello["capital"]["quote_scale"])
                
                orders.append({
                    "side": "buy",
                    "symbol": s,
                    "notional_quote_units": CORE_POSITION_SIZE,
                    "max_slippage_bps": 200
                })
    
    # MICRO SLEEVE
    if state.seq - last_micro_seq >= MICRO_EVERY:
        # Sell matured
        to_sell = [s for s, lot in micro_lots.items() if state.seq - lot["seq"] >= MICRO_HOLD]
        for s in to_sell:
            lot = micro_lots[s]
            orders.append({
                "side": "sell",
                "symbol": s,
                "qty": lot["qty"],
                "max_slippage_bps": 200
            })
            del micro_lots[s]
        
        # Buy fresh
        # Lowest 30-bar z-score
        z_scores = {s: zof(hist[s], 30) for s in SYMBOLS if len(hist[s]) >= 30}
        if z_scores:
            best_s = min(z_scores, key=z_scores.get)
            
            qty = get_micro_qty(best_s, state, MICRO_SIZE)
            if qty > 0:
                orders.append({
                    "side": "buy",
                    "symbol": best_s,
                    "notional_quote_units": MICRO_SIZE,
                    "max_slippage_bps": 200
                })
                micro_lots[best_s] = {"seq": state.seq, "qty": qty}
                last_micro_seq = state.seq
                
    return orders

makefun_bars.run(on_batch)
