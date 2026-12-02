import time
import threading
from services.snapshot import build_snapshot
from services.storage import save_snapshot, load_snapshot
from services.comparer import compare_snapshots
from services.telegram import send_notification as send_telegram
from services.telegram_updates import check_updates

CHECK_INTERVAL = 600  # فحص موقع VOX كل 10 دقائق (600 ثانية)
MAX_RUNTIME = 5 * 3600 + 50 * 60  # 5 ساعات و 50 دقيقة بالثواني
START_TIME = time.time()


def telegram_listener():
    """يرد على رسائل تيليجرام في نفس اللحظة"""
    while time.time() - START_TIME < MAX_RUNTIME:
        try:
            check_updates()
        except Exception as e:
            print(f"Telegram error: {e}")
        time.sleep(1)


def vox_tracker():
    """يفحص موقع VOX كل 10 دقائق"""
    while time.time() - START_TIME < MAX_RUNTIME:
        try:
            old_snapshot = load_snapshot()
            new_snapshot = build_snapshot()
            changes = compare_snapshots(old_snapshot, new_snapshot)

            if changes:
                send_telegram(changes)

            save_snapshot(new_snapshot)
        except Exception as e:
            print(f"VOX error: {e}")

        # ينتظر 10 دقائق مع مراقبة وقت انتهاء الجلسة
        for _ in range(CHECK_INTERVAL):
            if time.time() - START_TIME >= MAX_RUNTIME:
                break
            time.sleep(1)


def main():
    t_telegram = threading.Thread(target=telegram_listener, daemon=True)
    t_telegram.start()
    vox_tracker()
    print("Session finished. Handing over to next GitHub Action run...")


if __name__ == "__main__":
    main()
