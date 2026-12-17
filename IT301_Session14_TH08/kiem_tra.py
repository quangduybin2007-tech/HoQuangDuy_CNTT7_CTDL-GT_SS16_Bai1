import random
import subprocess
import sys
from pathlib import Path
from time import perf_counter

from ton_kho import StockV1, StockV2, Store, make_store, parse_line, workload


def expect_error(fn, message):
    try:
        fn()
    except ValueError as error:
        assert str(error) == message, str(error)
    else:
        assert False, "Thiếu ValueError"


def check_stock():
    for stock_class in (StockV1, StockV2):
        stock = stock_class()
        assert stock.size() == 0 and stock.pairs() == []
        expect_error(lambda: stock.qty("sku-m"), "Không có mã SKU-M")
        expect_error(lambda: stock.take("sku-m", 1), "Không có mã SKU-M")
        assert stock.add(" sku-m ", 10) == 10
        assert stock.add("SKU-M", 5) == 15
        assert stock.size() == 1 and stock.qty("sku-m") == 15
        assert stock.take("sku-m", 15) == 0
        assert stock.qty("SKU-M") == 0
        assert stock.pairs() == [("SKU-M", 0)]
        expect_error(lambda: stock.take("sku-m", 1), "Không đủ hàng SKU-M")
        assert stock.add("sku-l", 30) == 30
        assert stock.size() == 2
        copy = stock.pairs()
        copy.clear()
        assert stock.size() == 2


def check_parse():
    assert parse_line("at-basic-s x30") == ("AT-BASIC-S", 30)
    assert parse_line("  sku-123 X10000  ") == ("SKU-123", 10000)
    assert parse_line("ABC x1") == ("ABC", 1)
    for text in ("", "AT x5", "AT BASIC x5", "AT_BASIC x5", "AT-BASIC 5",
                 "AT-BASIC x0", "AT-BASIC x10001", "AT-BASIC x-1",
                 "AT-BASIC x1.5", "AT-BASIC x 2", "ABCDEFGHIJKLMNOP x1"):
        expect_error(lambda: parse_line(text), f"Dòng hàng sai dạng: {text}")
    for stock_class in (StockV1, StockV2):
        s = stock_class()
        for value in (0, -1, True, 10001, 2.5):
            expect_error(lambda: s.add("SKU", value), "Số lượng phải từ 1 đến 10000")
        assert s.size() == 0


def check_switch():
    store = make_store()
    assert store.stock.size() == 6
    assert store.stock.qty("AT-BASIC-M") == 120
    store.stock.take("AT-BASIC-M", 120)
    store.stock.add("NEW-SKU", 10000)
    store.stock.add("NEW-SKU", 10000)
    original = store.stock.pairs()
    store.switch(2)
    assert isinstance(store.stock, StockV2)
    assert store.stock.pairs() == original
    assert store.stock.qty("AT-BASIC-M") == 0
    assert store.stock.qty("NEW-SKU") == 20000
    store.stock.add("AT-BASIC-S", 3)
    store.stock.take("AT-BASIC-S", 1)
    original = store.stock.pairs()
    store.switch(1)
    assert type(store.stock) is StockV1
    assert store.stock.pairs() == original
    store.switch(1)
    assert store.stock.pairs() == original
    expect_error(lambda: store.switch(3), "Lựa chọn giải pháp không hợp lệ.")
    assert store.stock.pairs() == original


