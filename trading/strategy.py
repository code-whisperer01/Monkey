from ai.ranking_engine import RankingEngine

class Strategy:
    def __init__(self):
        self.ranking = RankingEngine()

    def select_trade(self, tokens):
        top = self.ranking.get_top_tokens(tokens)

        if not top:
            return None

        return top[0]