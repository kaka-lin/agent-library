---
name: memory-test
description: Generic memory and resource leak test for Python/AI backend servers (RSS, GPU VRAM, child and orphan processes). Use when asked to check a Python/AI server for memory, VRAM or child-process leaks.
---

# Memory Leak Test

Run memory and resource leak diagnostics against a running Python backend server. Placeholders in angle brackets are project-specific. A project may provide its own memory-test skill with its real commands; prefer it when present.

## Prerequisites

- Server must NOT already be running on the target port.
- `nvidia-smi` available if GPU metrics are needed.
- Project-specific environment variables are set.

## Steps

1. **Start the server**

    ```bash
    export <ENV_VAR>=<VALUE>
    <START_COMMAND>
    ```

    Wait until the log confirms the server is listening.

2. **Capture baseline metrics**

    In a separate terminal, before sending any requests:

    - Main process memory:

        ```bash
        ps -eo pid,ppid,rss,vsz,etime,args | grep "<server_process_pattern>" | grep -v grep
        ```

    - GPU VRAM, if applicable:

        ```bash
        nvidia-smi --query-gpu=index,memory.used,memory.total --format=csv,noheader,nounits
        ```

    - Child processes (workers, subprocesses):

        ```bash
        pgrep -fa "<child_process_pattern>" | wc -l
        ```

3. **Run request/stop cycles**

    Run at least 3 request/stop cycles. After each stop, re-run the baseline commands from step 2 and compare:

    - RSS should return close to the baseline; growth across cycles indicates a leak.
    - VRAM should return to the baseline.
    - The child process count should be `0`; leftovers indicate a cleanup failure.

4. **Check for orphan and zombie processes**

    After all cycles:

    ```bash
    # Orphans: re-parented to PID 1
    ps -eo pid,ppid,rss,etime,args | grep "<server_process_pattern>" | awk '$2 == 1'

    # Zombies
    ps -eo pid,stat,args | grep "<server_process_pattern>" | grep -E "Z|defunct"
    ```

5. **Stop the server and verify cleanup**

    Stop the server (`Ctrl+C` or `kill`), then re-run the step 2 commands: server and child process counts should be `0`, and VRAM back to its pre-start level.
