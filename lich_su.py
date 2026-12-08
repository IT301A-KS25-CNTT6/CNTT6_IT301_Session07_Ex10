"""Lịch sử nghe gần đây: danh sách liên kết đôi, bài vừa nghe nằm ở đầu. Mỗi node giữ chuỗi "MÃ_BÀI - TÊN_BÀI"."""


def normalize_code(code):
    """Chuẩn hóa mã bài: bỏ khoảng trắng hai đầu, đổi về chữ hoa."""
    return code.strip().upper()


def normalize_title(title):
    """Chuẩn hóa tên bài: bỏ khoảng trắng thừa, gộp khoảng trắng ở giữa."""
    return " ".join(title.split())


class Node:
    def __init__(self, value):
        self.value = value
        self.prev = None
        self.next = None


class RecentHistory:
    def __init__(self, limit=4):
        self.head = None      # bài vừa nghe gần nhất
        self.tail = None      # bài nghe lâu nhất
        self.size = 0         # số bài trong lịch sử
        self.limit = limit    # số bài tối đa được giữ

    # ----- Các hàm dùng chung để không lặp đoạn sửa liên kết -----

    def _find_node(self, norm_code):
        """Tìm node theo mã bài (phần trước " - " trong value). Không có thì None."""
        curr = self.head
        while curr is not None:
            if curr.value.split(" - ", 1)[0] == norm_code:
                return curr
            curr = curr.next
        return None

    def _unlink(self, node):
        """Gỡ node khỏi danh sách, xử lý đủ 4 trường hợp: đầu, giữa, cuối, duy nhất."""
        if node.prev is not None:
            node.prev.next = node.next
        else:
            self.head = node.next

        if node.next is not None:
            node.next.prev = node.prev
        else:
            self.tail = node.prev

        node.prev = None
        node.next = None
        self.size -= 1

    def _insert_front(self, node):
        """Chèn node vào đầu danh sách."""
        node.prev = None
        node.next = self.head

        if self.head is not None:
            self.head.prev = node
        self.head = node

        if self.tail is None:
            self.tail = node

        self.size += 1

    def _drop_oldest(self):
        """Bỏ node ở tail (bài cũ nhất) và trả về value của nó."""
        node = self.tail
        value = node.value
        self._unlink(node)
        return value

    # ----- Bốn chức năng chính -----

    def record(self, code, title):
        """Ghi nhận một lượt nghe. Trả về thông báo (xem đề, mục 2.1)."""
        norm_code = normalize_code(code)
        norm_title = normalize_title(title)
        new_item = norm_code + " - " + norm_title

        found = self._find_node(norm_code)

        # Nhánh 1: bài đang đứng ngay ở đầu danh sách
        if found is not None and found is self.head:
            found.value = new_item
            return "Bài " + norm_code + " đang ở đầu lịch sử."

        # Nhánh 2: bài đã có ở vị trí khác -> gỡ ra và đưa lên đầu
        if found is not None:
            found.value = new_item
            self._unlink(found)
            self._insert_front(found)
            return "Đã đưa lên đầu: " + new_item

        # Bài chưa có trong lịch sử -> tạo node mới
        new_node = Node(new_item)

        if self.limit <= 0:
            return "Đã ghi: " + new_item

        # Nhánh 4: đã chạm giới hạn -> bỏ bài cũ nhất (ở tail) rồi chèn đầu
        if self.size >= self.limit:
            dropped = self._drop_oldest()
            self._insert_front(new_node)
            return "Đã ghi: " + new_item + " (bỏ bài cũ nhất: " + dropped + ")"

        # Nhánh 3: chưa chạm giới hạn -> chèn trực tiếp vào đầu
        self._insert_front(new_node)
        return "Đã ghi: " + new_item

    def remove_song(self, code):
        """Xóa một bài khỏi lịch sử. Trả về thông báo (xem đề, mục 2.2)."""
        norm_code = normalize_code(code)
        found = self._find_node(norm_code)

        if found is None:
            return "Không tìm thấy bài " + norm_code + " trong lịch sử."

        removed_value = found.value
        self._unlink(found)
        return "Đã xóa khỏi lịch sử: " + removed_value

    def to_lines(self):
        """Trả về list các dòng, bài vừa nghe gần nhất đứng trước (xem đề, mục 2.3)."""
        if self.size == 0 or self.head is None:
            return ["Chưa có lịch sử nghe."]

        result = []
        curr = self.head
        stt = 1

        while curr is not None:
            result.append(str(stt) + ". " + curr.value)
            stt += 1
            curr = curr.next

        return result

    def to_lines_oldest_first(self):
        """Trả về list các dòng, bài nghe lâu nhất đứng trước, đi từ tail theo prev (xem đề, mục 2.4)."""
        if self.size == 0 or self.tail is None:
            return ["Chưa có lịch sử nghe."]

        result = []
        curr = self.tail
        stt = 1

        while curr is not None:
            result.append(str(stt) + ". " + curr.value)
            stt += 1
            curr = curr.prev

        return result


if __name__ == "__main__":
    history = RecentHistory(limit=4)
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("  zm002 ", " Mưa đêm "))
    print(history.record("ZM003", "Đường về nhà"))
    print(history.record("zm001", "Bình minh trên phố"))
    print(history.record("ZM001", "Bình minh trên phố"))
    print(history.record("ZM004", "Phố cũ"))
    print(history.record("ZM005", "Gió qua thềm"))
    for line in history.to_lines():
        print(line)
    print("Từ cũ đến mới:")
    for line in history.to_lines_oldest_first():
        print(line)
    print("Số bài trong lịch sử:", history.size)
    print(history.remove_song("ZM999"))
    print(history.remove_song("zm003"))
    print(history.remove_song("ZM005"))
    for line in history.to_lines():
        print(line)
    print("Bài cũ nhất:", history.tail.value)
