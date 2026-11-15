# PortProton (Linux)

El juego es antiguo y usa Direct3D 9. Con **DXVK** (el traductor por defecto) la
pantalla queda **negra**. La solución es forzar **WineD3D**, que es lo que hace
la configuración incluida en este repo.

---

## Configuración probada

| Ajuste | Valor |
|---|---|
| Wine/Proton | `PROTON_LG` (probado con `PROTON_LG_10-28`) |
| Prefix | `DEFAULT` (o uno dedicado) |
| Overrides de DLL | `WINEDLLOVERRIDES="d3d9=b,dxgi=b"` |

`b` significa "builtin": usar la implementación de Wine en vez de la DLL nativa
o DXVK.

---

## Paso a paso

1. Abrí PortProton y agregá el ejecutable:
   `"/ruta/a/Rance 3/Rance03.exe"`.

2. En los ajustes del juego elegí:
   - **Wine/Proton:** `PROTON_LG`
   - **Prefix:** `DEFAULT`

3. Copiá la configuración incluida junto al ejecutable:

   ```bash
   cp portproton/Rance03.exe.ppdb "/ruta/a/Rance 3/Rance03.exe.ppdb"
   ```

   El archivo contiene:

   ```bash
   export PW_WINE_USE="PROTON_LG"
   export PW_PREFIX_NAME="DEFAULT"
   export WINEDLLOVERRIDES="d3d9=b,dxgi=b"
   ```

4. Lanzá el juego **desde PortProton**:

   ```bash
   flatpak run --command=portproton ru.linux_gaming.PortProton \
     --launch "/ruta/a/Rance 3/Rance03.exe"
   ```

   O desde la interfaz de PortProton.

---

## Alternativa: variables de entorno

Si preferís no usar el `.ppdb`:

```bash
WINEDLLOVERRIDES="d3d9=b,dxgi=b" wine Rance03.exe
```

Esto funciona también con el Wine del sistema, pero **PortProton está probado** y
es la opción recomendada.

---

## Si sigue en negro

1. Verificá que el prefix no tenga DXVK instalado a la fuerza:
   en PortProton, desactivá las opciones de DXVK/DXVK-HDR para este juego.
2. Confirmá que la variable se aplicó; en el log de PortProton debe aparecer
   `WINEDLLOVERRIDES=...;d3d9=b,dxgi=b`.
3. Probá con `PW_WINE_USE="GE-PROTON10-34"` si `PROTON_LG` te da problemas.
4. Borrá la caché de DXVK del prefix (`drive_c/users/<usuario>/AppData/Local/dxvk`)
   y volvé a lanzar.

---

## Sonido y voces

No requiere configuración especial. Las voces siguen en japonés (no se modificó
ningún audio).

---

## Rendimiento

- El juego es de 2015 y corre con requisitos muy bajos.
- Si tenés tirones, activá `PW_USE_GAMEMODE=1` y desactivá la limitación de FPS.
- Con WineD3D el uso de GPU es mayor que con DXVK, pero es la única opción estable
  para este título.
