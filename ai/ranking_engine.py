from ai.scorer import AIScorer

class RankingEngine:
    def __init__(self):
        self.scorer = AIScorer()

    def get_top_tokens(self, tokens, limit=3):
        scored = []

        for token in tokens:
            token["score"] = self.scorer.score_token(token)
            scored.append(token)

        ranked = sorted(scored, key=lambda x: x["score"], reverse=True)

        return ranked[:limit]