"""Nghiên cứu mở rộng về Timsort và tính ổn định của hàm sorted trong Python."""
import random
import timeit


def measure_sorted(data):
    """Đo thời gian chạy sorted(data) theo mili-giây."""
    elapsed_seconds = timeit.timeit(lambda: sorted(data), number=1)
    return elapsed_seconds * 1000


def demo_stability():
    """Minh họa tính ổn định của sorted khi nhiều người chơi có cùng điểm."""
    players = [
        ["ShadowFox", 2350],
        ["KiraVN", 2350],
        ["AnPro", 2350],
        ["Zed99", 1980],
    ]
    ranked = sorted(players, key=lambda player: player[1], reverse=True)
    print("Danh sách gốc:", players)
    print("Sau sorted (reverse=True):", ranked)
    print("Thứ tự người cùng 2350 điểm giữ nguyên:", [p[0] for p in ranked[:3]])


if __name__ == "__main__":
    n = 200_000
    rng = random.Random(42)

    random_data = [rng.randint(0, n) for _ in range(n)]
    sorted_data = list(range(n))
    reversed_data = list(range(n - 1, -1, -1))

    nearly_sorted_data = list(range(n))
    swap_pairs = n // 200  # 1% số phần tử tham gia đảo vị trí (2000 / 200000)
    for _ in range(swap_pairs):
        i = rng.randrange(n)
        j = rng.randrange(n)
        nearly_sorted_data[i], nearly_sorted_data[j] = nearly_sorted_data[j], nearly_sorted_data[i]

    datasets = [
        ("Ngẫu nhiên", random_data),
        ("Đã xếp", sorted_data),
        ("Xếp ngược", reversed_data),
        ("Đã xếp, đảo 1%", nearly_sorted_data),
    ]

    print(f"Đo sorted với {n} số (ms):")
    for label, dataset in datasets:
        print(f"- {label}: {measure_sorted(dataset):.2f} ms")

    print()
    demo_stability()
