cd "${0:h}"
SIGNING=${SIGNING:-$HOME/.appstoreconnect/fechtonomicon-signing}
PROFILE=$(ls $SIGNING/*.mobileprovision | tail -1)
NAME=$(security cms -D -i $PROFILE 2> /dev/null | plutil -extract Name raw -)
rm -rf build/ipa build/Fechtonomicon.xcarchive
xcodebuild -project build/ios/Fechtonomicon.xcodeproj -scheme Fechtonomicon -configuration Release -destination 'generic/platform=iOS' -derivedDataPath build/dd -archivePath build/Fechtonomicon.xcarchive DEVELOPMENT_TEAM=YGFSEKK4H2 CODE_SIGN_STYLE=Automatic CODE_SIGN_IDENTITY="Apple Development" INFOPLIST_KEY_CFBundleDisplayName="Fechtonomicon" archive > build/archive.log 2>&1
grep -E 'error:|ARCHIVE (FAILED|SUCC)' build/archive.log | sort -u
cat > build/export.plist <<P
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
<key>method</key><string>app-store-connect</string>
<key>destination</key><string>export</string>
<key>teamID</key><string>YGFSEKK4H2</string>
<key>signingStyle</key><string>manual</string>
<key>signingCertificate</key><string>Apple Distribution</string>
<key>provisioningProfiles</key><dict><key>com.yetanothersidequest.fechtonomicon</key><string>$NAME</string></dict>
<key>manageAppVersionAndBuildNumber</key><false/>
</dict></plist>
P
CHAIN=${TMPDIR:-/tmp}/fechtonomicon-$$.keychain-db
LOCK=$(openssl rand -hex 16)
WERE=("${(@f)$(security list-keychains -d user | sed -E 's/^ *"(.*)"$/\1/')}")
tidy() { security list-keychains -d user -s $WERE; security delete-keychain $CHAIN 2> /dev/null; }
trap tidy EXIT INT TERM
security create-keychain -p $LOCK $CHAIN && security unlock-keychain -p $LOCK $CHAIN && security set-keychain-settings -t 1800 $CHAIN
security import $SIGNING/distribution.p12 -k $CHAIN -P "$(< $SIGNING/p12-password)" -T /usr/bin/codesign > /dev/null
security set-key-partition-list -S apple-tool:,apple: -s -k $LOCK $CHAIN > /dev/null
security list-keychains -d user -s $CHAIN $WERE
HOLD="$HOME/Library/Developer/Xcode/UserData/Provisioning Profiles"
cp $PROFILE "$HOLD/$(security cms -D -i $PROFILE 2> /dev/null | plutil -extract UUID raw -).mobileprovision"
xcodebuild -exportArchive -archivePath build/Fechtonomicon.xcarchive -exportOptionsPlist build/export.plist -exportPath build/ipa > build/ipa.log 2>&1
grep -iE 'error:|EXPORT (FAILED|SUCC)' build/ipa.log | sort -u
