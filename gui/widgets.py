from PyQt6.QtWidgets import QListWidget, QLabel, QFrame, QVBoxLayout, QDialog, QListWidgetItem, QTextEdit
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont

class TokenListWidget(QListWidget):
    def __init__(self):
        super().__init__()
        self.token_data = {}  # Store token holder data
        self.token_items = {}  # Track items by token name
        self.itemDoubleClicked.connect(self.show_token_details)

    def add_token(self, token_name, score, volume=0, holders=None):
        # Display token with score and volume formatted nicely
        item_text = f"🚀 {token_name} | Score: {score:.2f} | Vol: ${volume:,.0f}"
        item = QListWidgetItem(item_text)
        self.addItem(item)
        
        # Track item by token name for updates
        self.token_items[token_name] = item
        
        # Store holder data for this token
        self.token_data[token_name] = holders or []

    def update_token(self, token_name, score, volume=0):
        """Update existing token display with new score and volume"""
        if token_name in self.token_items:
            item_text = f"🚀 {token_name} | Score: {score:.2f} | Vol: ${volume:,.0f}"
            self.token_items[token_name].setText(item_text)
        else:
            # If token doesn't exist, add it
            self.add_token(token_name, score, volume)

    def show_token_details(self, item):
        try:
            # Extract token name from the display text
            text = item.text()
            token_name = text.split(" | ")[0].replace("🚀 ", "").strip()
            
            holders = self.token_data.get(token_name, [])
            
            # Create and show details dialog
            dialog = QDialog(self)
            dialog.setWindowTitle(f"Holders - {token_name}")
            dialog.setGeometry(100, 100, 400, 300)
            
            layout = QVBoxLayout()
            
            # Header
            header = QLabel(f"👥 INVESTORS IN {token_name.upper()}")
            header.setStyleSheet("font-weight: bold; font-size: 12px; margin-bottom: 10px;")
            layout.addWidget(header)
            
            if holders:
                total_invested = sum(h.get('amount', 0) for h in holders)
                for holder in holders:
                    name = holder.get('name', 'Unknown')
                    amount = holder.get('amount', 0)
                    percentage = (amount / total_invested * 100) if total_invested > 0 else 0
                    holder_text = f"💵 {name}: ${amount:,.2f} ({percentage:.1f}%)"
                    label = QLabel(holder_text)
                    layout.addWidget(label)
                
                total_label = QLabel(f"\n📊 Total Invested: ${total_invested:,.2f}")
                total_label.setStyleSheet("font-weight: bold;")
                layout.addWidget(total_label)
            else:
                no_data = QLabel("No holder data available")
                no_data.setStyleSheet("color: gray;")
                layout.addWidget(no_data)
            
            layout.addStretch()
            dialog.setLayout(layout)
            dialog.exec()
        except Exception as e:
            print(f"Error showing token details: {e}")


class PortfolioWidget(QFrame):
    def __init__(self):
        super().__init__()

        self.layout = QVBoxLayout()

        # Portfolio Header
        header = QLabel("💰 PORTFOLIO SUMMARY")
        header.setStyleSheet("font-weight: bold; font-size: 12px;")
        self.layout.addWidget(header)

        self.balance_label = QLabel("Balance: 0 USD")
        self.positions_label = QLabel("Open Positions: 0")
        self.trades_label = QLabel("Total Trades: 0")

        self.layout.addWidget(self.balance_label)
        self.layout.addWidget(self.positions_label)
        self.layout.addWidget(self.trades_label)

        self.setLayout(self.layout)

    def update_data(self, portfolio):
        summary = portfolio.get_summary()

        self.balance_label.setText(f"Balance: {summary['balance_usd']:.2f} USD")
        self.positions_label.setText(f"Open Positions: {summary['open_positions']}")
        self.trades_label.setText(f"Total Trades: {summary['total_trades']}")


class PortfolioDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.paper_engine = None
        self.current_prices = {}
        self.setWindowTitle("📈 TRADING PORTFOLIO")
        self.setGeometry(100, 100, 600, 500)
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QTextEdit {
                background-color: #0d0d0d;
                color: #00ff00;
                font-family: 'Courier New', monospace;
                border: 1px solid #333;
            }
        """)
        
        layout = QVBoxLayout()
        
        # Terminal display
        self.terminal = QTextEdit()
        self.terminal.setReadOnly(True)
        font = QFont("Courier New", 10)
        self.terminal.setFont(font)
        
        layout.addWidget(self.terminal)
        self.setLayout(layout)
        
        self.refresh_display()
    
    def set_paper_engine(self, paper_engine):
        """Set the paper engine reference"""
        self.paper_engine = paper_engine
        self.refresh_display()
    
    def refresh_display(self):
        """Refresh the terminal display with current trades"""
        if not self.paper_engine:
            self.terminal.setText("No trading engine connected...")
            return
        
        output = "╔════════════════════════════════════════════════════════════╗\n"
        output += "║          💰 ACTIVE TRADING PORTFOLIO 💰                   ║\n"
        output += "╚════════════════════════════════════════════════════════════╝\n\n"
        
        trades = self.paper_engine.trade_history
        
        if not trades:
            output += "  [No trades yet]\n"
        else:
            output += f"{'Token':<15} {'Entry':<12} {'Amount':<12} {'Current P&L':<15}\n"
            output += "─" * 60 + "\n"
            
            for trade in trades:
                token = trade.get("token", "Unknown")
                entry = trade.get("entry", 0)
                amount = trade.get("amount", 0)
                pnl = trade.get("pnl", 0)
                status = trade.get("status", "UNKNOWN")
                
                # Get current price if available
                current_price = self.current_prices.get(token, entry)
                
                # Calculate current P&L for open trades
                if status == "OPEN":
                    current_pnl = (current_price - entry) * amount
                    pnl_text = f"${current_pnl:.2f}"
                    pnl_color = "🟢" if current_pnl >= 0 else "🔴"
                else:
                    pnl_text = f"${pnl:.2f}"
                    pnl_color = "✅" if pnl >= 0 else "❌"
                
                output += f"  {token:<13} ${entry:<11.2f} {amount:<11.2f} {pnl_color} {pnl_text:<13} [{status}]\n"
        
        output += "\n" + "─" * 60 + "\n"
        
        # Summary
        total_pnl = sum(t.get("pnl", 0) for t in trades if t.get("status") == "CLOSED")
        output += f"\n📊 Total P&L (Closed): ${total_pnl:.2f}\n"
        output += f"💼 Total Trades: {len(trades)}\n"
        output += f"📈 Open Trades: {len([t for t in trades if t.get('status') == 'OPEN'])}\n"
        
        self.terminal.setText(output)
    
    def update_with_prices(self, current_prices):
        """Update display with current prices for open trades"""
        self.current_prices = current_prices
        self.refresh_display()