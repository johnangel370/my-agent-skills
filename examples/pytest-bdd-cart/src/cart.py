class Cart:
    def __init__(self):
        self._prices = []

    def add(self, price):
        self._prices.append(price)

    def checkout(self):
        total = sum(self._prices)
        if total >= 1000:
            return total * 9 // 10   # 用整數計算，元以下無條件捨去
        return total
