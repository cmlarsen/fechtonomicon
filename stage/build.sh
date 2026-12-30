cd "${0:h}"
zsh bake/lexicon.sh > /dev/null
shasum -a 256 -c --status bake/data.sha256 2> /dev/null || zsh bake/bake.sh data || exit 1
rm -rf build/ios && mkdir -p build/ios && touch build/.gdignore
godot --headless --path . --export-release iPhone build/ios/Stage.xcodeproj > build/export.log 2>&1
grep -E 'SCRIPT ERROR|^ERROR|Parse Error' build/export.log
xcodebuild -project build/ios/Stage.xcodeproj -scheme Stage -configuration Release -destination 'generic/platform=iOS' -derivedDataPath build/dd DEVELOPMENT_TEAM=YGFSEKK4H2 CODE_SIGN_STYLE=Automatic CODE_SIGN_IDENTITY="Apple Development" INFOPLIST_KEY_CFBundleDisplayName="Fecht Stage" build > build/xcode.log 2>&1
grep -E 'error:|BUILD (FAILED|SUCC)' build/xcode.log | sort -u | head
codesign -dvv build/dd/Build/Products/Release-iphoneos/Stage.app 2>&1 | grep -E '^Authority=Apple Dev|TeamIdentifier'
