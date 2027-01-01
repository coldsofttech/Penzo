; The window needs the WebView2 runtime. Setup installs it when it is missing, with Microsoft's
; Evergreen Bootstrapper (WEBVIEW2_SETUP), which downloads the runtime itself.

; The same keys penzo.diagnostics reads.
!define WEBVIEW2_KEY "Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}"
!define WEBVIEW2_URL "https://developer.microsoft.com/microsoft-edge/webview2/"

; Sets $0 to the installed version, or to "" when there is none.
!macro _ReadWebView2 ROOT KEY
  ${If} $0 == ""
  ${OrIf} $0 == "0.0.0.0"
    ClearErrors
    ReadRegStr $0 ${ROOT} "${KEY}" "pv"
  ${EndIf}
!macroend

Function FindWebView2
  StrCpy $0 ""
  !insertmacro _ReadWebView2 HKLM "SOFTWARE\WOW6432Node\${WEBVIEW2_KEY}"
  !insertmacro _ReadWebView2 HKLM "SOFTWARE\${WEBVIEW2_KEY}"
  !insertmacro _ReadWebView2 HKCU "Software\${WEBVIEW2_KEY}"
  ${If} $0 == "0.0.0.0"
    StrCpy $0 ""
  ${EndIf}
  ClearErrors
FunctionEnd

; A failure does not stop setup: the user is told where to get the runtime.
Function InstallWebView2
  Call FindWebView2
  ${If} $0 != ""
    Return
  ${EndIf}
  DetailPrint "Installing the Microsoft Edge WebView2 runtime..."
  InitPluginsDir
  File "/oname=$PLUGINSDIR\MicrosoftEdgeWebview2Setup.exe" "${WEBVIEW2_SETUP}"
  ExecWait '"$PLUGINSDIR\MicrosoftEdgeWebview2Setup.exe" /silent /install'
  ; The registry, not the exit code, says whether the runtime is there now.
  Call FindWebView2
  ${If} $0 == ""
    DetailPrint "The WebView2 runtime could not be installed."
    MessageBox MB_OK|MB_ICONEXCLAMATION \
      "${APP_NAME} needs the Microsoft Edge WebView2 runtime, which setup could not install.$\r$\n$\r$\nCheck your internet connection, then get it from:$\r$\n${WEBVIEW2_URL}" \
      /SD IDOK
  ${EndIf}
FunctionEnd
