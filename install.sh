#!/bin/bash
# Installe « tuto » : vidéos tutorielles de pâtisserie 100 % locales (sans crédits).
# Prérequis : la voix off locale (branche voixoff de ce dépôt, bash install.sh), ffmpeg, uv, un Chromium.
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"; D=/opt/tuto
mkdir -p $D/fonts && cp "$SRC"/tuto.py "$SRC"/illus.py "$SRC"/style.css $D/; [ -f "$SRC"/logo.png ] && cp "$SRC"/logo.png $D/
[ -d $D/.venv ] || uv venv -q --python 3.12 $D/.venv
VIRTUAL_ENV=$D/.venv uv pip install -q playwright kokoro-onnx soundfile numpy pillow
G=https://raw.githubusercontent.com/google/fonts/main/ofl
for f in Poppins-Regular Poppins-SemiBold Poppins-Bold; do [ -s $D/fonts/$f.ttf ] || curl -sSfL -o $D/fonts/$f.ttf $G/poppins/$f.ttf; done
[ -s $D/fonts/Pacifico.ttf ] || curl -sSfL -o $D/fonts/Pacifico.ttf $G/pacifico/Pacifico-Regular.ttf
C=$(ls /opt/pw-browsers/chromium-*/chrome-linux64/chrome 2>/dev/null | head -1)
[ -n "$C" ] || { $D/.venv/bin/playwright install chromium && C=$(ls ~/.cache/ms-playwright/chromium-*/chrome-linux64/chrome | head -1); }
printf '#!/bin/bash\nTUTO_CHROME=%s exec %s/.venv/bin/python %s/tuto.py "$@"\n' "$C" $D $D > /usr/local/bin/tuto; chmod +x /usr/local/bin/tuto
echo "tuto prêt"
