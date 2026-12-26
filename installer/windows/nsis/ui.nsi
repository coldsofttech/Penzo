; NSIS installer for the desktop app (penzo-desktop). Windows only; see common.nsh for the options.
;
;   makensis /DAPP_NAME="Penzo" /DAPP_VERSION=0.1.0 /DSOURCE_DIR=..\..\build\installer\penzo-desktop \
;            /DOUT_FILE=..\..\dist\penzo-0.1.0.setup.exe installer\nsis\ui.nsi
; scripts/build_installer.py does this from the project's own metadata.

; Stable id of this product: keep it for the life of the project, so a newer setup replaces an
; older install. Generate a new one for your project (python -c "import uuid; print(uuid.uuid4())").
!define GUID "{42B2BABD-1CBB-442D-BAB7-FC8508F66712}"
!define MAIN_EXE "penzo-desktop.exe"
!define INSTALL_SUBDIR "UI"
!define HAS_DESKTOP

!include "common.nsh"
