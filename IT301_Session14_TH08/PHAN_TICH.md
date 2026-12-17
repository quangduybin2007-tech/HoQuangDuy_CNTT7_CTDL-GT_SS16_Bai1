# IT301 – Session 14 – TH08: Coolmate Stock Ledger CLI

Bản tham khảo học tập dựa trên đặc tả. Đề quy định AI-0 (tự làm); không nộp nguyên mã do AI viết như mã tự làm. Không truy cập được starter-kit và tệp kiểm tra gốc trên GitHub, nên các hàm có sẵn, sáu mã kho mẫu (ngoài AT-BASIC-M tồn 120 đã biết), nội dung menu phụ, thông báo chưa xuất hiện trong ví dụ và workload được tái dựng. Cần đối chiếu các chữ ký, dữ liệu và thông báo với đề gốc khi tự làm.

## 1. Input/Output

### 1.1. Giao diện sổ tồn

Hai lớp StockV1 và StockV2 có cùng các phương thức. SKU là chuỗi, chuẩn hóa bằng strip().upper(); dạng ASCII từ 3 đến 15 ký tự chữ, số, dấu gạch ngang. Số lượng của một lượt nhập/xuất là số nguyên 1–10.000.

| Phương thức | Input | Output khi hợp lệ | Trường hợp biên / lỗi |
|---|---|---|---|
| add(sku, qty) | str, int | int số tồn mới; tạo mã nếu chưa có | Mã đã có: cộng dồn; SKU không hợp lệ: ValueError("Mã SKU không hợp lệ"); qty sai: ValueError("Số lượng phải từ 1 đến 10000") |
| take(sku, qty) | str, int | int số tồn sau khi trừ | Mã không tồn tại: ValueError("Không có mã <sku>"); số tồn nhỏ hơn qty: ValueError("Không đủ hàng <sku>"); xuất hết vẫn giữ mã; lỗi không đổi kho |
| qty(sku) | str | int số tồn | Mã có tồn 0 trả 0; chưa có mã báo Không có mã <sku> |
| size() | không có tham số ngoài self | int số mã khác nhau | Kho rỗng: 0; mã tồn 0 vẫn tính |
| pairs() | không có tham số ngoài self | list[tuple[str,int]] bản sao theo thứ tự nhập mã lần đầu | Kho rỗng: []; sửa list trả về không sửa kho |
| parse_line(text) | str, SKU xSỐ | tuple[str,int] | Khoảng trắng giữa SKU và x; nhận x/X; nếu SKU sai, thiếu x, qty không nguyên dương hoặc >10000: ValueError("Dòng hàng sai dạng: <dòng>") |
| Store.switch(version) | int 1 hoặc 2 | None; thay sổ tồn | Giữ toàn bộ mã, tồn 0, tồn cộng dồn >10.000 và thứ tự; chọn cùng giải pháp không đổi; sai báo ValueError("Lựa chọn giải pháp không hợp lệ.") |
| benchmark(sizes) | iterable[int] | list[(n, v1_ms, v2_ms)] | Dùng kho mới cho từng lần đo, không đổi kho hiện tại |

Thông báo lỗi "Không có mã" và "Dòng hàng sai dạng" khớp ví dụ trong đề. Các thông báo thiếu trong bản đặc tả được chọn cho bản tham khảo, không khẳng định khớp docstring StockV1 của starter-kit.

### 1.2. Các chức năng CLI

| Chức năng | Dữ liệu nhập | Kết quả | Bẫy |
|---|---|---|---|
| 1. Tra tồn | mã SKU | "AT-BASIC-M: tồn 120" | Mã thường được chuẩn hóa; mã không có báo lỗi; tồn 0 vẫn hiển thị |
| 2. Nhập kho | SKU xSỐ | "Đã nhập 30 AT-BASIC-S. Tồn: 30" | Tạo mã mới; không thay đổi nếu dữ liệu sai |
| 3. Xuất kho | SKU xSỐ | "Đã xuất 30 AT-BASIC-S. Tồn: 0" | Không xóa mã khi hết; lỗi nếu không có hoặc thiếu hàng |
| 4. Chọn giải pháp | lựa chọn 1/2 | "Đã chọn giải pháp 2." | Giữ tất cả mã/tồn; sai quay lại menu |
| 5. Đo | không nhập thêm | bảng 3 dòng n=2.000, 4.000, 8.000 (ms) | Đo kho độc lập, không ảnh hưởng kho đang sử dụng |
| 6. Thoát | "6" | "Tạm biệt!" | Thoát vòng lặp |
| Lựa chọn khác | chuỗi khác 1–6 | "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6." | Không làm chương trình dừng |

