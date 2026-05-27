from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextEdit
)
from gui.widgets import TokenListWidget, PortfolioDialog

class Dashboard(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Pump.fun AI Paper Trader")
        self.resize(900, 600)
        
        self.portfolio_dialog = None

        layout = QVBoxLayout()

        # Portfolio Section with Button
        portfolio_layout = QHBoxLayout()
        portfolio_header = QLabel("📊 PORTFOLIO")
        portfolio_header.setStyleSheet("font-weight: bold; font-size: 14px;")
        self.portfolio_btn = QPushButton("View Trades")
        self.portfolio_btn.setStyleSheet("background-color: #0066cc; color: white; padding: 5px; border-radius: 3px;")
        self.portfolio_btn.clicked.connect(self.show_portfolio)
        portfolio_layout.addWidget(portfolio_header)
        portfolio_layout.addStretch()
        portfolio_layout.addWidget(self.portfolio_btn)
        layout.addLayout(portfolio_layout)
        
        self.balance_label = QLabel("Balance: 5 SOL")
        layout.addWidget(self.balance_label)

        # Token Ranking Section
        token_header = QLabel("🎯 TOP TOKENS")
        token_header.setStyleSheet("font-weight: bold; font-size: 14px; margin-top: 10px;")
        self.token_list = TokenListWidget()
        layout.addWidget(token_header)
        layout.addWidget(self.token_list)

        # Activity Logs Section
        logs_header = QLabel("📝 ACTIVITY LOG")
        logs_header.setStyleSheet("font-weight: bold; font-size: 14px; margin-top: 10px;")
        self.logs = QTextEdit()
        self.logs.setReadOnly(True)
        layout.addWidget(logs_header)
        layout.addWidget(self.logs)

        self.setLayout(layout)

    def add_token(self, token_name, score=0, volume=0, holders=None):
        self.token_list.add_token(token_name, score, volume, holders)

    def update_token(self, token_name, score=0, volume=0):
        self.token_list.update_token(token_name, score, volume)

    def set_paper_engine(self, paper_engine):
        """Set reference to paper engine for portfolio tracking"""
        self.paper_engine = paper_engine
        if self.portfolio_dialog:
            self.portfolio_dialog.set_paper_engine(paper_engine)

    def show_portfolio(self):
        """Open portfolio dialog"""
        if self.portfolio_dialog is None or not self.portfolio_dialog.isVisible():
            self.portfolio_dialog = PortfolioDialog(self)
            if hasattr(self, 'paper_engine'):
                self.portfolio_dialog.set_paper_engine(self.paper_engine)
            self.portfolio_dialog.show()

    def update_portfolio_trades(self, current_prices):
        """Update portfolio with current prices"""
        if self.portfolio_dialog and self.portfolio_dialog.isVisible():
            self.portfolio_dialog.update_with_prices(current_prices)

    def log(self, message):
        self.logs.append(message)