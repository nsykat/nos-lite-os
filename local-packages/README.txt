Place offline packages here before running build-windows.ps1 or build.sh to bake them directly into the NOS ISO:

1. Google Antigravity Linux x64 archive:
   Download Antigravity.tar.gz (Linux x64) from https://antigravity.google/download
   and drop it into this folder (d:\andoraid\OS\local-packages\Antigravity.tar.gz).
   The ISO builder will extract it straight into /opt/antigravity automatically!

2. Custom .deb packages:
   Any *.deb placed in this folder will be installed automatically during ISO build.