## 2. Luồng chương trình

1. Tạo Store, dùng StockV1 mặc định và nhập sáu mã mẫu.
2. Lặp, in menu rồi đọc lựa chọn.
3. Chức năng tra tồn gọi normalize_sku và qty. Nhập/xuất gọi parse_line rồi add/take. Chỉ main.py dùng input/print.
4. Chọn giải pháp: tạo sổ mới độc lập, chép mọi cặp (sku, tồn) qua thao tác nội bộ _insert_new; chỉ sau khi hoàn thành mới thay thế sổ cũ. Không gọi add với tồn 0 hoặc tồn >10.000 vì đây là trạng thái tồn đã hợp lệ, không phải một dòng hàng mới.
5. Đo bằng benchmark trên các kho mới. Chọn 6 thì kết thúc.
6. Mỗi lượt bắt ValueError và in "Lỗi: <thông báo>", rồi tiếp tục lặp; dữ liệu sai không làm đổi tồn.
7. EOF hoặc Ctrl+C kết thúc phiên CLI một cách gọn gàng.

## 3. Giải pháp 1 — List

Lưu mỗi mặt hàng trong một list nhỏ [sku, qty], toàn bộ kho là list các cặp theo thứ tự thêm mã lần đầu. Mỗi thao tác tìm tuần tự bằng _find; nếu có mã thì cập nhật số lượng tại cặp đó, nếu add không tìm thấy thì append. Tồn 0 không làm xóa cặp.

Mã giả:

    FIND(sku):
        FOR pair IN entries:
            IF pair[0] == sku:
                RETURN pair
        RETURN None

    ADD(sku, amount):
        chuẩn hóa và kiểm tra
        pair = FIND(sku)
        IF pair is None:
            append [sku, amount]
            RETURN amount
        pair[1] += amount
        RETURN pair[1]

    TAKE(sku, amount):
        chuẩn hóa và kiểm tra
        pair = FIND(sku)
        IF pair is None: báo lỗi
        IF pair[1] < amount: báo lỗi
        pair[1] -= amount
        RETURN pair[1]

    QTY(sku):
        pair = FIND(sku chuẩn hóa)
        IF pair is None: báo lỗi
        RETURN pair[1]

Kho mẫu trong bản tham khảo sau make_store():

    [
      ["AT-BASIC-M", 120],
      ["AT-BASIC-L", 100],
      ["AT-BASIC-XL", 80],
      ["QJ-SLIM-M", 60],
      ["QJ-SLIM-L", 40],
      ["VO-TRANG", 150]
    ]

Nếu có n mã, tìm mã ở vị trí i (đếm từ 1) cần i phép so sánh; nếu không có cần n phép. Trung bình với các mã đang tồn tại được truy vấn đều: (n+1)/2 phép. add, take, qty đều O(n) trường hợp xấu; thêm mới append O(1) khấu hao sau bước tìm. size dùng len O(1), pairs O(n). Bộ nhớ lưu kho O(n).

## 4. Giải pháp 2 — Bảng băm chaining tự cài

Bảng có 8 bucket lúc khởi tạo. Mỗi bucket là list các cặp [sku, qty] rơi cùng ô. Hàm băm FNV-1a 32 bit được tự viết; không sử dụng dict, set hoặc collections. Chỉ tìm trong bucket của SKU, không tìm trên toàn bộ kho.

    h = 2166136261
    FOR char IN sku:
        h = ((h XOR ord(char)) * 16777619) AND 0xFFFFFFFF
    index = h MOD capacity

Khi hai mã khác nhau có cùng index, chúng cùng nằm trong list tại bucket đó (chaining). Mỗi cặp được lưu một lần dưới dạng list; bucket và _entries cùng tham chiếu cặp ấy. _entries chỉ phục vụ size, pairs và rehash, không dùng để tìm mã của V2. Khi sửa tồn ở bucket, pairs thấy giá trị mới vì hai nơi tham chiếu cùng đối tượng.

### Hình dữ liệu sau khi tạo kho mẫu và chuyển sang V2

Hàm băm xác định, nên hình dưới đây tái lập giữa các lần chạy:

    Bucket | Chuỗi các cặp
    -------+-----------------------------------------------
      0    | []
      1    | [AT-BASIC-M, 120]
      2    | [AT-BASIC-XL, 80] -> [QJ-SLIM-M, 60]
      3    | []
      4    | []
      5    | [QJ-SLIM-L, 40] -> [VO-TRANG, 150]
      6    | [AT-BASIC-L, 100]
      7    | []

