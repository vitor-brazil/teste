import sys
import time
import ccxt
import winsound
from PyQt6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtGui import QFont, QColor

class ArbitragemApp(QWidget):
    def __init__(self):
        super().__init__()
        self.exchange = ccxt.binance()
        self.beta = 1.8
        self.threshold_btc = 0.003 # 0.3%
        
        self.last_btc_price = None
        self.last_sol_price = None
        
        self.init_ui()
        
        # Timer para atualizar a cada 500ms (ajustável para latência)
        self.timer = QTimer()
        self.timer.timeout.connect(self.check_market)
        self.timer.start(500)

    def init_ui(self):
        self.setWindowTitle("Monitor de Latência BTC/SOL")
        self.setFixedSize(400, 200)
        
        self.layout = QVBoxLayout()
        self.label = QLabel("Monitorando Mercado...")
        self.label.setFont(QFont("Arial", 18, QFont.Weight.Bold))
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.layout.addWidget(self.label)
        self.setLayout(self.layout)
        self.setStyleSheet("background-color: #121212; color: white;")

    def alertar(self, tipo):
        if tipo == "COMPRA":
            self.setStyleSheet("background-color: #00FF00; color: black;")
            self.label.setText("🚀 COMPRA (BTC SUBIU)")
            winsound.Beep(1000, 400) # Som agudo
        else:
            self.setStyleSheet("background-color: #FF0000; color: white;")
            self.label.setText("📉 VENDA (BTC CAIU)")
            winsound.Beep(400, 400) # Som grave
            
        # Volta ao normal após 1 segundo
        QTimer.singleShot(1000, self.reset_ui)

    def reset_ui(self):
        self.setStyleSheet("background-color: #121212; color: white;")
        self.label.setText("Monitorando Mercado...")

    def check_market(self):
        try:
            # Busca preços simultâneos
            tickers = self.exchange.fetch_tickers(['BTC/USDT', 'SOL/USDT'])
            btc_price = tickers['BTC/USDT']['last']
            sol_price = tickers['SOL/USDT']['last']

            if self.last_btc_price is not None:
                # Calcula variação percentual
                var_btc = (btc_price - self.last_btc_price) / self.last_btc_price
                var_sol = (sol_price - self.last_sol_price) / self.last_sol_price
                
                # Regra: BTC moveu > 0.3% e SOL ainda não reagiu ao Beta esperado
                esperado_sol = var_btc * self.beta
                
                if var_btc > self.threshold_btc and var_sol < esperado_sol:
                    self.alertar("COMPRA")
                elif var_btc < -self.threshold_btc and var_sol > esperado_sol:
                    self.alertar("VENDA")

            self.last_btc_price = btc_price
            self.last_sol_price = sol_price
            
        except Exception as e:
            print(f"Erro de conexão: {e}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ArbitragemApp()
    window.show()
    sys.exit(app.exec())
