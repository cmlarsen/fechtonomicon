cd "${0:h}"
PHONE=${PHONE:?set PHONE to the device id from: xcrun devicectl list devices}
APP=com.yetanothersidequest.fechtonomicon
xcrun devicectl device install app --device $PHONE build/dd/Build/Products/Release-iphoneos/Fechtonomicon.app 2>&1 | grep -iE 'installed|error'
if [[ $1 == bench ]]; then
  if xcrun devicectl device info lockState --device $PHONE 2>&1 | grep -q 'passcodeRequired: true'; then echo "The phone is locked: installed, not started, no speed test"; exit 1; fi
  rm -rf build/phone; mkdir -p build/phone
  xcrun devicectl device process launch --device $PHONE --terminate-existing --environment-variables '{"STAGE_BENCH":"1"}' $APP 2>&1 | grep -iE 'error|locked'
  for i in {1..36}; do sleep 3; xcrun devicectl device copy from --device $PHONE --domain-type appDataContainer --domain-identifier $APP --source Documents/bench.txt --destination build/phone/bench.txt > /dev/null 2>&1; grep -q '^done' build/phone/bench.txt 2>/dev/null && break; done
  cat build/phone/bench.txt
fi
xcrun devicectl device process launch --device $PHONE --terminate-existing $APP 2>&1 | grep -iE 'launched|error|locked'
