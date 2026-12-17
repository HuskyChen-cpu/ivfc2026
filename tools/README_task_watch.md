# task_watch.py — event-driven task detection (no sleep polling)

Generic watcher used locally and on the workstation to replace `sleep`-based
status polling.  It blocks in the kernel (inotify / pidfd / HTTP readiness)
and can automatically launch the next command when a task finishes.

## Commands

```bash
# Wait until a completion marker appears in one or more files, then continue
python3 tools/task_watch.py waitfile \
  --file /path/driver.log --pattern 'DONE out=' \
  --timeout 0 \
  --command 'bash next_stage.sh'

# Wait for a process to exit (pidfd + poll), then continue
python3 tools/task_watch.py waitpid --pid "$PID" --timeout 0 \
  --command 'bash next_stage.sh'

# Wait for an HTTP health endpoint to match a regex
python3 tools/task_watch.py waithttp \
  --url http://127.0.0.1:50053/health --pattern '"ok"\s*:\s*true' \
  --timeout 200
```

- `--timeout 0` (default) waits indefinitely; a timeout returns exit code 124.
- `waitfile` scans existing file content first, then uses inotify on the
  parent directory (tolerates file creation/rotation).
- `waitpid` uses `pidfd_open` + `poll`; fallback is `tail --pid`.
- `--command` runs via shell after detection and its exit code is returned.

## Usage in this repo

- `tools/ws_release_pipeline.sh` (workstation): builds the image, waits for
  push/archive child processes with `waitpid`, waits for model-service
  readiness with `waitfile` inside the selfcheck container, then runs the
  official `--check-only` and writes `AUTO_PIPELINE_DONE`.  No `sleep` calls.
- `r21_event_suite.sh` (local serial CARLA suite): tunnel health uses
  `waithttp`; local suite watchers use `waitpid` to auto-chain the next suite.
- Remote completion watcher: an SSH connection runs
  `task_watch.py waitfile` on the workstation and exits when done; local
  follow-up tasks run from its `--command`/shell continuation.
