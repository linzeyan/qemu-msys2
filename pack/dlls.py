#!/usr/bin/env python3
"""Writes pack/dlls.txt for the QEMU that qemu.sha256 names, with the DLLs that MSYS2 has for it now.

Usage: pack/dlls.py
Also downloads the source packages, about 1 GB, because only that tells their SHA-256. Downloads stay in build/.
"""

import hashlib
import os
import re
import struct
import subprocess
import tempfile

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPO = "https://repo.msys2.org/mingw"
FILES = {
    "qemu": ["bin/qemu-system-x86_64.exe"] + [
        f"share/qemu/{name}" for name in ("bios-256k.bin", "kvmvapic.bin", "vgabios-stdvga.bin", "efi-virtio.rom", "linuxboot_dma.bin")],
    "qemu-image-util": ["bin/qemu-img.exe"],
    "qemu-common": [f"share/licenses/qemu/{name}" for name in ("COPYING", "COPYING.LIB", "LICENSE", "roms/seabios", "roms/ipxe")],
}
LOADED_BY_NAME = {"SDL2.dll": ["SDL3.dll"]}
HEADER = """\
# What the QEMU for vm.exe is made of, written by pack/dlls.py. Separated by tabs:
# SHA-256 and name of the package, SHA-256 and name of its source package, licence, files and folders.
# The packages are at https://repo.msys2.org/mingw/clang64/, the source packages at https://repo.msys2.org/mingw/sources/
"""


def packages(folder):
    """All packages of MSYS2 CLANG64: name to what the repository says about it."""
    subprocess.run(["curl", "-fsSL", "--retry", "3", "-o", f"{folder}/clang64.files", f"{REPO}/clang64/clang64.files"], check=True)
    subprocess.run(["pack/unpack.sh", f"{folder}/clang64.files", f"{folder}/all"], check=True)
    found = {}
    for entry in os.listdir(f"{folder}/all"):
        text = "".join(open(f"{folder}/all/{entry}/{part}").read() + "\n" for part in ("desc", "files"))
        fields = {key: values.split("\n") for key, values in re.findall(r"%(\w+)%\n(.*?)\n\n", text, re.S)}
        found[short(fields["NAME"][0])] = fields
    return found


def short(name):
    return re.split("[<>=]", name)[0].removeprefix("mingw-w64-clang-x86_64-")


def needed(everything, name):
    """The names of a package and of all that it depends on."""
    provider = {short(other): n for n, p in everything.items() for other in p.get("PROVIDES", [])}
    names = [name]
    for n in names:
        for other in map(short, everything[n].get("DEPENDS", [])):
            if (found := other if other in everything else provider[other]) not in names:
                names.append(found)
    return names


def imports(path):
    """The DLLs that Windows loads together with this program or DLL."""
    b = open(path, "rb").read()
    pe, = struct.unpack_from("<I", b, 0x3C)
    count, size = struct.unpack_from("<H12xH", b, pe + 6)
    sections = [struct.unpack_from("<4I", b, pe + 24 + size + 40 * i + 8) for i in range(count)]

    def at(address):
        return next(raw + address - start for length, start, _, raw in sections if start <= address < start + length)

    table, = struct.unpack_from("<I", b, pe + 24 + 112 + 8)
    entry = at(table)
    while name := struct.unpack_from("<I", b, entry + 12)[0]:
        yield b[at(name):b.index(b"\0", at(name))].decode()
        entry += 20


def main():
    version = re.search(r"qemu-(.+)-windows-amd64\.zip", open("qemu.sha256").read())[1]
    with tempfile.TemporaryDirectory() as temp:
        everything = packages(temp)
        if (newest := everything["qemu"]["VERSION"][0]) != version:
            raise SystemExit(f"MSYS2 has QEMU {newest} now, qemu.sha256 names {version}")
        owner = {}
        for name in [*needed(everything, "qemu"), *sorted(everything)]:
            for file in everything[name].get("FILES", []):
                if re.fullmatch(r"clang64/bin/[^/]+\.dll", file):
                    owner.setdefault(os.path.basename(file).lower(), (name, file.removeprefix("clang64/")))
        del owner["opengl32.dll"]

        packed = {name: list(files) for name, files in FILES.items()}
        waiting = [(name, file) for name, files in FILES.items() for file in files if file.startswith("bin/")]
        for name, file in waiting:
            info = everything[name]
            package = info["FILENAME"][0]
            subprocess.run(["pack/get.sh", "build/packages", f"{REPO}/clang64/{package}", info["SHA256SUM"][0]], check=True)
            subprocess.run(["pack/unpack.sh", f"build/packages/{package}", temp, f"clang64/{file}"], check=True)
            for dll in [*imports(f"{temp}/clang64/{file}"), *LOADED_BY_NAME.get(os.path.basename(file), [])]:
                if (found := owner.get(dll.lower())) and found not in waiting:
                    waiting.append(found)
                    packed.setdefault(found[0], []).append(found[1])

    rows = []
    for name in [*FILES, *sorted(packed.keys() - FILES)]:
        info = everything[name]
        if name not in FILES:
            packed[name] += {m[1] for file in info["FILES"] if (m := re.match(r"clang64/(share/licenses/[^/]+)/.", file))}
        source = f"{info['BASE'][0]}-{info['VERSION'][0]}.src.tar.zst"
        path = f"build/source/{source}"
        if not os.path.exists(path):
            os.makedirs("build/source", exist_ok=True)
            subprocess.run(["curl", "-fL#", "--retry", "3", "-o", f"{path}.part", f"{REPO}/sources/{source}"], check=True)
            os.rename(f"{path}.part", path)
        licence = " AND ".join(info["LICENSE"]).replace("spdx:", "")
        rows.append([info["SHA256SUM"][0], info["FILENAME"][0], hashlib.sha256(open(path, "rb").read()).hexdigest(), source, licence, " ".join(sorted(packed[name]))])
    with open("pack/dlls.txt", "w") as f:
        f.write(HEADER + "".join("\t".join(row) + "\n" for row in rows))


main()
