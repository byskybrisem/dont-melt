#!/usr/bin/env python3
"""Writes DontMelt.xcodeproj. Folders are file-system synchronized (Xcode 16+), so new Swift files need no project edit."""
import os, hashlib
os.chdir(os.path.dirname(os.path.abspath(__file__)))
I=lambda s: hashlib.md5(s.encode()).hexdigest()[:24].upper()
BUNDLE='com.lvstedy.dontmelt'
def cfgs(owner, common, debug, release):
    f=lambda d: ''.join(f'\t\t\t\t{k} = {v};\n' for k,v in sorted(d.items()))
    out=''
    for n,x in (('Debug',debug),('Release',release)): out+=f'\t\t{I(owner+n)} = {{\n\t\t\tisa = XCBuildConfiguration;\n\t\t\tbuildSettings = {{\n{f({**common,**x})}\t\t\t}};\n\t\t\tname = {n};\n\t\t}};\n'
    return out, f'\t\t{I(owner+"list")} = {{isa = XCConfigurationList; buildConfigurations = ({I(owner+"Debug")}, {I(owner+"Release")}); defaultConfigurationIsVisible = 0; defaultConfigurationName = Release; }};\n'
proj=cfgs('proj',{'ALWAYS_SEARCH_USER_PATHS':'NO','CLANG_ENABLE_MODULES':'YES','CLANG_ENABLE_OBJC_ARC':'YES','SDKROOT':'iphoneos','IPHONEOS_DEPLOYMENT_TARGET':'16.4','SWIFT_VERSION':'5.0','TARGETED_DEVICE_FAMILY':'1','MARKETING_VERSION':'1.0.0','CURRENT_PROJECT_VERSION':'1','ENABLE_USER_SCRIPT_SANDBOXING':'NO','CODE_SIGN_STYLE':'Automatic','LOCALIZATION_PREFERS_STRING_CATALOGS':'NO','VERSIONING_SYSTEM':'"apple-generic"'},
 {'ONLY_ACTIVE_ARCH':'YES','SWIFT_ACTIVE_COMPILATION_CONDITIONS':'DEBUG','SWIFT_OPTIMIZATION_LEVEL':'"-Onone"','ENABLE_TESTABILITY':'YES','DEBUG_INFORMATION_FORMAT':'dwarf','GCC_OPTIMIZATION_LEVEL':'0'},
 {'SWIFT_COMPILATION_MODE':'wholemodule','DEBUG_INFORMATION_FORMAT':'"dwarf-with-dsym"','VALIDATE_PRODUCT':'YES'})
app=cfgs('app',{'PRODUCT_BUNDLE_IDENTIFIER':BUNDLE,'PRODUCT_NAME':'DontMelt','INFOPLIST_FILE':'Info.plist','GENERATE_INFOPLIST_FILE':'NO','ASSETCATALOG_COMPILER_APPICON_NAME':'AppIcon','LD_RUNPATH_SEARCH_PATHS':'"@executable_path/Frameworks"','SUPPORTS_MACCATALYST':'NO','SUPPORTS_MAC_DESIGNED_FOR_IPHONE_IPAD':'NO'},{},{})
ut=cfgs('ut',{'PRODUCT_BUNDLE_IDENTIFIER':BUNDLE+'.tests','PRODUCT_NAME':'"$(TARGET_NAME)"','GENERATE_INFOPLIST_FILE':'YES','TEST_HOST':'"$(BUILT_PRODUCTS_DIR)/DontMelt.app/DontMelt"','BUNDLE_LOADER':'"$(TEST_HOST)"'},{},{})
ui=cfgs('ui',{'PRODUCT_BUNDLE_IDENTIFIER':BUNDLE+'.uitests','PRODUCT_NAME':'"$(TARGET_NAME)"','GENERATE_INFOPLIST_FILE':'YES','TEST_TARGET_NAME':'DontMelt'},{},{})
SCRIPT='set -e\\nD=\\"$TARGET_BUILD_DIR/$UNLOCALIZED_RESOURCES_FOLDER_PATH/Web\\"\\nrm -rf \\"$D\\"; mkdir -p \\"$D\\"\\ncp -R \\"$SRCROOT/../src\\" \\"$D/src\\"; cp -R \\"$SRCROOT/../public/assets\\" \\"$D/assets\\"\\nsed \\"s#./public/assets/#./assets/#\\" \\"$SRCROOT/../index.html\\" > \\"$D/index.html\\"\\n'
T=[('app','DontMelt','DontMelt','com.apple.product-type.application','DontMelt.app','wrapper.application',[]),('ut','DontMeltTests','Tests','com.apple.product-type.bundle.unit-test','DontMeltTests.xctest','wrapper.cfbundle',['app']),('ui','DontMeltUITests','UITests','com.apple.product-type.bundle.ui-testing','DontMeltUITests.xctest','wrapper.cfbundle',['app'])]
o='// !$*UTF8*$!\n{\n\tarchiveVersion = 1;\n\tclasses = {};\n\tobjectVersion = 77;\n\tobjects = {\n'
for k,name,folder,ptype,prod,ft,dep in T:
    o+=f'\t\t{I(k+"prod")} = {{isa = PBXFileReference; explicitFileType = {ft}; includeInIndex = 0; path = {prod}; sourceTree = BUILT_PRODUCTS_DIR; }};\n'
    o+=f'\t\t{I(k+"grp")} = {{isa = PBXFileSystemSynchronizedRootGroup; path = {folder}; sourceTree = "<group>"; }};\n'
    ph=[]
    for p,isa in (('src','PBXSourcesBuildPhase'),('fw','PBXFrameworksBuildPhase'),('res','PBXResourcesBuildPhase')): o+=f'\t\t{I(k+p)} = {{isa = {isa}; buildActionMask = 2147483647; files = (); runOnlyForDeploymentPostprocessing = 0; }};\n'; ph.append(I(k+p))
    if k=='app': o+=f'\t\t{I("appweb")} = {{isa = PBXShellScriptBuildPhase; alwaysOutOfDate = 1; buildActionMask = 2147483647; files = (); inputPaths = (); name = "Copy game"; outputPaths = (); runOnlyForDeploymentPostprocessing = 0; shellPath = /bin/sh; shellScript = "{SCRIPT}"; }};\n'; ph.append(I('appweb'))
    deps=''
    for d in dep:
        o+=f'\t\t{I(k+d+"px")} = {{isa = PBXContainerItemProxy; containerPortal = {I("project")}; proxyType = 1; remoteGlobalIDString = {I(d+"target")}; remoteInfo = DontMelt; }};\n\t\t{I(k+d+"dep")} = {{isa = PBXTargetDependency; target = {I(d+"target")}; targetProxy = {I(k+d+"px")}; }};\n'; deps+=I(k+d+'dep')
    o+=f'\t\t{I(k+"target")} = {{isa = PBXNativeTarget; buildConfigurationList = {I(k+"list")}; buildPhases = ({", ".join(ph)}); buildRules = (); dependencies = ({deps}); fileSystemSynchronizedGroups = ({I(k+"grp")}); name = {name}; productName = {name}; productReference = {I(k+"prod")}; productType = "{ptype}"; }};\n'
