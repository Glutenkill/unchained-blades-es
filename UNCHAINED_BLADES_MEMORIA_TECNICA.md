# UNCHAINED BLADES (PSP, undub v1.0a) — MEMORIA TÉCNICA

## Origen
- 7z con ISO (368 MB) = undub de la versión inglesa (texto EN, voces JP). Traducción EN -> ES (España).
- ISO extraída con pycdlib (verificado). Herramientas heredadas de Elminage (zip): revisadas; PPSSPP, tex_dump, ppsspp_ctl, eboot_text son reutilizables en concepto; los contenedores Mps2/SCP NO aplican (verificado: este juego usa CPK).
- Emulador del usuario: F:\Retro Games\Psp\PPSSPPWindows64.exe (acceso concedido; sin device_bash no se puede lanzar desde aquí).

## Estructura (verificado)
- PSP_GAME/SYSDIR/EBOOT.BIN: 3.1 MB, cifrado (~PSP). Pendiente volcarlo descifrado (PPSSPP: volcado de EBOOT descifrado).
- USRDIR/data/hata/script/scrAll.cpk (125 MB): CPK, 5702 archivos: 794 .kbd (scripts "_EX", tutoriales, etc.), 171 .csbn (datos binarios sin texto, ball/circle/line/commu), 490 .tpk, 13 .gim, 2117 pbd/phd (voz).
- USRDIR/data/script/*.kbd (1548 sueltos): ~1 MB de scripts con texto inglés (S01_MAIN_EV.., SQUEST, TREASURE, MUGEN_TREASURE, MINING, ev35_3...).
- hata/war/warAll.cpk: 183 .gim + pbd/phd. etc/MI.cpk: 4 archivos (tpk, Media.gim; descompresión CRILAYLA falla en algún archivo, pendiente). togawa/all.cpk, gameover.cpk: tpk/tgse/gmo/tgp.
- hata/bndat/*.csbn (48): tablas con texto Shift-JIS (descripciones de objetos, habilidades, monstruos, misiones). NO está claro si el juego en inglés las usa: pendiente verificar (el texto inglés de objetos no aparece en ningún archivo en claro salvo mensajes en .kbd -> probablemente en EBOOT cifrado).
- Fuentes: font/logMD.ytfnt, logMI.ytfnt, TEST.PGF. Texto de scripts en UTF-8 (se ve U+3000 = e3 80 80): hay que comprobar si las fuentes tienen á é í ó ú ñ ¿ ¡.
- Imágenes con texto: .tpk / .gim (menús, título, batalla): pendiente análisis (tex_find/tex_dump).

## CPK (verificado)
- Tabla @UTF big-endian, TOC en TocOffset, datos en ContentOffset + FileOffset; compresión CRILAYLA. Extractor propio: ub_tools/cpk.py (extrae scrAll y warAll, 5702 y 199 archivos OK). Reempaquetado: pendiente (tamaños/offsets alineados a 0x800).

## Formato KBD (parcial)
- Little-endian, palabras u16. Texto: [34][hablante][0][L][texto\0 alineado a 2], L = palabras del texto con terminador; variante [4][L][texto]. Final de mensaje 0x21; ventana 0x38 [id msg][0x1f]...
- Saltos: relativos en palabras (destino = pos_palabra + 1 + valor con signo) — indicio estadístico fuerte (1931 aciertos frente a ~700 de azar), NO confirmado y falta tabla de opcodes.
- Consecuencia: si el texto crece hay que corregir saltos. Plan A (hipótesis): texto que cabe en el hueco original sin tocar tamaños; Plan B: reubicar el texto al final del archivo con un salto (requiere identificar opcode de salto incondicional, pendiente).
- Códigos a conservar: <g> <w> (colores), \n.

## Pendiente
Tabla de opcodes kbd; EBOOT descifrado y sus cadenas; fuente (acentos); csbn Shift-JIS en uso o no; reempaquetado CPK; texturas con texto.

---
# ACTUALIZACIÓN FINAL (29/12/2026) — lo aprendido en la fase de texturas y pruebas

## CPK
- Base de offsets: `min(ContentOffset,TocOffset)+FileOffset` (all.cpk base 2048). Con la fórmula antigua 763 ficheros salían como basura.
- `cpk.comp(data,chain)`: compresor CRILAYLA propio (offsets 13 bits, primeros 0x100 bytes en bruto). Va un poco peor que el de CRI.
- `cpkw.patch(path,repl)`: reemplaza por nombre; en sitio si cabe antes del siguiente offset, si no añade al final ("append").
- LÍMITE: la ISO debe quedar <400 MiB (SendUserFile). Si un CPK crece, iso.replace lo recoloca y la ISO sube a ~428 MB. Por eso todo debe caber en el hueco original (CSM_WORD_DIR: paleta reducida `allow=[0,7,12,15]`; BATTLELAY: chain=1500).

## Texturas GIM/TPK
- Bloques "MIG.00.1PSP": tipo 4 imagen, 5 paleta. Formatos: 5=I8, 4=I4, 3=RGBA8888. Orden 1 = swizzle 16x8; orden 0 = lineal con stride alineado a 16 bytes.
- Herramientas: `gimr.py` (render/sheet), `textool.py` (redraw, banner, styled, layered, mosaic_text, Pair, Multi), `texdb.py` (catálogo de traducciones de texturas), `lab.py` (hojas de contacto con índices).
- `redraw` detecta bandas de texto de toda la textura: NO sirve si la textura mezcla marcos con texto (caso "Sort by"); ahí se repinta a mano (ver `texdb.sortby`).
- Texturas traducidas: BATTLELAY, CURSOL, DI_DATE, DI_KEY, DI_CLEAR, DI_ICON (rest.), RESULT, *_MAP_INFO, BURST_OK, ACEFFECT, CSM_WORD_DIR (96 rangos), banners DIR_*, GAMEOVER, CAMPMENU, HD_SORT (+Ordenar), WAR_BUTT_RES, WAR_START, WAR_PUSH, títulos.

## EBOOT / fuente
- Acentos vía mapeo de fuente (`fontm.py`): á→@ é→# í→| ó→^ ú→` ñ→{ Á→+ É→} Í→[ Ó→] Ú→\ Ñ→; ¡→= ¿→*. Nunca escribir esos caracteres literales en el texto.
- El teclado de nombre del sistema (OSK de PSP) usa fuente normal: los acentos mapeados salen como símbolos ("Drag^n"). Texto 2829 sin tilde ("Emperador Dragon").
- Contadores: "***1 recibió ***2 golpe(s)" (concordancia con número variable).
- Nombres de personaje 3562–4545 dejados en inglés (aprobado).

## Pruebas en PPSSPP v2.0.2 (hechas)
- Título "Traducción: Glutenkill", Nueva/Cargar Partida, prólogo, diálogos con ¡¿ y acentos, tutorial, menú de combate OK.
- Entrada de teclas: mantener la tecla ~0.3 s (hold_key); pulsaciones instantáneas no se registran. Z=confirmar, X=cancelar, Espacio=Start, V=triángulo.

## PENDIENTE (con localización)
- Tutorial: imágenes en inglés (Attack/Skill/Guard/Escape, Master, sync, "Repeat/Auto-battle", "took 1 Hit/Damage") están en `scrAll`: EVE_BG150,151,152,158,159,160,174,175 (textura #2, 128x128) y probablemente más EVE_BG*. Parcial en `tx/ocr_hits_parcial.txt`.
- Menú de Opciones `HD_OPTION.tpk` (scrAll) en inglés: Battle Flow, Cursor, Battle Message, Auto-Continue…
- Títulos de capítulo: probablemente vídeos `movie/Ctitle0-7.pmf`.
- Sin probar en emulador: menú campamento, banners, Game Over, rangos de carisma, hueco tras "Sí".
- Búsqueda OCR: `ocrhit.py` (tesseract, patrón regex, escribe /tmp/hits.txt); terminar el escaneo (780 ficheros, quedó incompleto).

---
# ACTUALIZACIÓN FINAL 2 (29/12/2026, 01:50)
## Añadido tras el primer cierre
- **HD_OPTION.tpk** (scrAll.cpk): menú Opciones traducido (`texdb.options`). El icono ⊗ de "Continuar" se conserva restaurando columnas 0:35 de la primera fila.
- **TOWN.tpk** (loose, hata/director): botones de tienda/ciudad (`texdb.town`), redraw con `colr=(4,112), maxsz=11`. Los botones azules (seleccionado) quedan con menos contraste que el original; los nombres de tiendas siguen en inglés (nombres propios).
- **COMBOHIT / COMBODAMAGE** (all.cpk): "Golpe" / "DAÑO" (`texdb.combo`); DAÑO pierde la franja roja de fondo.
- **HD_SORT**: "Sort by" → "Ordenar" repintado a mano (`texdb.sortby`); DI_ICON: "left" → "rest.".
- **Tutorial (scrAll EVE_BG*)**: mosaico 4x2 de texturas 128x128 (tiles 0-7). `texdb.mosedit(tp,tiles,cols,tw,th,edits)` inpinta el texto viejo y dibuja el nuevo; edits = (caja, texto, color, umbral, alineación). Hechos: 150-152 (`evebg`), 174-175 (`evebg2`), 158-160, 168, 171, 172, 173, 184, 188, 202, 203, 216 (`evebg3`, dict `EVE`). Regla del usuario: rótulos que saldrían <8 px se dejan en inglés (mosedit los omite): "Item" en varios menús.
- `build.py` parchea scrAll.cpk con `cpkw.patch(texdb.scr())`; cabe en sitio (ISO 371,605,504 bytes).
## Pendiente real
- EVE_BG179/181/182 (pantalla Orden: "No follower", "Capacity"): mosedit no aplicó cambios (tiles no en 128x128 en esa disposición; revisar `tp.info`).
- EVE_BG155, 112/118/145 (212: japonés), resto de EVE_BG sin revisar; "Master" en CSM_WORD_DIR (144,163,189,40,88); títulos de capítulo (probables PMF); "Won".
- Sin probar en emulador: Opciones, tiendas, combos, tutorial nuevo, campamento, banners, Game Over, carisma.
- Sin ejecutar: PPSSPP no recibe ISOs sin enviarlas antes (commit exige file_uuid de SendUserFile; >25 MB solo por uuid).

## ACTUALIZACIÓN FINAL 3
- **Victoria**: `hata/war/WAR_START.tpk`, tiles 12–14 (I4, 80×64 y 64×64) con `T.layered(T.Multi(tp,[12,13,14]),0,'Victoria',...)`.
- **Golpe / DAÑO** (`COMBOHIT.tpk`, `COMBODAMAGE.tpk`): «Golpe» `maxw=40`; «DAÑO» `maxw=50` desplazado 30 columnas a la derecha (x 71–116) para separarlo de las cifras. Se pierde la estela roja de DAMAGE.
- **Frases de seguidores** (`eb/n16.txt` líneas 143–144, índices 3172–3173) acortadas para que el nombre pase a la 2.ª línea.
- **Padding de texturas no alineadas**: `gimr.unswz` y `textool.Tpk.put` rellenan ancho a múltiplo de 16 bytes y alto a múltiplo de 8 y recortan. Antes las texturas no alineadas fallaban en silencio y los escaneos las saltaban.
- **Repeat / Auto-battle (combate real)**: NO localizado. No está en el EBOOT, ni en los CPK extraídos (ASCII/UTF-16), ni por OCR ni por *template matching* (gris, máscara blanca) contra todas las texturas. Sigue en inglés. Vía posible: volcar texturas desde PPSSPP (Settings > Tools > Developer > Save new textures) y buscar la imagen.
- **EVE_BG179/181/182**: ediciones desactivadas (no se aplicaban); sin investigar.
