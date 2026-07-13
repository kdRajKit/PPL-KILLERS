# BYOVD Killer

Pruebas de concepto **Bring Your Own Vulnerable Driver (BYOVD)** para finalizar
procesos protegidos Antimalware Protected Process Light mediante los drivers
`K7RKScan` y `NSecKrnl`, empaquetados con cifrado RC4.

## Demostración

[![Demostración BYOVD Killer](killers.gif)](killers.mov)

[Reproducir el vídeo](killers.mov)

## Presentación

[![Presentación BYOVD Killer](BYOVD_KILLER.png)](BYOVD_KILLER.pdf)

[Abrir la presentación](BYOVD_KILLER.pdf)

## Contenido

```text
.
├── BYOVD_KILLER.pdf
├── BYOVD_KILLER.png
├── killers.gif
├── killers.mov
└── POC
    ├── K7RKScan
    ├── NSecKrnl
    ├── Makefile
    ├── build.py
    └── rc4.py
```

## Construcción

Desde la carpeta `POC`:

```bash
python3 build.py K7RKScan MiClave
python3 build.py NSecKrnl MiClave
python3 build.py All MiClave
```

`build.py` comprueba el entorno antes de compilar. Si falta alguna dependencia,
muestra los paquetes necesarios y solicita confirmación antes de instalarlos.

Los paquetes resultantes se guardan en:

```text
POC/K7RKScan/dist/K7RKScan.zip
POC/NSecKrnl/dist/NSecKrnlPoc.zip
```

## Ejecución

Extrae el paquete correspondiente y abre una consola de Windows como
administrador:

```text
main.exe proceso.exe MiClave
```

La clave debe coincidir exactamente con la utilizada durante la construcción.
El ejecutable y el driver cifrado deben proceder del mismo paquete.

## Requisitos

- Python 3
- GNU Make
- MinGW-w64 para AMD64
- Windows x64 para ejecutar las pruebas
