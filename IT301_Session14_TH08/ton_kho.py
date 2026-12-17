import re
from timeit import timeit


SKU_PATTERN = re.compile(r"[A-Za-z0-9-]{3,15}")
LINE_PATTERN = re.compile(r"([A-Za-z0-9-]{3,15})\s+[xX]([0-9]+)")


def normalize_sku(sku):
    if not isinstance(sku, str) or not SKU_PATTERN.fullmatch(sku.strip()):
        raise ValueError("Mã SKU không hợp lệ")
    return sku.strip().upper()


def validate_qty(qty):
    if type(qty) is not int or not 1 <= qty <= 10000:
        raise ValueError("Số lượng phải từ 1 đến 10000")


def parse_line(text):
    error = ValueError(f"Dòng hàng sai dạng: {text}")
    if not isinstance(text, str):
        raise error
    match = LINE_PATTERN.fullmatch(text.strip())
    if match is None:
        raise error
    try:
        sku = normalize_sku(match.group(1))
        qty = int(match.group(2))
        validate_qty(qty)
    except ValueError:
        raise error from None
    return sku, qty


class StockV1:
    def __init__(self):
        self._entries = []

    def _find(self, sku):
        for entry in self._entries:
            if entry[0] == sku:
                return entry
        return None

    def _insert_new(self, sku, qty):
        self._entries.append([sku, qty])

    def add(self, sku, qty):
        sku = normalize_sku(sku)
        validate_qty(qty)
        entry = self._find(sku)
        if entry is None:
            self._insert_new(sku, qty)
            return qty
        entry[1] += qty
        return entry[1]

    def take(self, sku, qty):
        sku = normalize_sku(sku)
        validate_qty(qty)
        entry = self._find(sku)
        if entry is None:
            raise ValueError(f"Không có mã {sku}")
        if entry[1] < qty:
            raise ValueError(f"Không đủ hàng {sku}")
        entry[1] -= qty
        return entry[1]

    def qty(self, sku):
        sku = normalize_sku(sku)
        entry = self._find(sku)
        if entry is None:
            raise ValueError(f"Không có mã {sku}")
        return entry[1]

    def size(self):
        return len(self._entries)

    def pairs(self):
        return [(sku, qty) for sku, qty in self._entries]


class StockV2(StockV1):
    def __init__(self):
        super().__init__()
        self.buckets = [[] for _ in range(8)]

    @property
    def capacity(self):
        return len(self.buckets)

    @property
    def load_factor(self):
        return self.size() / self.capacity

    @staticmethod
    def _hash(sku):
        value = 2166136261
        for char in sku:
            value = ((value ^ ord(char)) * 16777619) & 0xFFFFFFFF
        return value

    def _bucket(self, sku):
        return self.buckets[self._hash(sku) % self.capacity]

    def _find(self, sku):
        for entry in self._bucket(sku):
            if entry[0] == sku:
                return entry
        return None

    def _resize(self):
        self.buckets = [[] for _ in range(self.capacity * 2)]
        for entry in self._entries:
            self._bucket(entry[0]).append(entry)

    def _insert_new(self, sku, qty):
        if (self.size() + 1) * 4 > self.capacity * 3:
            self._resize()
        entry = [sku, qty]
        self._bucket(sku).append(entry)
        self._entries.append(entry)


class Store:
    def __init__(self):
        self.stock = StockV1()
        self.version = 1

    def switch(self, version):
        if type(version) is not int or version not in (1, 2):
            raise ValueError("Lựa chọn giải pháp không hợp lệ.")
        if version == self.version:
            return
        new_stock = StockV1() if version == 1 else StockV2()
        for sku, qty in self.stock.pairs():
            new_stock._insert_new(sku, qty)
        self.stock = new_stock
        self.version = version


def make_store():
    store = Store()
    for sku, qty in (
        ("AT-BASIC-M", 120),
        ("AT-BASIC-L", 100),
        ("AT-BASIC-XL", 80),
        ("QJ-SLIM-M", 60),
        ("QJ-SLIM-L", 40),
        ("VO-TRANG", 150),
    ):
        store.stock.add(sku, qty)
    return store


def workload(stock, n):
    for i in range(n):
        stock.add(f"SKU-{i:06d}", 100)
    for i in range(n):
        stock.qty(f"SKU-{i:06d}")
    for i in range(n):
        stock.take(f"SKU-{i:06d}", 1)
    return stock


def benchmark(sizes=(2000, 4000, 8000)):
    result = []
    for n in sizes:
        first = timeit(lambda: workload(StockV1(), n), number=1) * 1000
        second = timeit(lambda: workload(StockV2(), n), number=1) * 1000
        result.append((n, first, second))
    return result
