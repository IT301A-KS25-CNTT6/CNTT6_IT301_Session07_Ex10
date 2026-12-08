
# Phân tích và thiết kế: lịch sử "Nghe gần đây"

## 1. Input / Output

| Chức năng                 | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
| --------------------------- | ---------------------------- | --------------------- | ------------------------ |
| `record(code, title)`     | `code`: str, `title`: str | Chuỗi thông báo `"Đã ghi: <MÃ> - <TÊN>"` (bài mới) hoặc `"Đã đưa lên đầu: <MÃ> - <TÊN>"` (bài đã có ở vị trí khác) | Bài đang ở đầu: `"Bài <MÃ> đang ở đầu lịch sử."`; khi đã đầy: `"Đã ghi: ... (bỏ bài cũ nhất: ...)"`; `limit <= 0`: chỉ trả `"Đã ghi: ..."`, không thêm |
| `remove_song(code)`       | `code`: str | `"Đã xóa khỏi lịch sử: <MÃ> - <TÊN>"` | Không có bài: `"Không tìm thấy bài <MÃ> trong lịch sử."` |
| `to_lines()`              | Không có | `list[str]` các dòng `"1. <MÃ> - <TÊN>"`, bài mới nhất trước | Lịch sử rỗng: `["Chưa có lịch sử nghe."]` |
| `to_lines_oldest_first()` | Không có | `list[str]` các dòng `"1. <MÃ> - <TÊN>"`, bài cũ nhất trước | Lịch sử rỗng: `["Chưa có lịch sử nghe."]` |

## 2. Giải pháp

Cách tổ chức mã để không lặp các đoạn sửa liên kết:

Tách thành các hàm dùng chung: `normalize_code()`/`normalize_title()` chuẩn hóa dữ liệu nhập; `_find_node()` tìm node theo mã; `_unlink()` gỡ một node (xử lý đủ 4 trường hợp liên kết); `_insert_front()` chèn node vào đầu; `_drop_oldest()` gỡ tail và trả về value. Nhờ vậy `record`, `remove_song` đều gọi lại cùng một chỗ sửa liên kết, không lặp code và không sai `head`/`tail`/`size`.

Hình vẽ bốn trường hợp gỡ node và các liên kết phải sửa:

```
Trước:  A <-> B <-> C <-> D        (gỡ node X)
Đầu:    head = X.next;  X.next.prev = None
Giữa:   X.prev.next = X.next;  X.next.prev = X.prev
Cuối:   X.prev.next = None;  tail = X.prev
Duy nhất: head = None;  tail = None
Sau đó: X.prev = X.next = None;  size -= 1
```

| Trường hợp  | Liên kết phải sửa |
| -------------- | --------------------- |
| Node ở đầu  | `self.head = node.next`; nếu còn node sau: `node.next.prev = None` |
| Node ở giữa  | `node.prev.next = node.next`; `node.next.prev = node.prev` |
| Node ở cuối  | `node.prev.next = None`; `self.tail = node.prev` |
| Node duy nhất | `self.head = None`; `self.tail = None` (cả hai đều thành `None`) |

## 3. Mã giả của record (đủ bốn nhánh)

```
HÀM record(code, title):
    norm_code  = normalize_code(code)
    norm_title = normalize_title(title)
    mục_mới = norm_code + " - " + norm_title

    tìm_thấy = _find_node(norm_code)

    // Nhánh 1: bài đang đứng ngay ở đầu danh sách
    NẾU tìm_thấy != NULL VÀ tìm_thấy == self.head:
        tìm_thấy.value = mục_mới
        trả về "Bài " + norm_code + " đang ở đầu lịch sử."

    // Nhánh 2: bài đã có ở vị trí khác -> gỡ ra và đưa lên đầu
    NẾU tìm_thấy != NULL:
        tìm_thấy.value = mục_mới
        GỌI _unlink(tìm_thấy)
        GỌI _insert_front(tìm_thấy)
        trả về "Đã đưa lên đầu: " + mục_mới

    // Nhánh 3 & 4: bài chưa có trong lịch sử -> tạo node mới
    node_mới = Node(mục_mới)

    NẾU self.limit <= 0:
        trả về "Đã ghi: " + mục_mới

    // Nhánh 4: đã chạm giới hạn tối đa -> bỏ bài cũ nhất (tail) rồi chèn đầu
    NẾU self.size >= self.limit:
        bài_bị_bỏ = _drop_oldest()
        GỌI _insert_front(node_mới)
        trả về "Đã ghi: " + mục_mới + " (bỏ bài cũ nhất: " + bài_bị_bỏ + ")"

    // Nhánh 3: chưa chạm giới hạn -> chèn trực tiếp vào đầu
    GỌI _insert_front(node_mới)
    trả về "Đã ghi: " + mục_mới
```

## 4. Big-O thời gian (n là số bài trong lịch sử)

| Chức năng               | Big-O | Lý do |
| ------------------------- | ----- | ------ |
| `record`                | O(n)  | `_find_node` duyệt từ `head` để tìm mã bài; các bước còn lại (gỡ, chèn đầu, bỏ tail, cập nhật `size`) đều O(1) |
| `remove_song`           | O(n)  | `_find_node` phải duyệt tìm node theo mã; `_unlink` sau đó là O(1) |
| `to_lines`              | O(n)  | Duyệt một lần từ `head` theo `next` qua toàn bộ n node để in |
| `to_lines_oldest_first` | O(n)  | Duyệt một lần từ `tail` theo `prev` qua toàn bộ n node để in |

Trong `record`: bước O(n) là `_find_node` (duyệt từng node từ `head` để so mã), bước O(1) là `_unlink`, `_insert_front`, `_drop_oldest` và cập nhật `head`/`tail`/`size` nhờ đã có sẵn con trỏ `prev`/`next`.
