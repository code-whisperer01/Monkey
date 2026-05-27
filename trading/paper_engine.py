class PaperTradingEngine:
    def __init__(self):
        self.balance_sol = 5
        self.active_trade = None
        self.trade_history = []

    def open_trade(self, token_name, entry_price, amount_sol):
        if self.active_trade:
            return

        self.active_trade = {
            "token": token_name,
            "entry": entry_price,
            "amount": amount_sol,
            "status": "OPEN"
        }

        print(f"Opened simulated trade on {token_name}")

    def monitor_trade(self, current_price):
        if not self.active_trade:
            return

        entry = self.active_trade["entry"]
        amount = self.active_trade["amount"]

        pnl = (current_price - entry) * amount

        if pnl >= 10:
            self.close_trade(current_price, pnl)

    def close_trade(self, exit_price, pnl):
        self.active_trade["exit"] = exit_price
        self.active_trade["pnl"] = pnl
        self.active_trade["status"] = "CLOSED"

        self.trade_history.append(self.active_trade)

        print(f"Trade closed with PnL: ${pnl}")

        self.active_trade = None