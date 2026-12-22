; Installer fuer Transkriptor – NSIS 3, Benutzerinstallation ohne Adminrechte
; Aufruf (siehe build_windows.sh):
;   makensis -INPUTCHARSET UTF8 -DSTAGE=... -DOUTFILE=... -DICON=... -DLICENSE=... -DAPPVER=3.0.0 ... transkriptor.nsi
; Mit -DMULTILANG richtet sich das Setup nach der Windows-Sprache (sonst Englisch), ohne ist es deutsch.

Unicode true
!include "MUI2.nsh"
!include "FileFunc.nsh"
!include "LogicLib.nsh"

!define UNINSTROOT "Software\Microsoft\Windows\CurrentVersion\Uninstall"
!define UNINSTKEY "${UNINSTROOT}\${UNINSTNAME}"
!define RUNKEY "Software\Microsoft\Windows\CurrentVersion\Run"

Name "${APPNAME}"
OutFile "${OUTFILE}"
InstallDir "$LOCALAPPDATA\Programs\${FOLDER}"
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
!ifdef MULTILANG
  !insertmacro MUI_LANGUAGE "English"          ; die erste Sprache gilt, wenn keine passt
!endif
!insertmacro MUI_LANGUAGE "German"
!ifdef MULTILANG
  !insertmacro MUI_LANGUAGE "French"
  !insertmacro MUI_LANGUAGE "Spanish"
  !insertmacro MUI_LANGUAGE "Portuguese"
  !insertmacro MUI_LANGUAGE "Russian"
  !insertmacro MUI_LANGUAGE "SimpChinese"
  !insertmacro MUI_LANGUAGE "Arabic"
  !insertmacro MUI_LANGUAGE "Hindi"
!endif

LangString StillRunning ${LANG_GERMAN} "Transkriptor läuft noch. Bitte über Datei → Beenden schließen und dann auf „Wiederholen“ klicken."
LangString DeleteData ${LANG_GERMAN} "Sollen auch die heruntergeladenen Modelle, das GPU-Paket und die Einstellungen gelöscht werden?"
!ifdef MULTILANG
  LangString StillRunning ${LANG_ENGLISH} "Transkriptor is still running. Please close it with File → Exit and then click “Retry”."
  LangString DeleteData ${LANG_ENGLISH} "Also delete the downloaded models, the GPU package and the settings?"
  LangString StillRunning ${LANG_FRENCH} "Transkriptor est encore ouvert. Fermez-le avec Fichier → Quitter, puis cliquez sur « Réessayer »."
  LangString DeleteData ${LANG_FRENCH} "Supprimer aussi les modèles téléchargés, le paquet GPU et les paramètres ?"
  LangString StillRunning ${LANG_SPANISH} "Transkriptor sigue abierto. Ciérrelo con Archivo → Salir y haga clic en «Reintentar»."
  LangString DeleteData ${LANG_SPANISH} "¿Eliminar también los modelos descargados, el paquete de GPU y los ajustes?"
  LangString StillRunning ${LANG_PORTUGUESE} "O Transkriptor ainda está aberto. Feche-o em Ficheiro → Sair e clique em «Repetir»."
  LangString DeleteData ${LANG_PORTUGUESE} "Eliminar também os modelos transferidos, o pacote de GPU e as definições?"
  LangString StillRunning ${LANG_RUSSIAN} "Transkriptor ещё запущен. Закройте его через меню «Файл → Выход» и нажмите «Повтор»."
  LangString DeleteData ${LANG_RUSSIAN} "Удалить также скачанные модели, пакет для GPU и настройки?"
  LangString StillRunning ${LANG_SIMPCHINESE} "Transkriptor 仍在运行。请通过“文件 → 退出”关闭它，然后点击“重试”。"
  LangString DeleteData ${LANG_SIMPCHINESE} "是否同时删除已下载的模型、GPU 组件包和设置？"
  LangString StillRunning ${LANG_ARABIC} "لا يزال Transkriptor قيد التشغيل. أغلقه من ملف ← إنهاء ثم انقر على «إعادة المحاولة»."
  LangString DeleteData ${LANG_ARABIC} "هل تريد أيضًا حذف النماذج المنزَّلة وحزمة معالج الرسومات والإعدادات؟"
  LangString StillRunning ${LANG_HINDI} "Transkriptor अभी चल रहा है। कृपया इसे फ़ाइल → बाहर निकलें से बंद करें और फिर “पुनः प्रयास करें” पर क्लिक करें।"
  LangString DeleteData ${LANG_HINDI} "क्या डाउनलोड किए गए मॉडल, GPU पैकेज और सेटिंग्स भी हटाई जाएँ?"
!endif

!ifdef MULTILANG
  !define MAINLANG ${LANG_ENGLISH}
!else
  !define MAINLANG ${LANG_GERMAN}
!endif
VIProductVersion "${APPVER}.0"
VIAddVersionKey /LANG=${MAINLANG} "ProductName" "${APPNAME}"
VIAddVersionKey /LANG=${MAINLANG} "FileDescription" "${APPNAME} – Setup"
VIAddVersionKey /LANG=${MAINLANG} "FileVersion" "${APPVER}"
VIAddVersionKey /LANG=${MAINLANG} "ProductVersion" "${APPVER}"
VIAddVersionKey /LANG=${MAINLANG} "CompanyName" "${PUBLISHER}"
VIAddVersionKey /LANG=${MAINLANG} "LegalCopyright" "(c) 2026 ${PUBLISHER}, MIT License"

