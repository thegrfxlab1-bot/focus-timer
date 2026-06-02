# Focus Timer

A terminal Pomodoro timer with a big-digit display and session summary.

## Usage

```bash
python3 timer.py
```

Press **Enter** to start each interval, **Ctrl+C** to skip to the next one, and **Ctrl+C** at the prompt to quit and see your session summary.

## Defaults

| Interval       | Duration |
|----------------|----------|
| Focus          | 25 min   |
| Short break    | 5 min    |
| Long break     | 15 min   |
| Long break every | 4 pomodoros |

## Requirements

- Python 3
- macOS (uses `afplay` for the end-of-interval ding; falls back to a terminal bell on other systems)
