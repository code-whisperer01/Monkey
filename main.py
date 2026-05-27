import sys
from PyQt6.QtWidgets import QApplication, QMessageBox

from gui.dashboard import Dashboard
from api.websocket_client import PumpPortalClient
from trading.paper_engine import PaperTradingEngine
from trading.strategy import Strategy

app = QApplication(sys.argv)
window = Dashboard()
window.show()

paper_engine = PaperTradingEngine()
strategy = Strategy()

# Connect paper engine to dashboard for portfolio tracking
window.set_paper_engine(paper_engine)

tokens = []
displayed_tokens = {}  # Track which tokens are displayed
volume_alerts = set()  # Track which tokens have alerted at 10k


def show_alert(title, message):
    """Show alert dialog for volume milestone"""
    msg = QMessageBox()
    msg.setWindowTitle(title)
    msg.setText(message)
    msg.setStyleSheet("""
        QMessageBox {
            background-color: #2b2b2b;
        }
        QMessageBox QLabel {
            color: #ffffff;
        }
        QMessageBox QPushButton {
            background-color: #0066cc;
            color: white;
            border: none;
            padding: 5px;
            border-radius: 3px;
            min-width: 60px;
        }
        QMessageBox QPushButton:hover {
            background-color: #0052a3;
        }
    """)
    msg.exec()


def handle_token(data):
    # Debug: print the data to see what fields are available
    print(f"API Response: {data}")
    
    # Try different field names for token name/symbol
    token_name = data.get("symbol") or data.get("name") or data.get("mint") or "Unknown"
    volume = data.get("volume") or data.get("totalVolume") or 0
    
    if token_name == "Unknown":
        print(f"Warning: Could not find token name in data. Available keys: {list(data.keys())}")
        return

    token = {
        "name": token_name,
        "volume": volume,
        "trades": data.get("trades", 0),
        "buys": data.get("buys", 0)
    }

    # Update or add token to list
    existing_idx = next((i for i, t in enumerate(tokens) if t["name"] == token_name), None)
    if existing_idx is not None:
        tokens[existing_idx] = token
    else:
        tokens.append(token)

    selected = strategy.select_trade(tokens)

    if selected:
        token_name = selected["name"]
        score = selected.get("score", 0)
        volume = selected.get("volume", 0)

        # Update or add token display
        if token_name in displayed_tokens:
            window.update_token(token_name, score, volume)
        else:
            window.add_token(token_name, score, volume)
            displayed_tokens[token_name] = True
            window.log(f"New Top Token: {token_name}")

        window.log(f"📊 {token_name} - Score: {score:.2f}, Vol: ${volume:,.0f}")

        # Alert when volume reaches 10k
        if volume >= 10000 and token_name not in volume_alerts:
            volume_alerts.add(token_name)
            show_alert(
                f"🚀 VOLUME ALERT",
                f"{token_name} has reached ${volume:,.0f}!\n\nThis token hit 10k volume milestone!"
            )

        if not paper_engine.active_trade:
            paper_engine.open_trade(
                token_name,
                1.0,
                0.05
            )
            window.log(f"✅ Simulated trade opened on {token_name}")


client = PumpPortalClient(handle_token)
client.start()

sys.exit(app.exec())