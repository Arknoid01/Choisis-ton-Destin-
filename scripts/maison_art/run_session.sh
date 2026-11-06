#!/usr/bin/env bash
# Loue un pod 4090, génère les décors (gen_maison.py), rapatrie, SUPPRIME le pod.
# usage: run_session.sh <sortie> [noms de décors…]
set -uo pipefail
HERE=$(cd "$(dirname "$0")" && pwd); C=~/.config/runpod
OUT=${1:-/mnt/jeux/fableris-art/maison}; mkdir -p "$OUT"
KEY=$(cat $C/.runpod_key); UA="User-Agent: fableris-maison/1.0"
POD_ID=""
cleanup(){ [[ -n $POD_ID ]] && { curl -s -X DELETE -H "Authorization: Bearer $KEY" -H "$UA" https://rest.runpod.io/v1/pods/$POD_ID >/dev/null; echo ">>> pod $POD_ID SUPPRIMÉ $(date +%T)"; }; }
trap cleanup EXIT INT TERM
BODY=$(TOKEN=$(cat $C/.pod/orion_token) PUBKEY=$(cat $C/.pod/id_ed25519.pub) python3 -c '
import json,os;print(json.dumps({"name":"comfy-fableris","networkVolumeId":"e9354hq21w","gpuCount":1,
"gpuTypeIds":["NVIDIA GeForce RTX 4090","NVIDIA GeForce RTX 5090","NVIDIA L40S","NVIDIA RTX 6000 Ada Generation","NVIDIA RTX A6000","NVIDIA GeForce RTX 3090"],"gpuTypePriority":"custom","volumeMountPath":"/workspace","ports":["3000/http","8188/http","22/tcp"],
"containerDiskInGb":25,"dataCenterIds":["EU-RO-1"],"dataCenterPriority":"custom",
"imageName":"runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404","dockerStartCmd":["bash","/workspace/setup-comfy.sh"],
"env":{"ORION_TOKEN":os.environ["TOKEN"],"ORION_FILESERVER":"1","FILE_PORT":"3000","PUBLIC_KEY":os.environ["PUBKEY"]}}))')
R=$(curl -s -X POST -H "Authorization: Bearer $KEY" -H "$UA" -H 'Content-Type: application/json' -d "$BODY" https://rest.runpod.io/v1/pods)
POD_ID=$(python3 -c 'import json,sys;print(json.loads(sys.argv[1]).get("id",""))' "$R")
[[ -z $POD_ID ]] && { echo "ERREUR création: $R"; exit 1; }
echo "$POD_ID" > $C/.pod/pod_id
export COMFY_URL="https://$POD_ID-8188.proxy.runpod.net"
echo ">>> GPU: $(python3 -c "import json,sys;d=json.loads(sys.argv[1]);print(d.get(\"machine\",{}).get(\"gpuTypeId\") or d.get(\"gpu\",{}).get(\"id\"), d.get(\"costPerHr\"))" "$R")"
echo ">>> pod $POD_ID $(date +%T), attente ComfyUI…"
for i in $(seq 1 60); do curl -sf -H "$UA" $COMFY_URL/system_stats >/dev/null && break; sleep 10; [[ $i == 60 ]] && { echo "ERREUR: ComfyUI ne répond pas"; exit 1; }; done
echo ">>> ComfyUI prêt $(date +%T)"
CMD=("$HERE/gen_maison.py" "$OUT" "${@:2}")
for try in 1 2 3 4 5; do python3 -I "${CMD[@]}" && break; echo ">>> interrompu ($try)"; sleep 20; done
echo ">>> images: $(ls $OUT | wc -l) $(date +%T)"
