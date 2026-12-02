import os
import shutil
import time

# --- B-Tree Simulation (In-place updates, Disk Page friendly) ---
class SimpleBTree:
    def __init__(self):
        self.store = {}

    def put(self, key, value):
        # B-Trees update data in-place, causing random I/O on disk blocks
        self.store[key] = value

    def get(self, key):
        return self.store.get(key)


# --- LSM-Tree Simulation (Append-only MemTable + SSTables) ---
class SimpleLSMTree:
    def __init__(self, data_dir="./sstables"):
        self.data_dir = data_dir
        if os.path.exists(data_dir):
            shutil.rmtree(data_dir)
        os.makedirs(data_dir)
        
        # MemTable: In-memory sorted buffer optimized for fast writes
        self.memtable = {}
        self.sstables = []  # List of immutable disk files (Sorted String Tables)
        self.max_memtable_size = 3

    def put(self, key, value):
        # LSM writes are always sequential (append to memory)
        self.memtable[key] = value
        if len(self.memtable) >= self.max_memtable_size:
            self._flush_memtable()

    def _flush_memtable(self):
        # Flush sorted memtable to disk as an immutable SSTable (Sequential I/O)
        sorted_data = sorted(self.memtable.items())
        self.sstables.insert(0, sorted_data)  # newest first
        self.memtable = {}

    def get(self, key):
        # 1. Search in MemTable first
        if key in self.memtable:
            return self.memtable[key]
        
        # 2. Search in SSTables from newest to oldest
        for sstable in self.sstables:
            # Binary search could be used here
            for k, v in sstable:
                if k == key:
                    return v
        return None


def benchmark():
    print("=== LSM-Tree vs B-Tree Storage Engine Demo ===\n")
    
    # Initialize engines
    btree = SimpleBTree()
    lsm = SimpleLSMTree()

    # 1. Write Benchmark (High Write Throughput for LSM)
    print("--- Writing 5 keys ---")
    start_time = time.time()
    for i in range(1, 6):
        key = f"user:{i}"
        val = f"data_{i}"
        btree.put(key, val)
        lsm.put(key, val)
        print(f"Written: {key} -> {val}")
    print(f"Write phase completed.\n")

    # 2. Read Benchmark
    print("--- Reading keys ---")
    print(f"B-Tree lookup 'user:3': {btree.get('user:3')}")
    print(f"LSM-Tree lookup 'user:3': {lsm.get('user:3')}")
    print(f"LSM-Tree lookup 'user:99' (Non-existent): {lsm.get('user:99')}\n")

    # 3. Update Benchmark (Demonstrating LSM append-only nature vs B-Tree in-place)
    print("--- Updating key 'user:2' ---")
    btree.put("user:2", "updated_data_2")
    lsm.put("user:2", "updated_data_2")
    
    print(f"B-Tree updated 'user:2': {btree.get('user:2')}")
    print(f"LSM-Tree updated 'user:2': {lsm.get('user:2')}")

    # Cleanup
    if os.path.exists("./sstables"):
        shutil.rmtree("./sstables")

if __name__ == "__main__":
    benchmark()