Hệ số tải = 6/8 = 0,75. Ô 2 và 5 có va chạm. Thêm một mã mới thứ 7 thì nếu giữ 8 ô sẽ có 7/8=0,875 vượt ngưỡng. Trước khi chèn, gấp đôi thành 16 ô, băm lại sáu cặp cũ và sau đó chèn cặp mới. Hệ số tải sau chèn là 7/16=0,4375. Cập nhật mã đã có không làm tăng số mã cũng không cần resize.

Mã giả:

    FIND(sku):
        index = HASH(sku) MOD capacity
        FOR pair IN buckets[index]:
            IF pair[0] == sku:
                RETURN pair
        RETURN None

    INSERT_NEW(sku, qty):
        IF (size() + 1) * 4 > capacity * 3:
            tạo bảng mới với capacity gấp đôi
            FOR pair IN entries:
                đưa pair vào bucket mới theo HASH(pair[0])
        pair = [sku, qty]
        thêm pair vào bucket của sku
        thêm cùng tham chiếu pair vào entries

    ADD, TAKE, QTY:
        dùng chung logic V1 nhưng FIND và INSERT_NEW là của V2

Số cặp duyệt: với bucket có k cặp, tìm thành công ở vị trí j cần j phép so sánh, không thấy cần k. Bảng băm phân bố đều cho số cặp trung bình mỗi bucket bằng alpha = n / capacity <= 0,75. Số phép tra cứu trung bình O(1) với giả định phân bố hash tốt; vẫn có trường hợp xấu O(n) nếu nhiều mã cùng bucket. Resize mất O(n), nhưng gấp đôi kích thước nên tổng chi phí băm lại qua dãy thêm n mã là O(n), thêm mới O(1) khấu hao trung bình.

Ví dụ tra mã trong kho mẫu:

| SKU | V1 số cặp duyệt | V2 số cặp duyệt |
|---|---:|---:|
| AT-BASIC-M | 1 | 1 |
| QJ-SLIM-M | 4 | 2 |
| VO-TRANG | 6 | 2 |
| AT-BASIC-S (chưa có) | 6 | 0 |

## 5. Phân tích Big-O và so sánh

n: số SKU khác nhau, b: số bucket, k: số cặp trong bucket mục tiêu. Chiều dài mã giới hạn 15 ký tự nên chuẩn hóa, tính hash O(1) theo n.

| Thao tác | StockV1 | StockV2 |
|---|---|---|
| qty / take | O(n) xấu nhất | O(k), trung bình O(1), xấu nhất O(n) |
| add mã cũ | O(n) xấu nhất | O(k), trung bình O(1) |
| add mã mới | O(n) (tìm không thấy) | O(1) trung bình khấu hao; lần resize O(n) |
| size | O(1) | O(1) |
| pairs | O(n) | O(n) |
| Đổi cách lưu | O(n) dùng chèn trực tiếp, không tra cứu do nguồn bảo đảm duy nhất | O(n) khấu hao trung bình |
| Bộ nhớ kho | O(n) | O(n+b)=O(n) cho n đủ lớn, b tăng theo n; thêm bộ nhớ bucket và tham chiếu |

Không dùng dict/set để thay thế bảng băm. Cấu trúc phân bảng có thêm chi phí quản lý các bucket; ở n nhỏ list vẫn có thể tốt vì đơn giản.

### Đo thời gian chức năng 5

Đo bằng timeit(number=1) cho mỗi phương pháp với cùng workload: n mã SKU khác nhau, mỗi mã nhập 100, tra tồn từng mã, xuất 1 từng mã. Tổng 3n thao tác, cuối cùng mọi mã có tồn 99. Tính cả khởi tạo kho mới và resize. Workload gốc chưa truy cập được nên số đo này là workload tham khảo, không nhất thiết so sánh trực tiếp được với số liệu mẫu trong đề.

Môi trường: CPython 3.12.16; Linux-6.18.64-x86_64-with-glibc2.41; CPU Intel Xeon Platinum 8573C. Số đo thật trên môi trường tạo bản tham khảo.

| n | V1 (ms) | V2 (ms) | Tỉ lệ V1/V2 |
|---:|---:|---:|---:|
| 2000 | 118.200 | 19.783 | 5.97 lần |
| 4000 | 503.343 | 40.837 | 12.33 lần |
| 8000 | 2037.169 | 88.400 | 23.04 lần |

