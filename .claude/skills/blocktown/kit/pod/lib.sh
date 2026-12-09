# Shared by the pod scripts (sourced, not run).
# shot_list VIDEO [LIST]: "1-5,9" -> "1 2 3 4 5 9"; empty LIST = every shot of VIDEO/timing.json
shot_list() {
  local v=$1 spec=$2 part out=""
  if [ -z "$spec" ]; then
    spec="1-$(python3 -c 'import json,sys; print(len(json.load(open(sys.argv[1]))["shots"]))' "$v/timing.json")" || return 1
  fi
  for part in ${spec//,/ }; do
    if [[ $part == *-* ]]; then out="$out $(seq -s ' ' ${part%-*} ${part#*-})"; else out="$out $part"; fi
  done
  echo $out
}
# worker_list w W SHOT...: the shots of worker w (round robin), comma-separated ("" if none)
worker_list() {
  local w=$1 W=$2 k=0 i L=""; shift 2
  for i in "$@"; do [ $(( k % W )) -eq "$w" ] && L="$L,$i"; k=$((k+1)); done
  echo "${L#,}"
}
# render folder name: videos/07-name -> 07-name ; a language subfolder videos/07-name/fr -> 07-name-fr
render_name() {
  local n; n=$(basename "$1"); [ ${#n} -eq 2 ] && n=$(basename "$(dirname "$1")")-$n; echo "$n"
}