; Laeuft das Programm noch (auch im Infobereich), sind seine Dateien gesperrt
!macro WaitUntilClosed EXE
  ${Do}
    ${IfNot} ${FileExists} "${EXE}"
      ${ExitDo}
    ${EndIf}
    ClearErrors
    FileOpen $1 "${EXE}" a
    ${IfNot} ${Errors}
      FileClose $1
      ${ExitDo}
    ${EndIf}
    MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "$(StillRunning)" /SD IDCANCEL IDRETRY +2
    Abort
  ${Loop}
!macroend

Section "Transkriptor" SecMain
  SectionIn RO
  !insertmacro WaitUntilClosed "$INSTDIR\Transkriptor.exe"

  ; Version 2 ersetzen: Programm entfernen, Einstellungen und Modelle uebernimmt das Programm beim ersten Start
  ReadRegStr $0 HKCU "${UNINSTROOT}\Transkriptor-W01-V2" "InstallLocation"
  ${If} $0 != ""
  ${AndIf} $0 != $INSTDIR
  ${AndIf} ${FileExists} "$0\Deinstallieren.exe"
    !insertmacro WaitUntilClosed "$0\Transkriptor.exe"
    ExecWait '"$0\Deinstallieren.exe" /S _?=$0'
    Delete "$0\Deinstallieren.exe"
    RMDir "$0"
  ${EndIf}

  SetOutPath "$INSTDIR"
  ; Bei einer Aktualisierung alte Programmdateien entfernen (Einstellungen und Modelle bleiben)
  RMDir /r "$INSTDIR\python"
  RMDir /r "$INSTDIR\app"
  RMDir /r "$INSTDIR\models"
  RMDir /r "$INSTDIR\licenses"
  File /r "${STAGE}\*.*"
  WriteUninstaller "$INSTDIR\${UNINSTEXE}"

  CreateShortCut "$SMPROGRAMS\${APPNAME}.lnk" "$INSTDIR\Transkriptor.exe" "" "$INSTDIR\Transkriptor.exe" 0
  CreateShortCut "$DESKTOP\${APPNAME}.lnk" "$INSTDIR\Transkriptor.exe" "" "$INSTDIR\Transkriptor.exe" 0

  ${GetSize} "$INSTDIR" "/S=0K" $0 $1 $2
  WriteRegStr HKCU "${UNINSTKEY}" "DisplayName" "${APPNAME}"
  WriteRegStr HKCU "${UNINSTKEY}" "DisplayVersion" "${APPVER}"
  WriteRegStr HKCU "${UNINSTKEY}" "Publisher" "${PUBLISHER}"
  WriteRegStr HKCU "${UNINSTKEY}" "URLInfoAbout" "${SOURCEURL}"
  WriteRegStr HKCU "${UNINSTKEY}" "DisplayIcon" "$INSTDIR\Transkriptor.exe"
  WriteRegStr HKCU "${UNINSTKEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${UNINSTKEY}" "UninstallString" '"$INSTDIR\${UNINSTEXE}"'
  WriteRegStr HKCU "${UNINSTKEY}" "QuietUninstallString" '"$INSTDIR\${UNINSTEXE}" /S'
  WriteRegDWORD HKCU "${UNINSTKEY}" "NoModify" 1
  WriteRegDWORD HKCU "${UNINSTKEY}" "NoRepair" 1
  WriteRegDWORD HKCU "${UNINSTKEY}" "EstimatedSize" $0
SectionEnd

Section "Uninstall"
  !insertmacro WaitUntilClosed "$INSTDIR\Transkriptor.exe"
  DeleteRegValue HKCU "${RUNKEY}" "${DATADIR}"
  Delete "$SMPROGRAMS\${APPNAME}.lnk"
  Delete "$DESKTOP\${APPNAME}.lnk"
  ; Nur eigene Dateien entfernen – nie den ganzen Zielordner rekursiv loeschen
  RMDir /r "$INSTDIR\python"
  RMDir /r "$INSTDIR\app"
  RMDir /r "$INSTDIR\models"
  RMDir /r "$INSTDIR\licenses"
  Delete "$INSTDIR\Transkriptor.exe"
  Delete "$INSTDIR\LICENSE.txt"
  Delete "$INSTDIR\THIRD_PARTY_NOTICES.txt"
  Delete "$INSTDIR\README.txt"
  Delete "$INSTDIR\LIESMICH.txt"
  Delete "$INSTDIR\${UNINSTEXE}"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${UNINSTKEY}"

  MessageBox MB_YESNO|MB_ICONQUESTION "$(DeleteData)$\r$\n$\r$\n$LOCALAPPDATA\${DATADIR}$\r$\n$APPDATA\${DATADIR}" /SD IDNO IDNO keep_data
    RMDir /r "$LOCALAPPDATA\${DATADIR}"
    RMDir /r "$APPDATA\${DATADIR}"
  keep_data:
SectionEnd
