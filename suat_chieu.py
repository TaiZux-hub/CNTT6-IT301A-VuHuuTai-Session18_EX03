"""Lịch suất chiếu Galaxy Cinema: xếp theo giờ hoặc theo ghế trống, thêm suất, đặt vé."""


def make_shows():
    """Có sẵn. Dữ liệu mẫu: list các suất [mã suất, tên phim, giờ HH:MM, số ghế trống]."""
    return [["S1", "Mắt Biếc 2", "19:30", 42], ["S2", "Lật Mặt 8", "09:15", 120], ["S3", "Mắt Biếc 2", "14:00", 5],
            ["S4", "Hoạt hình Tí Hon", "10:45", 0], ["S5", "Lật Mặt 8", "21:50", 42]]


def check_time(text):
    """Giờ dạng HH:MM từ 08:00 đến 23:59; trả chuỗi đã bỏ khoảng trắng."""
    value = str(text).strip()
    if (len(value) != 5 or value[2] != ":" or
            not value[:2].isdigit() or not value[3:].isdigit()):
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    hour = int(value[:2])
    minute = int(value[3:])
    if not (8 <= hour <= 23 and 0 <= minute <= 59):
        raise ValueError("Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59")
    return value


def find_show(shows, code):
    """Suất có mã code (không phân biệt hoa thường); không có thì ValueError."""
    normalized_code = str(code).strip().upper()
    for show in shows:
        if show[0].strip().upper() == normalized_code:
            return show
    raise ValueError(f"Không có suất {normalized_code}")


def add_show(shows, code, film, time_text, seats_text):
    """Thêm suất; trả mã suất."""
    normalized_code = str(code).strip().upper()
    normalized_film = str(film).strip()

    if not normalized_code or any(
        show[0].strip().upper() == normalized_code for show in shows
    ):
        raise ValueError(f"Mã suất trống hoặc đã có: {normalized_code}")
    if not normalized_film:
        raise ValueError("Tên phim không được để trống")

    valid_time = check_time(time_text)

    try:
        seats_value = int(str(seats_text).strip())
    except (TypeError, ValueError):
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")
    if not 0 <= seats_value <= 200:
        raise ValueError("Số ghế phải là số nguyên từ 0 đến 200")

    shows.append([normalized_code, normalized_film, valid_time, seats_value])
    return normalized_code


def _comes_before(show_a, show_b, mode):
    """Trả True nếu show_a phải đứng trước show_b theo chế độ xếp."""
    if mode == "gio":
        return (show_a[2], show_a[0]) <= (show_b[2], show_b[0])
    if mode == "ghe":
        return (-show_a[3], show_a[0]) <= (-show_b[3], show_b[0])
    raise ValueError("Kiểu xếp không hợp lệ")


def sort_shows(shows, mode):
    """(list MỚI đã xếp, số lượt) bằng Bubble sort có cờ; mode "gio": giờ tăng dần, "ghe": ghế trống giảm dần; cùng khóa theo mã."""
    if mode not in ("gio", "ghe"):
        raise ValueError("Kiểu xếp không hợp lệ")

    result = [show[:] for show in shows]
    passes = 0
    count = len(result)

    # Mỗi lượt quét các cặp kề nhau; nếu không đổi chỗ thì dừng sớm.
    for end in range(count - 1, 0, -1):
        swapped = False
        passes += 1
        for index in range(end):
            if not _comes_before(result[index], result[index + 1], mode):
                # Đổi chỗ khi phần tử bên phải cần đứng trước phần tử bên trái.
                result[index], result[index + 1] = result[index + 1], result[index]
                swapped = True
        if not swapped:
            break

    return result, passes


def book(shows, code, qty_text):
    """Đặt qty vé (1 đến 10) cho suất code; trả số ghế còn lại."""
    try:
        quantity = int(str(qty_text).strip())
    except (TypeError, ValueError):
        raise ValueError("Số vé phải từ 1 đến 10")
    if not 1 <= quantity <= 10:
        raise ValueError("Số vé phải từ 1 đến 10")

    show = find_show(shows, code)
    if quantity > show[3]:
        raise ValueError(f"Suất {show[0]} chỉ còn {show[3]} ghế")
    show[3] -= quantity
    return show[3]
