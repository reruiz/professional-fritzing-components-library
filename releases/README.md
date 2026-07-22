# Versiones instalables

Esta carpeta contiene exclusivamente resultados generados por los scripts.
No edite manualmente estos archivos.

## Biblioteca completa

```text
Biblioteca_Profesional_Fritzing_v1.1.0.fzbz
```

Incluye:

- El almacén **Biblioteca Profesional**.
- El ícono personalizado de la biblioteca.
- Campbell Scientific CR1000X `1.1.0`.

## Piezas individuales

La carpeta `individual-parts/` contiene cada pieza `.fzpz` para instalación
independiente.

## Integridad

`SHA256SUMS.txt` contiene los hashes SHA-256 de las piezas individuales y de la
biblioteca completa.

Para regenerar todo:

```powershell
python scripts\build_all.py
```
