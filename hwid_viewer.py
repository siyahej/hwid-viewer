"""
HWID Viewer - Donanım parmak izi okuyucu (sadece okur, hiçbir şeyi değiştirmez)

Makinenin donanım tanımlayıcılarını okur, ekrana yazar ve bunlardan
tek bir SHA-256 parmak izi (HWID hash) üretir. Lisans ve anti-cheat
sistemlerinin kullandığı temel mantığı gösterir.

Çalıştırma (Windows):  python hwid_viewer.py
"""

import hashlib
import platform
import subprocess
import uuid


def ps(command: str) -> str:
    """PowerShell komutu çalıştırıp çıktıyı döndürür. Hata olursa boş string."""
    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=15,
        )
        return result.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def get_cpu_id() -> str:
    return ps("(Get-CimInstance Win32_Processor | Select-Object -First 1).ProcessorId")


def get_motherboard_serial() -> str:
    return ps("(Get-CimInstance Win32_BaseBoard).SerialNumber")


def get_system_uuid() -> str:
    return ps("(Get-CimInstance Win32_ComputerSystemProduct).UUID")


def get_disk_serial() -> str:
    return ps("(Get-CimInstance Win32_DiskDrive | Select-Object -First 1).SerialNumber")


def get_mac_address() -> str:
    node = uuid.getnode()
    return ":".join(f"{(node >> shift) & 0xFF:02X}" for shift in range(40, -1, -8))


def build_fingerprint(components: dict) -> str:
    """Bileşenleri sıralı birleştirip SHA-256 hash üretir."""
    raw = "|".join(f"{key}={components[key]}" for key in sorted(components))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def main() -> None:
    if platform.system() != "Windows":
        print("Bu araç Windows için yazıldı (PowerShell / CIM kullanıyor).")
        return

    components = {
        "cpu_id": get_cpu_id(),
        "motherboard_serial": get_motherboard_serial(),
        "system_uuid": get_system_uuid(),
        "disk_serial": get_disk_serial(),
        "mac_address": get_mac_address(),
    }

    print("=== Donanım Tanımlayıcıları ===")
    for name, value in components.items():
        print(f"{name:20}: {value or '(okunamadı)'}")

    print("\n=== HWID Parmak İzi (SHA-256) ===")
    print(build_fingerprint(components))

    print(
        "\nNot: Bir bileşen değişirse (yeni disk, yeni ağ kartı vb.) hash de değişir."
        "\nBazı üreticiler seri numarasını boş ya da 'Default string' bırakır;"
        "\nsağlam bir sistem bu tür zayıf değerleri filtrelemelidir."
    )


if __name__ == "__main__":
    main()
    input("\nÇıkmak için Enter'a bas...")
