# Android Storage Rescue (3 Free Open-Source Paths)

A curated 3-path guide and zero-risk ADB cache-trim helper for freeing storage on a full Android phone without shady adware cleaners or paid Pro locks.

Every tool below is 100% free, open source, and downloaded directly from its official upstream GitHub repository.

## Choose your path

| Path | What you need | Best for | Official open-source tools |
|---|---|---|---|
| **1. Phone only** | Android phone only | Clearing app caches and finding duplicate photos/files without a PC or debugging setup | [android-appcachecleaner](https://github.com/bmx666/android-appcachecleaner) (AGPL-3.0) + [Cedinia (`czkawka`)](https://github.com/qarmin/czkawka) |
| **2. Phone + Shizuku** | Android 11+ (Wireless Debugging) | System-wide cache trim and safe bloatware removal right on the phone, no PC needed | [Shizuku](https://github.com/RikkaApps/Shizuku) (Apache-2.0) + [AppManager](https://github.com/MuntashirAkon/AppManager) + [Canta](https://github.com/samolego/Canta) (LGPL-3.0) + [Cedinia](https://github.com/qarmin/czkawka) |
| **3. PC + ADB** | Windows / macOS / Linux + USB cable | Fastest 1-command global cache trim across all apps plus full GUI debloat | [`scripts/trim-cache.ps1`](scripts/trim-cache.ps1) / [`scripts/trim-cache.sh`](scripts/trim-cache.sh) + [UAD-ng](https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation) (GPL-3.0) + [Czkawka](https://github.com/qarmin/czkawka) |

---

## Path 1: Phone only (no PC, no Shizuku)

1. **Clear app caches automatically:** Install **Cache Cleaner** from [`bmx666/android-appcachecleaner`](https://github.com/bmx666/android-appcachecleaner/releases).
   - How it works: uses Android's **Accessibility Service** to open each app's Storage page and tap "Clear cache" for you.
   - Permission note: only grant Accessibility while running a cleanup, then turn it off when finished if you prefer. It never clears app data or logins.
2. **Find duplicate files and similar photos:** Install **`cedinia.apk`** from [`qarmin/czkawka`](https://github.com/qarmin/czkawka/releases).
   - How it works: native Android frontend powered by Czkawka's hash and perceptual-image engine. Review matches before deleting so originals stay intact.

---

## Path 2: Phone + Shizuku (system-level on phone)

1. **Start Shizuku:** Install [`RikkaApps/Shizuku`](https://github.com/RikkaApps/Shizuku/releases), enable Developer Options and Wireless Debugging, pair, and tap **Start**.
2. **Trim all app caches in one tap:** Install [`MuntashirAkon/AppManager`](https://github.com/MuntashirAkon/AppManager/releases), set mode to Shizuku in Settings, open **1-Click Ops**, and run **Trim Caches in All Apps**.
   - Note: this uses Android's built-in cache trimmer, leaving logins and app databases untouched.
3. **Remove preinstalled bloatware safely (optional):** Install [`samolego/Canta`](https://github.com/samolego/Canta/releases) and filter by **Recommended** badges sourced from Universal Android Debloater lists. Removed user-0 apps can be restored inside Canta.
4. **Clean duplicate media:** Use `cedinia.apk` from [`qarmin/czkawka`](https://github.com/qarmin/czkawka/releases).

---

## Path 3: PC + ADB (fastest 1-command trim)

Enable **USB Debugging** on your phone, connect via USB-C, accept the RSA prompt, and run the dry-run check first.

### Windows (PowerShell)

```powershell
# 1. Dry-run (read-only check of /data usage)
.\scripts\trim-cache.ps1

# 2. Trim rebuildable app caches safely
.\scripts\trim-cache.ps1 -Execute
```

### macOS / Linux (Bash)

```bash
chmod +x ./scripts/trim-cache.sh

# 1. Dry-run (read-only check of /data usage)
./scripts/trim-cache.sh

# 2. Trim rebuildable app caches safely
./scripts/trim-cache.sh --execute
```

### What `pm trim-caches` does

The script runs:

```bash
adb shell pm trim-caches 999999999999
```

Asking Android's Package Manager for a large free-space target instructs the OS itself to purge expendable app caches globally. It never runs `pm clear` and never touches `/sdcard/DCIM`, `/sdcard/Documents`, or chat databases.

For safe PC-based debloating, use [`Universal-Debloater-Alliance/universal-android-debloater-next-generation`](https://github.com/Universal-Debloater-Alliance/universal-android-debloater-next-generation/releases) and stick to the **Recommended** safety tier.

---

## Verify tests (optional)

```bash
pytest tests -v
```
