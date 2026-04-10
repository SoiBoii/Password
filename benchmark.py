import time
import hashlib
import bcrypt
from argon2 import PasswordHasher
from passlib.hash import pbkdf2_sha256
import psutil
import pandas as pd
import numpy as np
from tqdm import tqdm

TEST_PASSWORD = "StrongPassword123!"
NUM_ITERATIONS = 30
RESULTS = []

def measure_memory():
    process = psutil.Process()
    return process.memory_info().rss / (1024 * 1024)

def measure_cpu():
    return psutil.cpu_percent(interval=None)

def benchmark(name, hash_function, brute_force_factor):
    times = []
    cpu_usage = []

    start_mem = measure_memory()

    for _ in tqdm(range(NUM_ITERATIONS), desc=name):
        start = time.time()
        hash_function(TEST_PASSWORD)
        end = time.time()
        times.append(end - start)
        cpu_usage.append(measure_cpu())

    end_mem = measure_memory()

    avg_time = np.mean(times)
    std_time = np.std(times)
    throughput = 1 / avg_time
    memory_used = max(end_mem - start_mem, 0.0001)
    avg_cpu = np.mean(cpu_usage)

    brute_force_time = brute_force_factor
    sei = (brute_force_time * memory_used) / avg_time

    RESULTS.append({
        "Algorithm": name,
        "Avg_Time_sec": avg_time,
        "Std_Time_sec": std_time,
        "Throughput_ops_per_sec": throughput,
        "Memory_MB": memory_used,
        "CPU_percent": avg_cpu,
        "BruteForceFactor": brute_force_time,
        "SEI": sei
    })

# ============================
# SHA256
# ============================
benchmark("SHA256", lambda p: hashlib.sha256(p.encode()).hexdigest(), 0.01)

# ============================
# bcrypt
# ============================
for rounds in [6, 8, 10, 12, 14, 16]:
    benchmark(
        f"bcrypt_r{rounds}",
        lambda p, r=rounds: bcrypt.hashpw(p.encode(), bcrypt.gensalt(rounds=r)),
        brute_force_factor=rounds * 5
    )

# ============================
# Argon2
# ============================
for mem in [4096, 8192, 16384, 32768, 65536]:
    for t_cost in [1, 2, 3, 4]:
        for parallel in [1, 2]:
            ph = PasswordHasher(memory_cost=mem, time_cost=t_cost, parallelism=parallel)

            benchmark(
                f"Argon2_m{mem}_t{t_cost}_p{parallel}",
                lambda p, ph=ph: ph.hash(p),
                brute_force_factor=(mem/1000)*t_cost*parallel
            )

# ============================
# PBKDF2
# ============================
for iters in [50000, 100000, 200000, 400000, 800000]:
    benchmark(
        f"PBKDF2_{iters}",
        lambda p, i=iters: pbkdf2_sha256.using(rounds=i).hash(p),
        brute_force_factor=iters / 5000
    )

df = pd.DataFrame(RESULTS)
df.to_csv("results.csv", index=False)

print("\nExperiment Completed")
print(df.sort_values("SEI", ascending=False))
