"""Kiểm thử module Galaxy Showtimes CLI."""

import subprocess
import sys
import unittest

from suat_chieu import make_shows, check_time, find_show, add_show, sort_shows, book


class TestGalaxyShowtimes(unittest.TestCase):
    def test_check_time(self):
        self.assertEqual(check_time(" 09:15 "), "09:15")
        for value in ["07:59", "24:00", "9:15", "09:60", "09-15", "abc", ""]:
            with self.subTest(value=value):
                with self.assertRaisesRegex(
                    ValueError, "Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59"
                ):
                    check_time(value)

    def test_find_show_case_insensitive(self):
        shows = make_shows()
        self.assertEqual(find_show(shows, "s1"), shows[0])
        with self.assertRaisesRegex(ValueError, "Không có suất S99"):
            find_show(shows, "s99")

    def test_add_show_validation(self):
        shows = make_shows()
        self.assertEqual(add_show(shows, "s6", "Thám tử Kiên", "16:20", "80"), "S6")
        self.assertEqual(shows[-1], ["S6", "Thám tử Kiên", "16:20", 80])
        before = [show[:] for show in shows]
        cases = [
            ("s1", "Phim", "16:20", "80", "Mã suất trống hoặc đã có: S1"),
            ("  ", "Phim", "16:20", "80", "Mã suất trống hoặc đã có:"),
            ("S7", "  ", "16:20", "80", "Tên phim không được để trống"),
            ("S7", "Phim", "07:59", "80", "Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59"),
            ("S7", "Phim", "16:20", "201", "Số ghế phải là số nguyên từ 0 đến 200"),
            ("S7", "Phim", "16:20", "2.5", "Số ghế phải là số nguyên từ 0 đến 200"),
        ]
        for code, film, time_text, seats_text, message in cases:
            with self.subTest(code=code, message=message):
                with self.assertRaises(ValueError) as context:
                    add_show(shows, code, film, time_text, seats_text)
                self.assertIn(message, str(context.exception))
                self.assertEqual(shows, before)

    def test_sort_by_time_and_pass_count(self):
        shows = make_shows()
        ordered, passes = sort_shows(shows, "gio")
        self.assertEqual([show[0] for show in ordered], ["S2", "S4", "S3", "S1", "S5"])
        self.assertEqual(passes, 3)
        self.assertEqual([show[0] for show in shows], ["S1", "S2", "S3", "S4", "S5"])

    def test_sort_by_seats_and_tie(self):
        shows = make_shows()
        ordered, _ = sort_shows(shows, "ghe")
        self.assertEqual([show[0] for show in ordered], ["S2", "S1", "S5", "S3", "S4"])
        self.assertLess(
            [show[0] for show in ordered].index("S1"),
            [show[0] for show in ordered].index("S5"),
        )

    def test_early_stop_passes(self):
        sorted_shows = [
            ["S1", "A", "09:00", 100],
            ["S2", "B", "10:00", 90],
            ["S3", "C", "11:00", 80],
        ]
        self.assertEqual(sort_shows(sorted_shows, "gio")[1], 1)
        almost_sorted = [
            ["S1", "A", "09:00", 100],
            ["S3", "C", "11:00", 80],
            ["S2", "B", "10:00", 90],
        ]
        self.assertEqual(sort_shows(almost_sorted, "gio")[1], 2)

    def test_book_validation_and_no_mutation_on_error(self):
        shows = make_shows()
        self.assertEqual(book(shows, "s1", "2"), 40)
        before = [show[:] for show in shows]
        for code, qty, message in [
            ("S1", "0", "Số vé phải từ 1 đến 10"),
            ("S1", "11", "Số vé phải từ 1 đến 10"),
            ("S1", "abc", "Số vé phải từ 1 đến 10"),
            ("S4", "1", "Suất S4 chỉ còn 0 ghế"),
            ("S99", "1", "Không có suất S99"),
        ]:
            with self.subTest(code=code, qty=qty):
                with self.assertRaises(ValueError) as context:
                    book(shows, code, qty)
                self.assertIn(message, str(context.exception))
                self.assertEqual(shows, before)

    def test_cli(self):
        inputs = "\n".join([
            "1", "1",
            "1", "2",
            "1", "3",
            "2", "s6", "Thám tử Kiên", "16:20", "80",
            "2", "S1", "Phim trùng", "18:00", "20",
            "2", "S7", "Phim sai giờ", "24:00", "20",
            "2", "S8", "Phim sai ghế", "18:00", "201",
            "3", "S4", "1",
            "3", "S1", "11",
            "3", "S99", "1",
            "3", "S1", "2",
            "4",
        ]) + "\n"
        completed = subprocess.run(
            [sys.executable, "main.py"],
            input=inputs, text=True, capture_output=True, timeout=10, check=True
        )
        output = completed.stdout
        for expected in [
            "(xếp xong sau 3 lượt)",
            "Lựa chọn không hợp lệ, vui lòng nhập 1 hoặc 2.",
            "Đã thêm suất S6",
            "Lỗi: Mã suất trống hoặc đã có: S1",
            "Lỗi: Giờ chiếu phải có dạng HH:MM từ 08:00 đến 23:59",
            "Lỗi: Số ghế phải là số nguyên từ 0 đến 200",
            "Lỗi: Suất S4 chỉ còn 0 ghế",
            "Lỗi: Số vé phải từ 1 đến 10",
            "Lỗi: Không có suất S99",
            "Đặt vé thành công. Suất S1 còn 40 ghế",
            "Đã thoát chương trình",
        ]:
            with self.subTest(expected=expected):
                self.assertIn(expected, output)


if __name__ == "__main__":
    unittest.main(verbosity=2)
