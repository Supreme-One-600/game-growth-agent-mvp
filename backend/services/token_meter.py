class TokenMeter:
    @staticmethod
    def estimate(text: str) -> int:
        if not text:
            return 0
        cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
        other = len(text) - cjk
        return int(cjk / 1.5 + other / 4) + 1

    @classmethod
    def estimate_messages(cls, messages: list[dict]) -> int:
        return sum(cls.estimate(m.get("content", "")) for m in messages)
