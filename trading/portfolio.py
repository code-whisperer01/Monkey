class Portfolio:
    def __init__(self):
        self.balance_sol = 5.0
        self.balance_usd = 0.0
        self.positions = {}
        self.history = []

    def update_balance(self, pnl):
        self.balance_usd += pnl

    def add_position(self, token, amount, entry_price):
        self.positions[token] = {
            "amount": amount,
            "entry_price": entry_price
        }

    def remove_position(self, token, exit_price):
        if token not in self.positions:
            return

        pos = self.positions[token]
        pnl = (exit_price - pos["entry_price"]) * pos["amount"]

        self.history.append({
            "token": token,
            "pnl": pnl
        })

        self.update_balance(pnl)
        del self.positions[token]

        return pnl

    def get_summary(self):
        return {
            "balance_usd": self.balance_usd,
            "open_positions": len(self.positions),
            "total_trades": len(self.history)
        }