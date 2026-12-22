"""Giao diện dòng lệnh Galaxy Showtimes CLI."""

from suat_chieu import make_shows, add_show, sort_shows, book


def show_menu():
    print("\n===== GALAXY CINEMA - LỊCH SUẤT CHIẾU =====")
    print("1. Xem suất chiếu")
    print("2. Thêm suất chiếu")
    print("3. Đặt vé")
    print("4. Thoát")


def print_shows(shows):
    for code, film, time_text, seats in shows:
        seat_text = "Hết vé" if seats == 0 else f"{seats} ghế trống"
        print(f"{code} | {time_text} | {film} | {seat_text}")


def main():
    shows = make_shows()
    while True:
        show_menu()
        choice = input("Chọn chức năng (1-4): ").strip()

        if choice == "1":
            print("1. Theo giờ chiếu")
            print("2. Theo ghế trống")
            mode_choice = input("Xếp theo (1-2): ").strip()
            if mode_choice == "1":
                mode = "gio"
            elif mode_choice == "2":
                mode = "ghe"
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.")
                continue
            ordered_shows, passes = sort_shows(shows, mode)
            print_shows(ordered_shows)
            print(f"(xếp xong sau {passes} lượt)")

        elif choice == "2":
            code = input("Mã suất: ")
            film = input("Tên phim: ")
            time_text = input("Giờ chiếu (HH:MM): ")
            seats_text = input("Số ghế trống: ")
            try:
                new_code = add_show(shows, code, film, time_text, seats_text)
                print(f"Đã thêm suất {new_code}")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "3":
            code = input("Mã suất: ")
            qty_text = input("Số vé: ")
            try:
                remaining = book(shows, code, qty_text)
                print(f"Đặt vé thành công. Suất {code.strip().upper()} còn {remaining} ghế")
            except ValueError as error:
                print(f"Lỗi: {error}")

        elif choice == "4":
            print("Đã thoát chương trình")
            break

        else:
            print("Lỗi: Lựa chọn không hợp lệ")


if __name__ == "__main__":
    main()
