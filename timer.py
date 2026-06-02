#!/usr/bin/env python3
import time
import sys
import os
import signal
import subprocess
from datetime import datetime

WORK_MINS = 25
SHORT_BREAK_MINS = 5
LONG_BREAK_MINS = 15
LONG_BREAK_EVERY = 4

DIGITS = {
    '0': ["█████", "█   █", "█   █", "█   █", "█████"],
    '1': ["  █  ", "  █  ", "  █  ", "  █  ", "  █  "],
    '2': ["█████", "    █", "█████", "█    ", "█████"],
    '3': ["█████", "    █", "█████", "    █", "█████"],
    '4': ["█   █", "█   █", "█████", "    █", "    █"],
    '5': ["█████", "█    ", "█████", "    █", "█████"],
    '6': ["█████", "█    ", "█████", "█   █", "█████"],
    '7': ["█████", "    █", "    █", "    █", "    █"],
    '8': ["█████", "█   █", "█████", "█   █", "█████"],
    '9': ["█████", "█   █", "█████", "    █", "█████"],
    ':': ["     ", "  █  ", "     ", "  █  ", "     "],
}

COLORS = {
    'work':  '\033[38;5;203m',  # coral red
    'short': '\033[38;5;83m',   # green
    'long':  '\033[38;5;39m',   # blue
    'dim':   '\033[38;5;240m',
    'bold':  '\033[1m',
    'reset': '\033[0m',
    'clear': '\033[2J\033[H',
}

session_log = []
pomodoros_done = 0


def hide_cursor():
    print('\033[?25l', end='', flush=True)

def show_cursor():
    print('\033[?25h', end='', flush=True)

def ding():
    try:
        subprocess.run(['afplay', '/System/Library/Sounds/Glass.aiff'], check=False)
    except Exception:
        print('\a', end='', flush=True)

def render_big_time(mm, ss):
    time_str = f"{mm:02d}:{ss:02d}"
    rows = ['', '', '', '', '']
    for ch in time_str:
        glyph = DIGITS.get(ch, ["     "] * 5)
        for i in range(5):
            rows[i] += glyph[i] + '  '
    return '\n'.join(rows)

def progress_bar(elapsed, total, width=40):
    pct = elapsed / total
    filled = int(width * pct)
    bar = '█' * filled + '░' * (width - filled)
    return f"[{bar}] {int(pct*100):3d}%"

def label_color(mode):
    if mode == 'work':
        return COLORS['work']
    elif mode == 'short':
        return COLORS['short']
    else:
        return COLORS['long']

def mode_label(mode):
    return {'work': 'FOCUS', 'short': 'SHORT BREAK', 'long': 'LONG BREAK'}[mode]

def session_summary():
    lines = []
    lines.append(f"\n  {COLORS['bold']}Session Summary{COLORS['reset']}")
    lines.append(f"  {COLORS['dim']}{'─'*32}{COLORS['reset']}")
    for s in session_log:
        icon = '🍅' if s['mode'] == 'work' else '☕'
        lines.append(f"  {icon}  {s['label']:<14} {s['start']} → {s['end']}")
    lines.append(f"\n  Pomodoros completed: {COLORS['bold']}{pomodoros_done}{COLORS['reset']}")
    return '\n'.join(lines)

def run_timer(duration_secs, mode):
    global pomodoros_done
    start_wall = datetime.now().strftime('%H:%M')
    start_time = time.time()
    color = label_color(mode)
    label = mode_label(mode)

    try:
        while True:
            elapsed = time.time() - start_time
            remaining = duration_secs - elapsed
            if remaining <= 0:
                remaining = 0

            mm = int(remaining) // 60
            ss = int(remaining) % 60

            big = render_big_time(mm, ss)
            bar = progress_bar(elapsed, duration_secs)

            out = COLORS['clear']
            out += f"\n  {color}{COLORS['bold']}{label}{COLORS['reset']}\n\n"
            out += '\n'.join('  ' + line for line in big.split('\n'))
            out += f"\n\n  {color}{bar}{COLORS['reset']}\n"
            out += f"\n  {COLORS['dim']}Pomodoros done: {pomodoros_done}   |   Press Ctrl+C to skip{COLORS['reset']}\n"

            print(out, end='', flush=True)

            if remaining <= 0:
                break

            time.sleep(0.5)

    except KeyboardInterrupt:
        pass  # skip this interval

    end_wall = datetime.now().strftime('%H:%M')
    session_log.append({'mode': mode, 'label': label, 'start': start_wall, 'end': end_wall})
    if mode == 'work':
        pomodoros_done += 1
    ding()

def prompt_continue(next_label):
    print(f"\n  {COLORS['bold']}Up next: {next_label}{COLORS['reset']}")
    print(f"  {COLORS['dim']}Press Enter to start, or Ctrl+C to quit...{COLORS['reset']} ", end='', flush=True)
    try:
        input()
    except KeyboardInterrupt:
        return False
    return True

def main():
    hide_cursor()
    signal.signal(signal.SIGINT, lambda s, f: None)  # handle in loops

    try:
        cycle = 0
        while True:
            # Work interval
            next_label = mode_label('work')
            if not prompt_continue(next_label):
                break
            run_timer(WORK_MINS * 60, 'work')
            cycle += 1

            # Break interval
            if cycle % LONG_BREAK_EVERY == 0:
                break_mode = 'long'
                break_dur = LONG_BREAK_MINS * 60
            else:
                break_mode = 'short'
                break_dur = SHORT_BREAK_MINS * 60

            if not prompt_continue(mode_label(break_mode)):
                break
            run_timer(break_dur, break_mode)

    except KeyboardInterrupt:
        pass
    finally:
        show_cursor()
        print(COLORS['clear'], end='')
        print(session_summary())
        print()

if __name__ == '__main__':
    main()
