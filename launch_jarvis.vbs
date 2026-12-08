' Launch JARVIS hidden (no console window).
' Uses the folder this script lives in, so the project can be moved freely.
Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")

root = fso.GetParentFolderName(WScript.ScriptFullName)
shell.CurrentDirectory = root

venvPython = root & "\.venv\Scripts\pythonw.exe"
If fso.FileExists(venvPython) Then
    py = venvPython
Else
    py = "C:\Espressif\tools\python\python.exe"
End If

shell.Run """" & py & """ """ & root & "\main.py""", 0, False
