"""Lịch hẹn khám trong ngày của Vinmec: hai giải pháp cùng giao diện, đổi giải pháp giữa chừng, đo so sánh."""
import bisect
import random
import timeit


def check_code(code):
    """Có sẵn. Mã hẹn dạng VM và 4 chữ số; trả mã viết hoa."""
    c = code.strip().upper()
    if len(c) != 6 or c[:2] != "VM" or not c[2:].isdigit():
        raise ValueError("Mã hẹn phải có dạng VM và 4 chữ số")
    return c


def check_time(text):
    """Có sẵn. Giờ khám HH:MM từ 07:00 đến 17:00."""
    t = text.strip()
    if not (len(t) == 5 and t[2] == ":" and t[:2].isdigit() and t[3:].isdigit()) or int(t[3:]) > 59 \
            or not "07:00" <= t <= "17:00":
        raise ValueError("Giờ khám phải có dạng HH:MM từ 07:00 đến 17:00")
    return t


class ScheduleV1:
    """Giải pháp 1: thêm vào cuối rồi xếp lại cả lịch. Lỗi: mã sai, mã trùng ("Mã hẹn đã có: <mã>"), giờ sai, lịch trống ("Không còn lịch hẹn")."""

    def __init__(self, items=()):
        # Lưu danh sách (giờ, mã) đã theo thứ tự khám và tập mã đã dùng để kiểm tra trùng.
        self._items = list(items)
        self._used_codes = {code for _, code in self._items}

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        clean_code = check_code(code)
        clean_time = check_time(time_text)
        if clean_code in self._used_codes:
            raise ValueError(f"Mã hẹn đã có: {clean_code}")

        entry = (clean_time, clean_code)
        self._items.append(entry)
        self._items.sort()
        self._used_codes.add(clean_code)
        return self._items.index(entry) + 1

    def pop_next(self):
        """Lấy ra lịch hẹn sớm nhất; trả (giờ, mã)."""
        if not self._items:
            raise ValueError("Không còn lịch hẹn")
        time_text, code = self._items.pop(0)
        self._used_codes.discard(code)
        return (time_text, code)

    def snapshot(self):
        """List (giờ, mã) theo thứ tự khám (bản chép)."""
        return list(self._items)


class ScheduleV2(ScheduleV1):
    """Giải pháp 2: cùng giao diện ScheduleV1, nhưng không được xếp lại cả lịch ở mỗi lần thêm."""

    def add(self, code, time_text):
        """Thêm lịch hẹn; trả vị trí (đếm từ 1) của lịch hẹn trong lịch đã xếp."""
        clean_code = check_code(code)
        clean_time = check_time(time_text)
        if clean_code in self._used_codes:
            raise ValueError(f"Mã hẹn đã có: {clean_code}")

        entry = (clean_time, clean_code)
        # Tìm vị trí chèn bằng tìm kiếm nhị phân để giữ thứ tự (giờ, mã) mà không xếp lại cả lịch.
        pos = bisect.bisect_left(self._items, entry)
        self._items.insert(pos, entry)
        self._used_codes.add(clean_code)
        return pos + 1


def switch(schedule, which):
    """Tạo lịch của giải pháp which ("1" hoặc "2") với đúng dữ liệu hiện có."""
    choice = str(which).strip()
    items = schedule.snapshot()
    if choice == "1":
        return ScheduleV1(items)
    if choice == "2":
        return ScheduleV2(items)
    raise ValueError("Giải pháp phải là 1 hoặc 2")


def make_schedule(kind=ScheduleV2):
    """Có sẵn. Lịch mẫu 4 lịch hẹn."""
    s = kind()
    for code, time in (("VM1001", "08:30"), ("VM1002", "07:45"), ("VM1003", "10:15"), ("VM1004", "08:30")):
        s.add(code, time)
    return s


def _measure_add(kind, n):
    """Đo thời gian (ms) thêm n lịch hẹn ngẫu nhiên với hạt giống 7."""
    rng = random.Random(7)
    samples = [
        ("VM%04d" % i, "%02d:%02d" % (rng.randint(7, 16), rng.randint(0, 59)))
        for i in range(n)
    ]

    def run():
        sched = kind()
        for code, time_text in samples:
            sched.add(code, time_text)

    elapsed_sec = timeit.timeit(run, number=1)
    return round(elapsed_sec * 1000, 1)


def benchmark(sizes=(100, 200, 400)):
    """Mỗi n một dòng (n, ms giải pháp 1, ms giải pháp 2): thêm n lịch hẹn ngẫu nhiên (hạt giống 7)."""
    rows = []
    for n in sizes:
        ms_v1 = _measure_add(ScheduleV1, n)
        ms_v2 = _measure_add(ScheduleV2, n)
        rows.append((n, ms_v1, ms_v2))
    return rows