def check_hash_and_performance():
    stock = StockV2()
    assert stock.capacity == 8
    for i in range(6):
        stock.add(f"SKU-{i}", 1)
    assert stock.capacity == 8 and stock.load_factor == 0.75
    stock.add("SKU-0", 1)
    assert stock.capacity == 8
    stock.add("SKU-6", 1)
    assert stock.capacity == 16
    assert stock.qty("SKU-0") == 2
    for i in range(1, 7):
        assert stock.qty(f"SKU-{i}") == 1

    rng = random.Random(14)
    a, b = StockV1(), StockV2()
    for i in range(500):
        sku = f"SKU-{rng.randrange(60)}"
        qty = rng.randrange(1, 40)
        operation = rng.choice(("add", "take", "qty"))
        outputs = []
        for s in (a, b):
            try:
                fx = getattr(s, operation)
                outputs.append(fx(sku) if operation == "qty" else fx(sku, qty))
            except ValueError as error:
                outputs.append(str(error))
        assert outputs[0] == outputs[1]
        assert a.pairs() == b.pairs()

    stock = StockV2()
    start = perf_counter()
    workload(stock, 100000)
    elapsed = perf_counter() - start
    assert stock.size() == 100000 and stock.load_factor <= 0.75
    assert stock.qty("SKU-000000") == 99 and stock.qty("SKU-099999") == 99
    assert stock.capacity == 262144
    assert elapsed < 3, elapsed
    print(f"    100.000 mã, 300.000 thao tác: {elapsed:.6f} giây")


def check_cli():
    entries = [
        "1", "at-basic-m", "1", "AT-BASIC-S",
        "2", "at-basic-s x30", "2", "AT x5",
        "3", "AT-BASIC-S x30", "1", "at-basic-s",
        "3", "AT-BASIC-S x1", "3", "ABC-NEW x1",
        "4", "9", "4", "2", "1", "AT-BASIC-S",
        "2", "at-basic-s x3", "3", "AT-BASIC-S x1",
        "4", "1", "1", "AT-BASIC-S",
        "2", "AB_CD x3", "2", "ABC x0", "2", "ABC x10001",
        "9", "5", "6",
    ]
    completed = subprocess.run(
        [sys.executable, str(Path(__file__).with_name("main.py"))],
        input="\n".join(entries) + "\n", capture_output=True,
        encoding="utf-8", timeout=30, check=True,
    )
    expected = [
        "AT-BASIC-M: tồn 120",
        "Lỗi: Không có mã AT-BASIC-S",
        "Đã nhập 30 AT-BASIC-S. Tồn: 30",
        "Lỗi: Dòng hàng sai dạng: AT x5",
        "Đã xuất 30 AT-BASIC-S. Tồn: 0",
        "AT-BASIC-S: tồn 0",
        "Lỗi: Không đủ hàng AT-BASIC-S",
        "Lỗi: Không có mã ABC-NEW",
        "Lỗi: Lựa chọn giải pháp không hợp lệ.",
        "Đã chọn giải pháp 2.",
        "AT-BASIC-S: tồn 0",
        "Đã nhập 3 AT-BASIC-S. Tồn: 3",
        "Đã xuất 1 AT-BASIC-S. Tồn: 2",
        "Đã chọn giải pháp 1.",
        "AT-BASIC-S: tồn 2",
        "Lỗi: Dòng hàng sai dạng: AB_CD x3",
        "Lỗi: Dòng hàng sai dạng: ABC x0",
        "Lỗi: Dòng hàng sai dạng: ABC x10001",
        "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.",
        "n | giải pháp 1 (ms) | giải pháp 2 (ms)",
        "2000 |", "4000 |", "8000 |",
        "Tạm biệt!",
    ]
    pos = 0
    for message in expected:
        found = completed.stdout.find(message, pos)
        assert found >= 0, message
        pos = found + len(message)
    assert not completed.stderr
    assert completed.stdout.count("===== COOLMATE - TỒN KHO =====") >= 10


def main():
    checks = (check_stock, check_parse, check_switch, check_hash_and_performance, check_cli)
    passed = 0
    for check in checks:
        try:
            check()
        except Exception as error:
            print(f"CHƯA ĐẠT | {check.__name__}: {error}")
        else:
            passed += 1
            print(f"ĐẠT | {check.__name__}")
    print(f"Kết quả: {passed}/{len(checks)} mục đạt (bộ tham khảo)")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    raise SystemExit(main())
