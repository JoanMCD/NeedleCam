<img src="icon.png" width="96" align="right" alt="NeedleCam">

# NeedleCam

[English](README.md) · [Deutsch](README.de.md) · **Español** · [Français](README.fr.md) · [Русский](README.ru.md) · [Polski](README.pl.md)

Visor para cámaras de aguja Wi-Fi económicas en Windows y Linux (macOS experimental), pensado para la inspección en electrónica: soldaduras, conectores, zonas bajo los componentes. Sin móvil, sin app, sin nube.

**[⬇ Descargar NeedleCam: Windows (ZIP)](https://github.com/JoanMCD/NeedleCam/releases/latest/download/NeedleCam-Windows.zip)** · **[Linux, macOS (ZIP)](https://github.com/JoanMCD/NeedleCam/releases/latest/download/NeedleCam.zip)** – descomprimir e iniciar como se describe abajo

## Para qué sirve
| Leer marcas diminutas en los componentes | Buscar puentes de soldadura entre los pines de un CI | Mirar debajo de los componentes |
|:-:|:-:|:-:|
| <img src="bilder/foto_beschriftung_1.jpg" width="270" alt="Leer marcas diminutas en los componentes"> | <img src="bilder/foto_pins_1.jpg" width="270" alt="Buscar puentes de soldadura entre los pines de un CI"> | <img src="bilder/foto_darunter_1.jpg" width="270" alt="Mirar debajo de los componentes"> |
| <img src="bilder/foto_beschriftung_2.jpg" width="270" alt="Leer marcas diminutas en los componentes"> | <img src="bilder/foto_pins_2.jpg" width="270" alt="Buscar puentes de soldadura entre los pines de un CI"> | <img src="bilder/foto_darunter_2.jpg" width="270" alt="Mirar debajo de los componentes"> |

<sub>Fotos originales hechas con la cámara, sin editar, 640 × 480 píxeles.</sub>

![NeedleCam](bilder/es.png)

<img src="bilder/es_neu.png" width="420" alt=""> <img src="bilder/es_einstellungen.png" width="380" alt="">

## Cámaras compatibles
Cámaras Wi-Fi con el chip **Taixin TXW810** cuya red se llama `softish-xxxxxx`. Suelen venderse como cámaras para el oído con la app «EarVision». Probado con dos cámaras (firmware 111 y 125). El mismo hardware con otro nombre debería reconocerse, pero no se ha probado.

**No es un producto sanitario.** El programa está pensado para la inspección técnica.

## Funciones
- Encuentra la cámara, la activa por Bluetooth, se conecta sola y después restablece tu Wi-Fi habitual
- Foto con la barra espaciadora o un clic en la imagen en directo, sonido de disparo (desactivable), pantalla completa con doble clic
- Tira con las últimas fotos, clic derecho: girar, reflejar, cambiar nombre, cortar, copiar, eliminar
- Varias cámaras, cada una con su nombre y su giro de imagen
- Mantener la imagen derecha con el sensor de posición de la cámara (menú ☰, desactivado por defecto; no es útil mirando en vertical hacia abajo)
- Foto automática si la imagen está quieta 3 segundos, solo con un motivo nuevo; pequeña flecha que indica la posición del botón (ambas en el menú ☰)
- Apagar la cámara desde el programa, si se desea también automáticamente cuando no se mueve
- Control de luz y nivel de batería
- Español, inglés, alemán, francés, ruso, polaco

## Manejo
| | |
|---|---|
| Barra espaciadora o clic en la imagen | Hacer una foto |
| Doble clic, Esc | Pantalla completa sí, no |
| Clic / clic derecho en una foto de la tira | Verla en grande hasta mover la cámara, hacer una foto, hacer clic o pulsar Esc / abrir, girar, reflejar, cambiar nombre, cortar, copiar, eliminar |
| «Girar» | Gira la imagen 90°, se guarda para cada cámara |
| «Apagar cámara» / «Conectar» | Desconecta la cámara, que se apaga sola en unos 3 minutos. El programa vuelve a buscar la cámara al pulsar «Conectar» o por sí solo tras 3,5 minutos. |
| ☰ Ajustes: Mantener la imagen derecha | La imagen sigue derecha al girar la cámara sobre su eje. Mirando en vertical hacia abajo el sensor no sabe dónde es arriba, allí es mejor desactivarlo. |
| ☰ Ajustes: Flecha de orientación | Flecha arriba a la derecha: indica hacia dónde apunta el botón de la cámara |
| ☰ Ajustes: Apagar si no se mueve | Desconecta la cámara tras 2 a 30 minutos sin movimiento (sensor de posición). Desactivado por defecto. Mirando en vertical hacia abajo no es fiable, porque el valor del sensor salta. |
| ☰ Foto automática | Hace una foto si la imagen está quieta 3 segundos y solo repite con un motivo claramente distinto. Desactivada en cada inicio. |

## La cámara
- **Botón:** mantener pulsado unos 2 segundos para encender. Si el botón apunta hacia arriba, la imagen está derecha.
- **Se apaga sola** tras unos 3 minutos sin conexión con un programa.
- Observado en nuestras dos cámaras, otros modelos pueden comportarse de otra forma.

| Luz | Significado |
|---|---|
| Apagada | La cámara está apagada |
| Parpadeo azul lento (unos 0,5 s sí, 0,5 s no) | Encendida, espera conexión |
| Azul fija | Conectada |
| Parpadeo azul rápido (unos 0,1 s sí, 0,1 s no) | Batería casi vacía |
| Roja | Cargando. Junto con el azul se ve rosa: encendida y cargando. |

Todos los cambios: [CHANGELOG](CHANGELOG.md) (en inglés)

## Requisitos
- **Windows** 10 (1903 o posterior) u 11, 64 bits, con [Python](https://www.python.org/downloads/windows/) 3.10+ incluido el lanzador `py`
- **Linux** con NetworkManager, BlueZ, `iw` y Python 3.10+. Debian/Ubuntu/Mint: `sudo apt install python3-venv iw libxcb-cursor0`
- **macOS** (experimental, **nunca probado en un Mac real**) con Python 3.10+. Permite el acceso a Bluetooth y a la red local.
- Wi-Fi y Bluetooth. Se recomienda un cable de red: sin él, el equipo queda sin conexión mientras la cámara transmite (el programa pregunta antes).

## Inicio
Windows: doble clic en `start.bat`. Linux: `./start.sh`. macOS: `start.command`. La primera vez se descargan los paquetes de Python y, en Windows y Linux, se crea un icono en el escritorio. Después no muevas la carpeta.

Mantén pulsado el botón de la cámara unos 2 segundos y confirma la nueva cámara una vez. No necesitas conocer su nombre: si acabas de encenderla, es la tuya.

## Si no funciona
- **La cámara solo admite un dispositivo.** Cierra la app del móvil y desconecta otros equipos. Si se corta la conexión, apaga y enciende la cámara.
- Windows 11 solo muestra la lista de redes Wi-Fi a programas con permiso de ubicación. El programa indica dónde activarlo.
- El registro está en `log.txt`, en la carpeta del programa. Contiene la dirección Wi-Fi de la cámara, que también es su contraseña.

## Licencia
[PolyForm Noncommercial 1.0.0](LICENSE.md): gratis para uso privado y otros usos no comerciales; no se permite el uso comercial. Sin relación con el fabricante de la cámara o de la app.
