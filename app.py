import time
import threading
from services.snapshot import build_snapshot
from services.storage import save_snapshot, load_snapshot
from services.comparer import compare_snapshots
from services.telegram import send_notification as send_telegram
from services.telegram_updates import check_updates

# وقت الفحص الدوري لموقع السينما (600 ثانية = 10 دقائق)
CHECK_INTERVAL = 600


def telegram_listener():
    """شغال 24 ساعة في الثانية للرد الفوري على أوامر تيليجرام"""
    print("Telegram real-time listener started...")
    while True:
        try:
            check_updates()
        except Exception as e:
            print(f"Telegram update error: {e}")
        time.sleep(1)  # يفحص الرسائل الجديدة كل ثانية


def vox_tracker():
    """يفحص موقع VOX كل 10 دقائق ويبعت إشعار بالتغييرات"""
    print("VOX tracker loop started...")
    while True:
        try:
            old_snapshot = load_snapshot()
            new_snapshot = build_snapshot()
            changes = compare_snapshots(old_snapshot, new_snapshot)

            if changes:
                print("Changes detected:")
                for change in changes:
                    print(change)
                send_telegram(changes)
            else:
                print("No changes detected.")

            save_snapshot(new_snapshot)
        except Exception as e:
            print(f"VOX check error: {e}")

        time.sleep(CHECK_INTERVAL)


def main():
    # تشغيل مستمع تيليجرام في الخلفية للرد الفوري
    t_telegram = threading.Thread(target=telegram_listener, daemon=True)
    t_telegram.start()

    # تشغيل فاحص السينما في اللوب الرئيسي
    vox_tracker()


if __name__ == "__main__":
    main()
