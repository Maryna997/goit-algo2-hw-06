import json
import time
from datasketch import HyperLogLog
import pandas as pd

LOG_FILE = "lms-stage-access.log"


def count_unique_ip_address_set(path: str) -> int | None:
    unique_ip = set()
    try:
        with open(path, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if line:
                    try:
                        log_entry = json.loads(line)
                        remote_address = log_entry.get("remote_addr")
                        if remote_address:
                            unique_ip.add(remote_address)
                    except json.JSONDecodeError:
                        pass

    except FileNotFoundError:
        print(f"Error: The file at {path} was not found.")
        return None

    return len(unique_ip)


def count_unique_ip_address_hyper_log(path: str) -> int | None:
    hll = HyperLogLog(p=14)
    try:
        with open(path, "r", encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if line:
                    try:
                        log_entry = json.loads(line)
                        remote_address = log_entry.get("remote_addr")
                        if remote_address:
                            hll.update(remote_address.encode("utf-8"))
                    except json.JSONDecodeError:
                        pass

    except FileNotFoundError:
        print(f"Error: The file at {path} was not found.")
        return None

    return int(hll.count())


time_start = time.perf_counter()
exact_count = count_unique_ip_address_set(LOG_FILE)
set_duration = time.perf_counter() - time_start

time_start = time.perf_counter()
hll_count = count_unique_ip_address_hyper_log(LOG_FILE)
hll_duration = time.perf_counter() - time_start

error = (abs(exact_count - hll_count) / exact_count) * 100 if exact_count > 0 else 0

results = pd.DataFrame(
    {
        "Метрика": [
            "Кількість унікальних IP",
            "Час виконання (сек)",
            "Похибка (%)",
        ],
        "Точний підрахунок (Set)": [
            exact_count,
            set_duration,
            0.00,
        ],
        "HyperLogLog": [
            hll_count,
            hll_duration,
            error,
        ],
    }
)


results["Точний підрахунок (Set)"] = results["Точний підрахунок (Set)"].map(
    lambda x: f"{x:.2f}" if isinstance(x, float) else f"{x:.0f}"
)
results["HyperLogLog"] = results["HyperLogLog"].map(
    lambda x: f"{x:.2f}" if isinstance(x, float) else f"{x:.0f}"
)

print("\n--- Результати порівняння ---\n")
print(results.to_string(index=False))