o+=f'\t\t{I("info")} = {{isa = PBXFileReference; lastKnownFileType = text.plist.xml; path = Info.plist; sourceTree = "<group>"; }};\n'
o+=f'\t\t{I("products")} = {{isa = PBXGroup; children = ({", ".join(I(t[0]+"prod") for t in T)}); name = Products; sourceTree = "<group>"; }};\n'
o+=f'\t\t{I("main")} = {{isa = PBXGroup; children = ({", ".join(I(t[0]+"grp") for t in T)}, {I("info")}, {I("products")}); sourceTree = "<group>"; }};\n'
o+=f'\t\t{I("project")} = {{isa = PBXProject; attributes = {{BuildIndependentTargetsInParallel = 1; LastUpgradeCheck = 2600; TargetAttributes = {{{I("uttarget")} = {{TestTargetID = {I("apptarget")}; }}; {I("uitarget")} = {{TestTargetID = {I("apptarget")}; }}; }}; }}; buildConfigurationList = {I("projlist")}; developmentRegion = en; hasScannedForEncodings = 0; knownRegions = (en, tr, Base); mainGroup = {I("main")}; minimizedProjectReferenceProxies = 1; preferredProjectObjectVersion = 77; productRefGroup = {I("products")}; projectDirPath = ""; projectRoot = ""; targets = ({", ".join(I(t[0]+"target") for t in T)}); }};\n'
for c in (proj,app,ut,ui): o+=c[0]+c[1]
o+=f'\t}};\n\trootObject = {I("project")};\n}}\n'
os.makedirs('DontMelt.xcodeproj/xcshareddata/xcschemes',exist_ok=True); open('DontMelt.xcodeproj/project.pbxproj','w').write(o)
ref=lambda k: next(f'<BuildableReference BuildableIdentifier="primary" BlueprintIdentifier="{I(k+"target")}" BuildableName="{t[4]}" BlueprintName="{t[1]}" ReferencedContainer="container:DontMelt.xcodeproj"/>' for t in T if t[0]==k)
open('DontMelt.xcodeproj/xcshareddata/xcschemes/DontMelt.xcscheme','w').write(f'''<?xml version="1.0" encoding="UTF-8"?>
<Scheme LastUpgradeVersion="2600" version="1.7">
<BuildAction parallelizeBuildables="YES" buildImplicitDependencies="YES"><BuildActionEntries><BuildActionEntry buildForTesting="YES" buildForRunning="YES" buildForProfiling="YES" buildForArchiving="YES" buildForAnalyzing="YES">{ref("app")}</BuildActionEntry></BuildActionEntries></BuildAction>
<TestAction buildConfiguration="Debug" selectedDebuggerIdentifier="" selectedLauncherIdentifier="Xcode.IDEFoundation.Launcher.PosixSpawn" shouldUseLaunchSchemeArgsEnv="NO"><MacroExpansion>{ref("app")}</MacroExpansion><EnvironmentVariables><EnvironmentVariable key="DM_QUERY" value="skip=1&amp;play=classic&amp;seed=5&amp;bot=0&amp;tier=0&amp;lang=en" isEnabled="YES"/></EnvironmentVariables><Testables><TestableReference skipped="NO">{ref("ut")}</TestableReference><TestableReference skipped="NO">{ref("ui")}</TestableReference></Testables></TestAction>
<LaunchAction buildConfiguration="Debug" selectedDebuggerIdentifier="Xcode.DebuggerFoundation.Debugger.LLDB" selectedLauncherIdentifier="Xcode.DebuggerFoundation.Launcher.LLDB" launchStyle="0" useCustomWorkingDirectory="NO" ignoresPersistentStateOnLaunch="NO" debugDocumentVersioning="YES" allowLocationSimulation="YES"><BuildableProductRunnable runnableDebuggingMode="0">{ref("app")}</BuildableProductRunnable><StoreKitConfigurationFileReference identifier="../Tests/DontMelt.storekit"/></LaunchAction>
<ArchiveAction buildConfiguration="Release" revealArchiveInOrganizer="YES"/>
</Scheme>
''')
