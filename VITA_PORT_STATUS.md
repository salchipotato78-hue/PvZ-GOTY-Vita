# PS Vita port: estado

Hecho (sin compilar aún):
- LiveArea: sce_sys/icon0.png, sce_sys/pic0.png, sce_sys/livearea/contents/{bg0.png,startup.png,template.xml}.
- Bubble: "Plants vs Zombies" (TITLE en param.sfo), TITLE_ID PVZG00001 (formato 4 letras + 5 dígitos; PVZGOTY01 hacía fallar la instalación).
- Capa de ventana y entrada Vita: platform/vita/Window.cpp e Input.cpp (vitaGL, sceCtrl, sceTouch).
- Ramas __vita__ en GLPlatform.h, GLInterface.cpp y SexyAppBase.h.
- CMake: rama VITA (fuentes, enlaces, vita_create_self, vita_create_vpk), SDL3 excluido en Vita.
- Workflow vita.yml (solo workflow_dispatch) con contenedor VitaSDK.

Pendiente (bloqueantes):
1. Audio: SexyAppFramework/sound usa SDL3_mixer; falta backend sceAudioOut (o un stub para el primer build).
2. SDL3 en main.cpp, SexyApp y LawnApp: sustituir lo que dependa de SDL por la capa Vita.
3. libopenmpt (música .mo3) para ARM Cortex-A9: probar coste de CPU; alternativa: desactivar música en el primer build.
4. Recursos: main.pak y properties/ van en ux0:data/PvZ/ (no se empaquetan en el VPK; ya no se usa la carpeta de la app).
5. Rendimiento 60 fps: la lógica original corre a 100 Hz; perfilar en hardware, reducir resolución de capa, LOW_MEMORY.

Fix instalación (error 0x8010113D):
- Los PNG del LiveArea (icon0, pic0, bg0, startup) son PNG de 8 bits indexados, 256 colores y SIN transparencia (sin tRNS). Tamaños de referencia (verificados con un VPK de Sonic 1 que instala): icon0 128x128, pic0 960x544, bg0 840x500, startup 280x158. scripts/check-livearea.py valida estos tamaños y CMake falla si no cumple.
- template.xml debe usar el esquema que instala (igual que el VPK de Sonic): <livearea style="a1" format-ver="01.00" content-rev="1">, <livearea-background> y <gate><startup-image>. El título viene de param.sfo; no usar <livearea-title> ni <livearea-startup>, que no son del esquema y hacían que el instalador rechazara el paquete con 0x8010113D.
- CONTENT_ID de param.sfo: vita_create_vpk lo deja vacío. scripts/vita-fix-contentid.py lo rellena (UP0001-PVZG00001_00-PVZPORTABLE00000 (36 caracteres; con 35 el instalador falla)). Lo ejecuta el paso "Fix CONTENT_ID in VPK" de vita.yml, después de compilar (no dentro de CMake: el VPK aún no existe durante el build). Comprobar en hardware.

Depuración en hardware (pantalla en negro tras la intro):
- En Vita no hay consola ni se ven los mensajes de error (SDL_ShowSimpleMessageBox sólo hacía printf). Ahora todo lo que SDL/Sexy registra y los mensajes de error se añaden a ux0:data/PvZ/pvz-log.txt; abrir ese fichero con VitaShell para ver la causa.
- Causa típica del negro: falta main.pak o properties/ en ux0:data/PvZ/, o un XML no se lee. El log lo dirá.
- Estado: sin probar en hardware.

