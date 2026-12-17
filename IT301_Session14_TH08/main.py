from ton_kho import make_store, normalize_sku, parse_line, benchmark


def show_menu():
    print("===== COOLMATE - TỒN KHO =====")
    print("1. Tra tồn theo mã")
    print("2. Nhập kho")
    print("3. Xuất kho")
    print("4. Chọn giải pháp sổ tồn")
    print("5. Đo so sánh hai giải pháp")
    print("6. Thoát")


def main():
    store = make_store()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()

            if choice == "1":
                sku = normalize_sku(input("Mã SKU: "))
                print(f"{sku}: tồn {store.stock.qty(sku)}")
            elif choice == "2":
                sku, qty = parse_line(input("Hàng nhập: "))
                total = store.stock.add(sku, qty)
                print(f"Đã nhập {qty} {sku}. Tồn: {total}")
            elif choice == "3":
                sku, qty = parse_line(input("Hàng xuất: "))
                total = store.stock.take(sku, qty)
                print(f"Đã xuất {qty} {sku}. Tồn: {total}")
            elif choice == "4":
                print("1. Giải pháp 1 (list)")
                print("2. Giải pháp 2 (bảng băm)")
                version = input("Chọn giải pháp (1-2): ").strip()
                if version not in ("1", "2"):
                    raise ValueError("Lựa chọn giải pháp không hợp lệ.")
                store.switch(int(version))
                print(f"Đã chọn giải pháp {version}.")
            elif choice == "5":
                print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
                for n, first, second in benchmark():
                    print(f"{n} | {first:.1f} | {second:.1f}")
            elif choice == "6":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print(f"Lỗi: {error}")
        except (EOFError, KeyboardInterrupt):
            print("Tạm biệt!")
            break
        print()


if __name__ == "__main__":
    main()
