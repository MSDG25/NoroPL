#!/bin/bash
set -e
cd "$(dirname "$0")"
source ./env.sh
if [[ "${1:-}" != --check && ! -c "$NOROPL_CAMERA" ]]; then echo "Kamera bulunamadı: $NOROPL_CAMERA"; exit 1; fi
if [[ "${1:-}" == --check && -n "${2:-}" ]];then
 dir=$2
else
 python3 -B assets.py check
 dir=$(readlink -f .assets/current)
fi
if [[ "${1:-}" != --check ]];then
 python3 - "$dir" <<'PY'
import secrets,sys,json,pathlib
p=pathlib.Path(sys.argv[1])/'link.json'
p.write_text(json.dumps(dict(port=8765,token=secrets.token_hex(16))))
PY
 echo 'Bilgisayarınızda SSH tüneli açın: ssh -N -L 8765:127.0.0.1:8765 gemstone@gemstone'
fi
if [[ $EUID == 0 ]];then exec python3 -Bu board.py "$dir" "$@";fi
exec sudo -E python3 -Bu "$PWD/board.py" "$dir" "$@"
