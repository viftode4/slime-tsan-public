import psutil, os
def ops():
    p = psutil.Process(os.getpid())
    return [psutil.cpu_times, psutil.virtual_memory, psutil.disk_partitions, p.memory_info, p.cpu_times, p.open_files, p.threads, psutil.pids,
            psutil.net_if_addrs, psutil.boot_time, p.num_fds, psutil.cpu_count, p.cmdline, p.environ, lambda: psutil.disk_usage("/"),
            lambda: psutil.cpu_percent(interval=None), psutil.net_io_counters, psutil.swap_memory, p.memory_maps, lambda: psutil.net_connections("inet"),
            p.status, p.ppid, lambda: list(psutil.process_iter(["pid", "name"])), psutil.cpu_stats, psutil.net_if_stats, psutil.users, p.io_counters, p.cwd, p.exe, p.nice]
