cd "${0:h}"
zsh bake/lexicon.sh > /dev/null
shasum -a 256 -c --status bake/data.sha256 2> /dev/null || zsh bake/bake.sh data || exit 1
rm -rf build/ios && mkdir -p build/ios && touch build/.gdignore
godot --headless --path . --export-release iPhone build/ios/Fechtonomicon.xcodeproj > build/export.log 2>&1
grep -E 'SCRIPT ERROR|^ERROR|Parse Error' build/export.log
PLIST=build/ios/Fechtonomicon/Fechtonomicon-Info.plist
perl -0pi -e 's/\s*<string>iphone-ipad-minimum-performance-a12<\/string>//' $PLIST
if grep -q minimum-performance $PLIST; then echo "The app asks for an A12 chip: Apple would refuse the update"; exit 1; fi
for KEY in NSCameraUsageDescription NSPhotoLibraryUsageDescription; do /usr/libexec/PlistBuddy -c "Delete :$KEY" $PLIST; done
if plutil -p $PLIST | grep -q 'UsageDescription" => ""'; then echo "An empty permission text: Apple may refuse the upload"; exit 1; fi
xcodebuild -project build/ios/Fechtonomicon.xcodeproj -scheme Fechtonomicon -configuration Release -destination 'generic/platform=iOS' -derivedDataPath build/dd DEVELOPMENT_TEAM=YGFSEKK4H2 CODE_SIGN_STYLE=Automatic CODE_SIGN_IDENTITY="Apple Development" INFOPLIST_KEY_CFBundleDisplayName="Fechtonomicon" build > build/xcode.log 2>&1
grep -E 'error:|BUILD (FAILED|SUCC)' build/xcode.log | sort -u | head
codesign -dvv build/dd/Build/Products/Release-iphoneos/Fechtonomicon.app 2>&1 | grep -E '^Authority=Apple Dev|TeamIdentifier'
