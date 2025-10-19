🔹 الخطوة 1: اقفل Docker Desktop بالكامل

اضغط كليك يمين على أيقونة Docker في الـ taskbar → اختار Quit Docker Desktop.


wsl --shutdown

wsl --unregister docker-desktop
wsl --unregister docker-desktop-data

Remove-Item -Recurse -Force "$env:LOCALAPPDATA\Docker"


Remove-Item -Recurse -Force "$env:APPDATA\Docker"
Remove-Item -Recurse -Force "$env:APPDATA\Docker Desktop"
🔹 الخطوة 6: شغّل Docker Desktop من جديد

Remove-Item -Recurse -Force "$env:LOCALAPPDATA\Docker"

Remove-Item -Recurse -Force "$env:APPDATA\Docker"
Remove-Item -Recurse -Force "$env:APPDATA\Docker Desktop"
Get-ChildItem "$env:LOCALAPPDATA" | Where-Object { $_.Name -like "*Docker*" }
Remove-Item -Recurse -Force "$env:LOCALAPPDATA\docker-secrets-engine"



# ACCOUNT_SIGNUP_FIELDS = ['email*', 'username*', 'password1*', 'password2*']
# ACCOUNT_EMAIL_VERIFICATION = "optional"
# ACCOUNT_DEFAULT_HTTP_PROTOCOL = 'https'  # أو 'http' حسب استخدامك للـ SSL