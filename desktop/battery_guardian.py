#!/usr/bin/env python3
"""
Battery Guardian - Desktop (Windows / macOS / Linux)
Notifies you when battery reaches the configured threshold (default: 95%).

Requirements:
    pip install psutil plyer
"""

import time
import sys
import argparse
import platform
import psutil

# ── Optional plyer for richer notifications ───────────────────────────────────
try:
    from plyer import notification as plyer_notify
    HAS_PLYER = True
except ImportError:
    HAS_PLYER = False


# ──────────────────────────────────────────────────────────────────────────────
# Platform-specific native notification fallbacks
# ──────────────────────────────────────────────────────────────────────────────

def _notify_windows(title: str, message: str) -> None:
    """Windows 10/11 toast via PowerShell (no extra deps)."""
    import subprocess
    ps_script = (
        f"[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, "
        f"ContentType = WindowsRuntime] | Out-Null; "
        f"$template = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent("
        f"[Windows.UI.Notifications.ToastTemplateType]::ToastText02); "
        f"$template.SelectSingleNode('//text[@id=1]').InnerText = '{title}'; "
        f"$template.SelectSingleNode('//text[@id=2]').InnerText = '{message}'; "
        f"$toast = [Windows.UI.Notifications.ToastNotification]::new($template); "
        f"[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier('Battery Guardian')"
        f".Show($toast);"
    )
    subprocess.run(["powershell", "-Command", ps_script], capture_output=True)


def _notify_macos(title: str, message: str) -> None:
    """macOS notification via osascript."""
    import subprocess
    script = f'display notification "{message}" with title "{title}" sound name "Glass"'
    subprocess.run(["osascript", "-e", script], capture_output=True)


def _notify_linux(title: str, message: str) -> None:
    """Linux notification via notify-send (libnotify)."""
    import subprocess
    subprocess.run(["notify-send", "-i", "battery", title, message], capture_output=True)


def send_notification(title: str, message: str) -> None:
    """Send a desktop notification using the best available method."""
    if HAS_PLYER:
        try:
            plyer_notify.notify(
                title=title,
                message=message,
                app_name="Battery Guardian",
                timeout=10,
            )
            return
        except Exception:
            pass  # fall through to platform fallbacks

    os_name = platform.system()
    try:
        if os_name == "Windows":
            _notify_windows(title, message)
        elif os_name == "Darwin":
            _notify_macos(title, message)
        elif os_name == "Linux":
            _notify_linux(title, message)
        else:
            print(f"[Battery Guardian] {title}: {message}")
    except Exception as exc:
        print(f"[Battery Guardian] Could not send notification: {exc}")
        print(f"  → {title}: {message}")


# ──────────────────────────────────────────────────────────────────────────────
# Core monitoring logic
# ──────────────────────────────────────────────────────────────────────────────

def get_battery_status():
    """Return (percent, is_plugged_in) or (None, None) if no battery."""
    batt = psutil.sensors_battery()
    if batt is None:
        return None, None
    return batt.percent, batt.power_plugged


def monitor(
    threshold: int = 95,
    check_interval: int = 60,
    notify_repeat_minutes: int = 5,
) -> None:
    """
    Poll battery status every `check_interval` seconds.
    Send a notification when battery >= threshold and charger is connected.
    Re-notify every `notify_repeat_minutes` minutes if still above threshold.
    """
    print(f"[Battery Guardian] Started — threshold: {threshold}%, "
          f"check every {check_interval}s, re-notify every {notify_repeat_minutes}min")

    last_notified_at: float = 0.0   # epoch seconds of last notification
    notified_this_cycle: bool = False

    while True:
        percent, plugged = get_battery_status()

        if percent is None:
            print("[Battery Guardian] No battery detected. "
                  "Running on desktop without a battery?")
            time.sleep(check_interval)
            continue

        now = time.time()
        above_threshold = percent >= threshold

        if above_threshold and plugged:
            repeat_interval = notify_repeat_minutes * 60
            if not notified_this_cycle or (now - last_notified_at) >= repeat_interval:
                send_notification(
                    title="🔋 Battery Guardian",
                    message=f"Battery is at {percent:.0f}%! "
                            f"Please unplug your charger to protect battery health.",
                )
                print(f"[{time.strftime('%H:%M:%S')}] Notified — {percent:.0f}% (plugged in)")
                last_notified_at = now
                notified_this_cycle = True
        else:
            # Reset cycle when battery drops below threshold or charger unplugged
            if notified_this_cycle and (not above_threshold or not plugged):
                notified_this_cycle = False
                print(f"[{time.strftime('%H:%M:%S')}] Reset — "
                      f"{percent:.0f}% | plugged={plugged}")

        time.sleep(check_interval)


# ──────────────────────────────────────────────────────────────────────────────
# CLI entry point
# ──────────────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Battery Guardian — get notified when charging exceeds a threshold.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--threshold", "-t",
        type=int,
        default=95,
        metavar="PERCENT",
        help="Battery percentage at which to notify (1–100).",
    )
    parser.add_argument(
        "--interval", "-i",
        type=int,
        default=60,
        metavar="SECONDS",
        help="How often to poll battery status (seconds).",
    )
    parser.add_argument(
        "--repeat", "-r",
        type=int,
        default=5,
        metavar="MINUTES",
        help="Re-notify interval if still above threshold (minutes).",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Send a test notification and exit.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not (1 <= args.threshold <= 100):
        print("Error: --threshold must be between 1 and 100.", file=sys.stderr)
        sys.exit(1)

    if args.test:
        print("[Battery Guardian] Sending test notification …")
        send_notification(
            title="🔋 Battery Guardian — Test",
            message=f"Notifications are working! Threshold set to {args.threshold}%.",
        )
        print("Done.")
        return

    try:
        monitor(
            threshold=args.threshold,
            check_interval=args.interval,
            notify_repeat_minutes=args.repeat,
        )
    except KeyboardInterrupt:
        print("\n[Battery Guardian] Stopped.")


if __name__ == "__main__":
    main()
