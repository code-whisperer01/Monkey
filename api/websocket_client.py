import websocket
import json
import threading

class PumpPortalClient:
    def __init__(self, callback):
        self.callback = callback
        self.ws_url = "wss://pumpportal.fun/api/data"

    def on_message(self, ws, message):
        data = json.loads(message)
        self.callback(data)

    def on_error(self, ws, error):
        print("WebSocket Error:", error)

    def on_close(self, ws, close_status_code, close_msg):
        print("Connection closed")

    def on_open(self, ws):
        print("Connected to PumpPortal")

        payload = {
            "method": "subscribeNewToken"
        }

        ws.send(json.dumps(payload))

    def start(self):
        ws = websocket.WebSocketApp(
            self.ws_url,
            on_open=self.on_open,
            on_message=self.on_message,
            on_error=self.on_error,
            on_close=self.on_close
        )

        thread = threading.Thread(target=ws.run_forever)
        thread.daemon = True
        thread.start()