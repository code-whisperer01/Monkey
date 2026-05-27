class AIScorer:
    def score_token(self, token):
        score = 0

        volume = token.get("volume", 0)
        trades = token.get("trades", 0)
        buys = token.get("buys", 0)

        score += volume * 0.4
        score += trades * 0.3
        score += buys * 0.3

        return round(score, 2)