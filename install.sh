#!/bin/bash
# Installe la voix off locale illimitée : voixoff (voix seule), voixoff-duo (dialogue homme/femme), voixoff-qa.
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"; D=/opt/voixoff
mkdir -p $D/models $D/piper
command -v espeak-ng >/dev/null || (apt-get update -q && apt-get install -y -q espeak-ng)
[ -d $D/.venv ] || uv venv -q --python 3.12 $D/.venv
$D/.venv/bin/python -c "import kokoro_onnx, piper, faster_whisper" 2>/dev/null || \
  VIRTUAL_ENV=$D/.venv uv pip install -q kokoro-onnx soundfile piper-tts faster-whisper
K=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s $D/models/$f ] || curl -sSfL -o $D/models/$f $K/$f; done
P=https://huggingface.co/rhasspy/piper-voices/resolve/main/fr/fr_FR/tom/medium/fr_FR-tom-medium
for e in onnx onnx.json; do [ -s $D/piper/fr_FR-tom-medium.$e ] || curl -sSfL -o $D/piper/fr_FR-tom-medium.$e $P.$e \
  || echo "voix d'homme non téléchargée (huggingface.co bloqué ?)"; done
cp "$SRC"/voixoff.py "$SRC"/duo.py "$SRC"/qa.py $D/
printf '#!/bin/bash\nexec %s/.venv/bin/python %s/voixoff.py "$@"\n' $D $D > /usr/local/bin/voixoff
printf '#!/bin/bash\nexec %s/.venv/bin/python %s/duo.py "$@"\n' $D $D > /usr/local/bin/voixoff-duo
printf '#!/bin/bash\nHF_HUB_DISABLE_XET=1 exec %s/.venv/bin/python %s/qa.py "$@"\n' $D $D > /usr/local/bin/voixoff-qa
chmod +x /usr/local/bin/voixoff /usr/local/bin/voixoff-duo /usr/local/bin/voixoff-qa
mkdir -p /root/.claude/skills/voix-off && cp "$SRC"/skill/SKILL.md /root/.claude/skills/voix-off/SKILL.md
echo "voixoff prêt"
