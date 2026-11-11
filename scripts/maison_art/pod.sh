#!/usr/bin/env bash
# pod.sh up   → loue un pod ComfyUI (volume e9354hq21w), écrit l'id dans ~/.config/runpod/.pod/pod_id, attend ComfyUI
# PRESTART=<script local> pod.sh up → exécute aussi ce script sur le pod en tâche de fond (ex. prestart_qwen.sh), journal /workspace/projects/prestart.log
# pod.sh down → SUPPRIME le pod (à faire à la fin, facturé à l'heure)
set -uo pipefail
C=~/.config/runpod; KEY=$(cat $C/.runpod_key); UA="User-Agent: fableris-maison/1.0"
case ${1:-} in
up)
  BODY=$(PRESTART=${PRESTART:-} TOKEN=$(cat $C/.pod/orion_token) PUBKEY=$(cat $C/.pod/id_ed25519.pub) python3 -c '
import json,os;print(json.dumps({"name":"comfy-fableris","networkVolumeId":"e9354hq21w","gpuCount":1,
"gpuTypeIds":["NVIDIA GeForce RTX 4090","NVIDIA GeForce RTX 5090","NVIDIA L40S","NVIDIA RTX 6000 Ada Generation","NVIDIA RTX A6000","NVIDIA GeForce RTX 3090","NVIDIA L40","NVIDIA A100 80GB PCIe","NVIDIA A100-SXM4-80GB","NVIDIA H100 PCIe","NVIDIA RTX A5000"],"gpuTypePriority":"custom","volumeMountPath":"/workspace","ports":["3000/http","8188/http","22/tcp"],
"containerDiskInGb":25,"dataCenterIds":["EU-RO-1"],"dataCenterPriority":"custom",
"imageName":"runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404","dockerStartCmd":(["bash","-c","mkdir -p /workspace/projects; echo "+__import__("base64").b64encode(open(os.environ["PRESTART"],"rb").read()).decode()+" | base64 -d > /tmp/prestart.sh; (bash /tmp/prestart.sh > /workspace/projects/prestart.log 2>&1 &); exec bash /workspace/setup-comfy.sh"] if os.environ.get("PRESTART") else ["bash","/workspace/setup-comfy.sh"]),
"env":{"ORION_TOKEN":os.environ["TOKEN"],"ORION_FILESERVER":"1","FILE_PORT":"3000","PUBLIC_KEY":os.environ["PUBKEY"]}}))')
  R=$(curl -s -X POST -H "Authorization: Bearer $KEY" -H "$UA" -H 'Content-Type: application/json' -d "$BODY" https://rest.runpod.io/v1/pods)
  POD_ID=$(python3 -c 'import json,sys;print(json.loads(sys.argv[1]).get("id",""))' "$R")
  [[ -z $POD_ID ]] && { echo "ERREUR création: $R"; exit 1; }
  echo "$POD_ID" > $C/.pod/pod_id
  echo ">>> pod $POD_ID $(date +%T) $(python3 -c "import json,sys;d=json.loads(sys.argv[1]);print(d.get('machine',{}).get('gpuTypeId'), d.get('costPerHr'))" "$R")"
  URL="https://$POD_ID-8188.proxy.runpod.net"
  for i in $(seq 1 60); do curl -sf -H "$UA" $URL/system_stats >/dev/null && { echo ">>> ComfyUI prêt $(date +%T) $URL"; exit 0; }; sleep 10; done
  echo "ERREUR: ComfyUI ne répond pas (vérifier le quota du volume) — pod $POD_ID toujours loué"; exit 1 ;;
down)
  POD_ID=$(cat $C/.pod/pod_id)
  curl -s -X DELETE -H "Authorization: Bearer $KEY" -H "$UA" https://rest.runpod.io/v1/pods/$POD_ID; echo ">>> pod $POD_ID SUPPRIMÉ $(date +%T)" ;;
*) echo "usage: pod.sh up|down"; exit 2 ;;
esac
