# qemu-msys2

Windows 版的 [QEMU](https://www.qemu.org/)，一個 zip，解開就能用，不用安裝，也不用管理員權限。

QEMU 是 [MSYS2](https://www.msys2.org/)（CLANG64）編譯的。這裡只從它的套件取出需要的檔案，打包成一個 zip，沒有改過內容。這個 repo 不是 QEMU 或 MSYS2 官方的。

## 下載

檔案在[發行版](https://github.com/linzeyan/qemu-msys2/releases)。tag 的前半是使用它的專案：`linzeyan/vm/qemu-<版本>` 是給 `vm.exe` 用的，它會自己下載。`vm.exe` 是在 Windows 上建立 Ubuntu 虛擬機的工具。

| 檔案 | 內容 |
|---|---|
| `qemu-<版本>-windows-amd64.zip` | `qemu-system-x86_64.exe`、`qemu-img.exe`、它們需要的 DLL、韌體、每個元件的授權全文 |
| `qemu-<版本>-source.tar` | QEMU 和所有 DLL 的原始碼：MSYS2 的原始碼套件，每個都含原始碼、修改檔和編譯腳本（`PKGBUILD`） |
| `qemu-<版本>-dlls.txt` | zip 裡的每個檔案來自哪個套件、對應哪個原始碼套件、什麼授權，套件都附 SHA-256 |

- 只能模擬 x86-64 的電腦，韌體也只留 `vm.exe` 用得到的。需要完整的 QEMU，請安裝 MSYS2 的 [`mingw-w64-clang-x86_64-qemu`](https://packages.msys2.org/packages/mingw-w64-clang-x86_64-qemu)。
- 自己執行時要指定韌體的位置，否則會找不到 BIOS：在解開的資料夾裡執行 `qemu-system-x86_64.exe -L share\qemu …`。
- 需要 x64 處理器。在 ARM 的 Windows 上，它一開機就會結束。

## 來源

| zip 裡的檔案 | MSYS2 的套件 |
|---|---|
| `qemu-system-x86_64.exe`、`share/qemu/` 的韌體 | `mingw-w64-clang-x86_64-qemu` |
| `qemu-img.exe` | `mingw-w64-clang-x86_64-qemu-image-util` |
| `share/licenses/qemu/` | `mingw-w64-clang-x86_64-qemu-common` |
| DLL，和它們的授權 | 其他套件，全部列在 [`pack/dlls.txt`](pack/dlls.txt) |

- 套件和它的原始碼套件版本號相同，MSYS2 兩邊都公開：[套件](https://repo.msys2.org/mingw/clang64/)、[原始碼套件](https://repo.msys2.org/mingw/sources/)。
- 韌體（SeaBIOS、iPXE 等）的原始碼在 QEMU 的原始碼裡，`roms/` 和 `pc-bios/optionrom/`。

## 授權

QEMU 整體是 GPL v2，授權全文在 zip 裡的 `share/licenses/qemu/COPYING`，其他元件的在 `share/licenses/`。下面幾個 DLL 的授權比較嚴格：

| DLL | 授權 |
|---|---|
| `libdb-6.2.dll` | AGPL v3 或更新版本 |
| `libjbig-0.dll` | GPL v2 |
| `libfdt-1.dll`、`liblzo2-2.dll` | GPL v2 或更新版本 |

GLib、GTK 等是 LGPL。有幾個套件同時標了 GPL 和其他授權，全部列在 `pack/dlls.txt`。

這個 repo 裡打包用的程式是 [GPL-3.0](LICENSE)。

## 自己打包

在 Linux 或 Mac 上，需要 Go 和 Python 3，其他工具由腳本下載並核對。

```
make build      打包出 build/qemu-<版本>-windows-amd64.zip，第一次下載約 370 MB
make package    發行版的所有檔案，放在 build/package/，原始碼另外約 1 GB
make release    打 tag 並發布，要先 push，並登入 gh
```

每次打包出來的 zip 都完全相同，SHA-256 寫在 [`qemu.sha256`](qemu.sha256)，不同就會停下來。中斷了可以再跑一次，下載完的不會重抓。

## 換 QEMU 版本

1. 在 [MSYS2 的套件頁](https://packages.msys2.org/base/mingw-w64-qemu)看新的版本，寫進 `qemu.sha256` 的檔名。
2. 執行 `pack/dlls.py`。它找出需要哪些 DLL、在哪些套件裡，下載套件和原始碼，重寫 `pack/dlls.txt`。DLL 用 MSYS2 目前最新的版本。
3. `make build`。第一次會因為 SHA-256 不同而停下來，並印出新的值，填進 `qemu.sha256` 再跑一次。
4. 看 `pack/dlls.txt` 的授權有沒有變，有的話更新這一頁。
5. 用新的 zip 測過使用它的專案，再 `make release`。
