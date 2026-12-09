; Installer fuer Transkriptor (W01 V2) – NSIS 3, Benutzerinstallation ohne Adminrechte
; Aufruf (siehe build_windows.sh):
;   makensis -INPUTCHARSET UTF8 -DSTAGE=... -DOUTFILE=... -DICON=... -DLICENSE=... -DAPPVER=2.0.0 transkriptor.nsi

Unicode true
!include "MUI2.nsh"
!include "FileFunc.nsh"

!define APPNAME "Transkriptor (W01 V2)"
!define PUBLISHER "dddddeerfs"
!define UNINSTKEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\Transkriptor-W01-V2"

Name "${APPNAME}"
OutFile "${OUTFILE}"
InstallDir "$LOCALAPPDATA\Programs\${APPNAME}"
InstallDirRegKey HKCU "${UNINSTKEY}" "InstallLocation"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 64
BrandingText "${APPNAME} ${APPVER}"
ShowInstDetails nevershow
ShowUninstDetails nevershow

!define MUI_ICON "${ICON}"
!define MUI_UNICON "${ICON}"
!define MUI_ABORTWARNING
!define MUI_FINISHPAGE_RUN "$INSTDIR\Transkriptor.exe"

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_LICENSE "${LICENSE}"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "German"

VIProductVersion "${APPVER}.0"
VIAddVersionKey /LANG=${LANG_GERMAN} "ProductName" "${APPNAME}"
VIAddVersionKey /LANG=${LANG_GERMAN} "FileDescription" "${APPNAME} – Setup"
VIAddVersionKey /LANG=${LANG_GERMAN} "FileVersion" "${APPVER}"
VIAddVersionKey /LANG=${LANG_GERMAN} "ProductVersion" "${APPVER}"
VIAddVersionKey /LANG=${LANG_GERMAN} "CompanyName" "${PUBLISHER}"
VIAddVersionKey /LANG=${LANG_GERMAN} "LegalCopyright" "(c) 2026 ${PUBLISHER}, MIT License"

Section "Programm" SecMain
  SectionIn RO
  SetOutPath "$INSTDIR"
  ; Bei einer Aktualisierung alte Programmdateien entfernen (Einstellungen und Modelle bleiben)
  RMDir /r "$INSTDIR\python"
  RMDir /r "$INSTDIR\app"
  RMDir /r "$INSTDIR\models"
  File /r "${STAGE}\*.*"
  WriteUninstaller "$INSTDIR\Deinstallieren.exe"

  CreateShortCut "$SMPROGRAMS\${APPNAME}.lnk" "$INSTDIR\Transkriptor.exe" "" "$INSTDIR\Transkriptor.exe" 0
  CreateShortCut "$DESKTOP\${APPNAME}.lnk" "$INSTDIR\Transkriptor.exe" "" "$INSTDIR\Transkriptor.exe" 0

  ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
  WriteRegStr HKCU "${UNINSTKEY}" "DisplayName" "${APPNAME}"
  WriteRegStr HKCU "${UNINSTKEY}" "DisplayVersion" "${APPVER}"
  WriteRegStr HKCU "${UNINSTKEY}" "Publisher" "${PUBLISHER}"
  WriteRegStr HKCU "${UNINSTKEY}" "URLInfoAbout" "https://github.com/${PUBLISHER}/Transkriptor"
  WriteRegStr HKCU "${UNINSTKEY}" "DisplayIcon" "$INSTDIR\Transkriptor.exe"
  WriteRegStr HKCU "${UNINSTKEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINSTKEY}" "UninstallString" '"$INSTDIR\Deinstallieren.exe"'
  WriteRegStr HKCU "${UNINSTKEY}" "QuietUninstallString" '"$INSTDIR\Deinstallieren.exe" /S'
  WriteRegDWORD HKCU "${UNINSTKEY}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINSTKEY}" "NoRepair" 1
  WriteRegDWORD HKCU "${UNINSTKEY}" "EstimatedSize" $0
SectionEnd

Section "Uninstall"
  Delete "$SMPROGRAMS\${APPNAME}.lnk"
  Delete "$DESKTOP\${APPNAME}.lnk"
  ; Nur eigene Dateien entfernen – nie den ganzen Zielordner rekursiv loeschen
  RMDir /r "$INSTDIR\python"
  RMDir /r "$INSTDIR\app"
  RMDir /r "$INSTDIR\models"
  Delete "$INSTDIR\Transkriptor.exe"
  Delete "$INSTDIR\LICENSE.txt"
  Delete "$INSTDIR\THIRD_PARTY_NOTICES.txt"
  Delete "$INSTDIR\LIESMICH.txt"
  Delete "$INSTDIR\Deinstallieren.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${UNINSTKEY}"

  MessageBox MB_YESNO|MB_ICONQUESTION "Sollen auch die heruntergeladenen Modelle, das GPU-Paket und die Einstellungen gelöscht werden?$\r$\n$\r$\n$LOCALAPPDATA\${APPNAME}$\r$\n$APPDATA\${APPNAME}" /SD IDNO IDNO keep_data
    RMDir /r "$LOCALAPPDATA\${APPNAME}"
    RMDir /r "$APPDATA\${APPNAME}"
  keep_data:
SectionEnd
