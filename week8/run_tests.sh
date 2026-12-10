#!/bin/sh
pass=0; fail=0
for f in tests/good.yaml tests/bad-*.yaml; do
  case "$f" in
    *bad-*) want=INVALID ;;
    *)      want=VALID ;;
  esac
  out=$(python3 validate.py "$f" 2>&1)
  case "$out" in
    VALID*) got=VALID ;;
    *)      got=INVALID ;;
  esac
  if [ "$got" = "$want" ]; then
    echo "OK   $f -> $got"; pass=$((pass+1))
  else
    echo "FAIL $f -> expected $want, got $got"; fail=$((fail+1))
  fi
done
echo "----- $pass passed, $fail failed"
[ "$fail" -eq 0 ]
