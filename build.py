#!/usr/bin/env python3
"""Comprueba el entorno y construye uno o ambos POC con una clave RC4."""

import os
import shutil
import subprocess
import sys


Required = (
    "make",
    "x86_64-w64-mingw32-gcc",
    "x86_64-w64-mingw32-objdump",
    "python3",
    "zip",
    "cmp",
    "grep",
)

Targets = {
    "K7RKScan": "K7RKScan",
    "NSecKrnl": "NSecKrnl",
    "All": "all",
}

AllowedKey = frozenset(
    "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-._"
)

Packages = {
    "brew": {
        "make": "make",
        "x86_64-w64-mingw32-gcc": "mingw-w64",
        "x86_64-w64-mingw32-objdump": "mingw-w64",
        "python3": "python",
        "zip": "zip",
        "cmp": "diffutils",
        "grep": "grep",
    },
    "apt-get": {
        "make": "make",
        "x86_64-w64-mingw32-gcc": "gcc-mingw-w64-x86-64",
        "x86_64-w64-mingw32-objdump": "binutils-mingw-w64-x86-64",
        "python3": "python3",
        "zip": "zip",
        "cmp": "diffutils",
        "grep": "grep",
    },
    "dnf": {
        "make": "make",
        "x86_64-w64-mingw32-gcc": "mingw64-gcc",
        "x86_64-w64-mingw32-objdump": "mingw64-binutils",
        "python3": "python3",
        "zip": "zip",
        "cmp": "diffutils",
        "grep": "grep",
    },
    "pacman": {
        "make": "make",
        "x86_64-w64-mingw32-gcc": "mingw-w64-gcc",
        "x86_64-w64-mingw32-objdump": "mingw-w64-binutils",
        "python3": "python",
        "zip": "zip",
        "cmp": "diffutils",
        "grep": "grep",
    },
}


def Main(Arguments: list[str]) -> int:
    if len(Arguments) != 3 or Arguments[1] not in Targets:
        print(
            "Uso: build.py <K7RKScan|NSecKrnl|All> <clave RC4>",
            file=sys.stderr,
        )
        return 2

    Project = Arguments[1]
    Key = Arguments[2]
    if not Key or any(Character not in AllowedKey for Character in Key):
        print(
            "[-] La clave solo admite letras, números y los caracteres -._",
            file=sys.stderr,
        )
        return 2

    Missing = [Command for Command in Required if shutil.which(Command) is None]

    if Missing:
        print("[-] Dependencias ausentes:")
        for Command in Missing:
            print(f"    - {Command}")

        Manager = next((Name for Name in Packages if shutil.which(Name)), None)
        if Manager is None:
            print("[-] No se encontró brew, apt-get, dnf ni pacman.")
            print("[-] Instala manualmente las dependencias indicadas.")
            return 1

        Install = []
        for Command in Missing:
            Package = Packages[Manager][Command]
            if Package not in Install:
                Install.append(Package)

        print(f"[.] Gestor detectado: {Manager}")
        print(f"[.] Paquetes requeridos: {', '.join(Install)}")
        Answer = input("¿Quieres instalarlos ahora? [s/N]: ").strip().lower()
        if Answer not in {"s", "si", "sí"}:
            print("[.] Instalación cancelada.")
            return 1

        Prefix = [] if os.geteuid() == 0 or Manager == "brew" else ["sudo"]
        Commands = []
        if Manager == "apt-get":
            Commands.append(Prefix + [Manager, "update"])
        if Manager == "pacman":
            Commands.append(Prefix + [Manager, "-Sy", "--needed"] + Install)
        else:
            Commands.append(Prefix + [Manager, "install"] + Install)

        for Command in Commands:
            print(f"[.] Ejecutando: {' '.join(Command)}")
            if subprocess.run(Command, check=False).returncode != 0:
                print("[-] La instalación no pudo completarse.")
                return 1

        Missing = [Command for Command in Required if shutil.which(Command) is None]
        if Missing:
            print(f"[-] Aún no están disponibles: {', '.join(Missing)}")
            print("[-] Revisa PATH y vuelve a ejecutar este script.")
            return 1

    print("[+] Entorno de compilación preparado.", flush=True)

    Command = ["make", Targets[Project]]
    if Project in {"NSecKrnl", "All"}:
        Command.append(f"Rc4Key={Key}")
    if Project in {"K7RKScan", "All"}:
        Command.append(f"Key={Key}")

    Root = os.path.dirname(os.path.abspath(__file__))
    print(f"[.] Construyendo {Project}...", flush=True)
    Result = subprocess.run(Command, cwd=Root, check=False).returncode
    if Result != 0:
        print(f"[-] La construcción de {Project} falló.", file=sys.stderr)
        return Result

    print(f"[+] Construcción de {Project} completada.")
    return 0


if __name__ == "__main__":
    sys.exit(Main(sys.argv))
