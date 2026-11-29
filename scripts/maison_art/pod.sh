#!/usr/bin/env bash
# pod.sh up   → loue un pod ComfyUI (volume e9354hq21w), écrit l'id dans ~/.config/runpod/.pod/pod_id, attend ComfyUI
# PRESTART=<script local> pod.sh up → exécute aussi ce script sur le pod en tâche de fond (ex. prestart_qwen.sh), journal /workspace/projects/prestart.log
# pod.sh down → SUPPRIME le pod (à faire à la fin, facturé à l'heure)
# 2026-11-29 : rest.runpod.io ne résout plus → API GraphQL (podFindAndDeployOnDemand / podTerminate).
set -uo pipefail
C=~/.config/runpod; UA="User-Agent: Mozilla/5.0 fableris-maison/1.0"
case ${1:-} in
up)
  POD_ID=$(PRESTART=${PRESTART:-} KEYF=$C/.runpod_key TOKEN=$(cat $C/.pod/orion_token) PUBKEY=$(cat $C/.pod/id_ed25519.pub) python3 -I -c '
import base64, json, os, sys, urllib.request
KEY = open(os.environ["KEYF"]).read().strip()
def gql(q, v):
    r = urllib.request.Request("https://api.runpod.io/graphql", method="POST", data=json.dumps({"query": q, "variables": v}).encode(),
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json", "User-Agent": "Mozilla/5.0 fableris-maison/1.0"})
    d = json.loads(urllib.request.urlopen(r, timeout=60).read())
    if d.get("errors"): raise RuntimeError(d["errors"])
    return d["data"]
if os.environ.get("PRESTART"):
    pre = base64.b64encode(open(os.environ["PRESTART"], "rb").read()).decode()
    args = "bash -c \"mkdir -p /workspace/projects; echo " + pre + " | base64 -d > /tmp/prestart.sh; (bash /tmp/prestart.sh > /workspace/projects/prestart.log 2>&1 &); exec bash /workspace/setup-comfy.sh\""
else:
    args = "bash /workspace/setup-comfy.sh"
env = {"ORION_TOKEN": os.environ["TOKEN"], "ORION_FILESERVER": "1", "FILE_PORT": "3000", "PUBLIC_KEY": os.environ["PUBKEY"]}
inp = {"cloudType": "SECURE", "gpuCount": 1, "name": "comfy-fableris", "networkVolumeId": "e9354hq21w", "dataCenterId": "EU-RO-1",
       "volumeMountPath": "/workspace", "ports": "3000/http,8188/http,22/tcp", "containerDiskInGb": 25, "volumeInGb": 0,
       "imageName": "runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404", "dockerArgs": args,
       "env": [{"key": k, "value": v} for k, v in env.items()]}
for g in ["NVIDIA GeForce RTX 4090", "NVIDIA GeForce RTX 5090", "NVIDIA L40S", "NVIDIA RTX 6000 Ada Generation", "NVIDIA RTX A6000",
          "NVIDIA GeForce RTX 3090", "NVIDIA L40", "NVIDIA A100 80GB PCIe", "NVIDIA A100-SXM4-80GB", "NVIDIA H100 PCIe", "NVIDIA RTX A5000"]:
    try:
        p = gql("mutation($i: PodFindAndDeployOnDemandInput) { podFindAndDeployOnDemand(input: $i) { id costPerHr } }", {"i": {**inp, "gpuTypeId": g}})["podFindAndDeployOnDemand"]
    except Exception as e:
        print("indisponible", g, str(e)[:120], file=sys.stderr); continue
    print(">>>", g, p.get("costPerHr"), "$/h", file=sys.stderr); print(p["id"]); break
')
  [[ -z $POD_ID ]] && { echo "ERREUR création : aucun GPU"; exit 1; }
  echo "$POD_ID" > $C/.pod/pod_id
  echo ">>> pod $POD_ID $(date +%T)"
  URL="https://$POD_ID-8188.proxy.runpod.net"
  for i in $(seq 1 60); do curl -sf -H "$UA" $URL/system_stats >/dev/null && { echo ">>> ComfyUI prêt $(date +%T) $URL"; exit 0; }; sleep 10; done
  echo "ERREUR: ComfyUI ne répond pas (vérifier le quota du volume) — pod $POD_ID toujours loué"; exit 1 ;;
down)
  POD_ID=$(cat $C/.pod/pod_id)
  KEY=$(cat $C/.runpod_key)
  curl -s -X POST -H "Authorization: Bearer $KEY" -H "$UA" -H 'Content-Type: application/json' \
    -d "{\"query\":\"mutation { podTerminate(input: {podId: \\\"$POD_ID\\\"}) }\"}" https://api.runpod.io/graphql; echo
  echo ">>> pod $POD_ID SUPPRIMÉ $(date +%T)" ;;
list)
  KEY=$(cat $C/.runpod_key)
  curl -s -X POST -H "Authorization: Bearer $KEY" -H "$UA" -H 'Content-Type: application/json' \
    -d '{"query":"{ myself { pods { id name desiredStatus costPerHr } } }"}' https://api.runpod.io/graphql; echo ;;
*) echo "usage: pod.sh up|down|list"; exit 2 ;;
esac
