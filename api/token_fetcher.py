import requests

class TokenFetcher:
    def __init__(self):
        self.base_url = "https://pumpportal.fun/api"

    def get_trending_tokens(self):
        try:
            res = requests.get(f"{self.base_url}/tokens/trending")
            return res.json()
        except Exception as e:
            print("Error fetching tokens:", e)
            return []

    def get_new_tokens(self):
        try:
            res = requests.get(f"{self.base_url}/tokens/new")
            return res.json()
        except Exception as e:
            print("Error fetching new tokens:", e)
            return []

    def get_token_info(self, token_address):
        try:
            res = requests.get(f"{self.base_url}/token/{token_address}")
            return res.json()
        except Exception as e:
            print("Error fetching token info:", e)
            return {}