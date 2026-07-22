# Integración del TEROS 11

## Archivo listo para importar

Importe en Fritzing el archivo:

`release/METER_Group_TEROS_11_v1.0.0.fzpz`

## Integración en la biblioteca maestra

Copie la carpeta `teros11` en la ruta de sensores de su proyecto y agregue al arreglo `components` de `library.json` o `component.json` principal:

```json
{
  "id": "teros11",
  "path": "components/sensors/meter-group/teros11",
  "enabled": true
}
```

Ajuste solamente la ruta si su repositorio utiliza otra estructura.
