# Campbell Scientific CR1000X

Pieza Fritzing destinada a documentar conexiones del registrador de datos
Campbell Scientific CR1000X.

## Versión

**1.1.0**

## Características

- 54 puntos de conexión.
- Vista breadboard detallada.
- Vista schematic alineada a la cuadrícula Fritzing de `0,1 in`.
- Vista icon.
- Mapa CSV de conectores.
- Paquete individual generado automáticamente.

## Alcance

Esta pieza está orientada a **documentación de cableado**. No incluye vista PCB,
huella para fabricación ni funciones de simulación.

## Estructura

- `component.json`: metadatos utilizados por los scripts.
- `source/`: archivos editables `.fzp` y `.svg`.
- `release/`: paquete `.fzpz` generado.
- `docs/CR1000X_PinMap.csv`: identificación de conectores.
- `docs/CR1000X_ElementMap.csv`: coordenadas de elementos de la vista breadboard.
- `previews/`: imágenes de referencia.
- `MANIFEST.md`: versión, module ID y SHA-256.

## Construcción

Desde la raíz del repositorio:

```powershell
python scripts\build_component.py cr1000x
```

Para construir y validar toda la biblioteca:

```powershell
python scripts\build_all.py
```

## Instalación

Abra:

```text
release/Campbell_Scientific_CR1000X_v1.1.0.fzpz
```

mediante **Archivo → Abrir** en Fritzing y guárdelo en **Mine / Mis piezas**.

## Precaución

Verifique visualmente los terminales y consulte la documentación oficial del
equipo antes de utilizar un diagrama como referencia de instalación.
