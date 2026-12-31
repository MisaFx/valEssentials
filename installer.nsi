Unicode true
!include MUI2.nsh
!define MUI_ICON "src/app.ico"
Name "valEssentials"
OutFile "dist/valEssentials-Setup.exe"
RequestExecutionLevel user
InstallDir "$LOCALAPPDATA\Programs\valEssentials"
SetCompressor /SOLID lzma
!define UN "Software\Microsoft\Windows\CurrentVersion\Uninstall\valEssentials"
!define MUI_FINISHPAGE_RUN
!define MUI_FINISHPAGE_RUN_FUNCTION Launch
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
Function Launch
  Exec '"$INSTDIR\python\pythonw.exe" "$INSTDIR\valessentials.py"'
FunctionEnd
Section
  IfSilent 0 +2
  Sleep 4000
  SetOutPath "$INSTDIR"
  File /r "build/app/*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\valEssentials.lnk" "$INSTDIR\python\pythonw.exe" '"$INSTDIR\valessentials.py"' "$INSTDIR\app.ico"
  CreateShortcut "$SMPROGRAMS\valEssentials.lnk" "$INSTDIR\python\pythonw.exe" '"$INSTDIR\valessentials.py"' "$INSTDIR\app.ico"
  WriteRegStr HKCU "${UN}" "DisplayName" "valEssentials"
  WriteRegStr HKCU "${UN}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
  IfSilent 0 +2
  Call Launch
SectionEnd
Section "Uninstall"
  Delete "$DESKTOP\valEssentials.lnk"
  Delete "$SMPROGRAMS\valEssentials.lnk"
  RMDir /r "$INSTDIR\python"
  Delete "$INSTDIR\valessentials.py"
  RMDir /r "$INSTDIR\core"
  RMDir /r "$INSTDIR\web"
  Delete "$INSTDIR\config.json"
  Delete "$INSTDIR\app.ico"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${UN}"
SectionEnd