| n gấp đôi | V1 | V2 |
|---|---:|---:|
| 2000 → 4000 | 4.26 lần | 2.06 lần |
| 4000 → 8000 | 4.05 lần | 2.16 lần |

V1 với workload này có n(n-1)/2 phép so sánh ở lượt nhập mới, n(n+1)/2 ở lượt tra và n(n+1)/2 ở lượt xuất, tổng (3n²+n)/2, O(n²). V2 chỉ duyệt các chain mục tiêu và rehash khấu hao nên trung bình O(n) cho cả workload. Khi n gấp đôi V1 thường gần gấp 4 thời gian, V2 gần gấp 2; số đo phụ thuộc tải hệ thống.

| Tiêu chí | StockV1 | StockV2 |
|---|---|---|
| Tốc độ mỗi thao tác | O(n) | O(1) trung bình khấu hao |
| Bộ nhớ | O(n), ít cấu trúc phụ | O(n), thêm bucket |
| Số đo n=8000 | 2037.169 ms | 88.400 ms |
| Dễ đọc và bảo trì | List, cách làm đơn giản | Nhiều hàm phụ để băm, resize; chia sẻ giao diện nghiệp vụ |
| Phù hợp kho nhiều mã | Hạn chế | Phù hợp đầu vào lớn |

Chọn StockV2 vì kho có hàng nghìn mã, thao tác tra cứu thường xuyên, thời gian trung bình O(1) thay vì phải duyệt list. Test tham khảo đã xử lý 100.000 mã (300.000 thao tác) trong 1,339465 giây, capacity cuối 262.144 ô, alpha = 100000/262144 ≈ 0,3815. Thời gian dưới 3 giây trên môi trường đo.

Nếu được dùng dict Python trong ứng dụng thật, chọn dict vì được thư viện tối ưu, tra cứu trung bình O(1), mã ngắn, ít lỗi trong resize/hash/collision, bảo toàn thứ tự chèn. Tuy nhiên bài này yêu cầu tự cài chaining để thực hành bảng băm, nên không dùng dict.

## 6. Kiểm thử và chạy tay

| Đầu vào hoặc thao tác | Kết quả mong đợi | Kiểm tra tham khảo |
|---|---|---|
| add SKU-M 15, take SKU-M 15, qty SKU-M | 0, mã vẫn tồn tại | Đạt |
| take SKU-M 1 khi tồn 0 | ValueError, tồn vẫn 0 | Đạt |
| qty/take mã chưa có | Không có mã ... | Đạt |
| parse_line("at-basic-s x30") | ("AT-BASIC-S",30) | Đạt |
| parse_line("AT x5"), "AT_BASIC x5", "ABC x10001", "ABC x0", thiếu x | Dòng hàng sai dạng: <dòng> | Đạt |
| Đổi V1 -> V2 -> V1 khi có mã tồn 0 và mã tồn 20.000 | Giữ tất cả cặp | Đạt |
| 6 mã trong 8 bucket rồi thêm mã thứ 7 | Capacity 16, tồn cũ không đổi | Đạt |
| 500 thao tác ngẫu nhiên | Hai giải pháp cùng kết quả và lỗi | Đạt |
| 100.000 mã với 3 thao tác/mã | Dưới 3 giây, alpha <= 0,75 | Đạt |
| Kịch bản CLI có lựa chọn sai, nhập/xuất, đổi giải pháp, đo và thoát | In thông báo đúng theo bản tham khảo; không dừng khi lỗi | Đạt |

Đã chạy python kiem_tra.py: 5/5 mục tham khảo đạt. Đây là bộ kiểm tra độc lập, không phải bộ kiểm tra chính thức. Chức năng CLI khớp các đoạn đầu mà đề cung cấp; thông báo không có trong đề được chọn hợp lý, cần so sánh docstring và test gốc.

## 7. Hướng dẫn

    python main.py
    python kiem_tra.py

Chọn 5 ở menu để đo lại trên máy cá nhân. Chỉ dùng thư viện chuẩn, không cài thêm thư viện. Bản code không có comment theo sở thích của người học ở các bài trước; giải thích độ phức tạp nằm trong tài liệu này. Đề yêu cầu chú thích, nên khi tự làm cần bổ sung theo quy định. Tên kho GitHub theo mẫu [Tên Lớp]_IT301_Session14_TH08.
