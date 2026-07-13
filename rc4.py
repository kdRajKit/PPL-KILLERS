"""Cifra o descifra los drivers de NSecKrnl y K7RKScan con RC4."""

import sys


def Rc4Crypt(Data: bytes, Key: bytes) -> bytes:
    """Aplica RC4; la misma operación cifra y descifra."""
    if not Key:
        raise ValueError("la clave no puede estar vacía")

    State = list(range(256))
    Second = 0
    for First in range(256):
        Second = (Second + State[First] + Key[First % len(Key)]) & 0xFF
        State[First], State[Second] = State[Second], State[First]

    Result = bytearray(len(Data))
    First = 0
    Second = 0
    for Index, Value in enumerate(Data):
        First = (First + 1) & 0xFF
        Second = (Second + State[First]) & 0xFF
        State[First], State[Second] = State[Second], State[First]
        Result[Index] = Value ^ State[(State[First] + State[Second]) & 0xFF]

    return bytes(Result)


def ProcessFile(InputPath: str, OutputPath: str, KeyText: str) -> None:
    """Procesa un archivo y propaga cualquier fallo al proceso llamador."""
    Key = KeyText.encode("ascii")
    if not Key:
        raise ValueError("la clave no puede estar vacía")

    with open(InputPath, "rb") as InputFile:
        Data = InputFile.read()
    if not Data:
        raise ValueError("el archivo de entrada está vacío")

    Result = Rc4Crypt(Data, Key)
    with open(OutputPath, "wb") as OutputFile:
        OutputFile.write(Result)

    print(f"[+] Procesados {len(Data)} bytes: {OutputPath}")


def Main(Arguments: list[str]) -> int:
    """Valida la CLI y devuelve un código de error útil para make."""
    if len(Arguments) != 4:
        print("Uso: rc4.py <origen> <destino> <clave ASCII>", file=sys.stderr)
        return 2

    try:
        ProcessFile(Arguments[1], Arguments[2], Arguments[3])
    except (OSError, UnicodeEncodeError, ValueError) as Error:
        print(f"[-] RC4: {Error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(Main(sys.argv))
