#!/usr/bin/env python3
"""Правка AndroidManifest.xml под современный Android:
- android:exported у всех компонентов с intent-filter (требование Android 12+);
- uses-sdk: minSdk 21, targetSdk 33.
"""
import sys
import xml.etree.ElementTree as ET

AND = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", AND)


def q(name):
    return "{%s}%s" % (AND, name)


path = sys.argv[1]
tree = ET.parse(path)
root = tree.getroot()

# uses-sdk
sdk = root.find("uses-sdk")
if sdk is None:
    sdk = ET.Element("uses-sdk")
    root.insert(0, sdk)
sdk.set(q("minSdkVersion"), "21")
sdk.set(q("targetSdkVersion"), "33")

fixed = []
for tag in ("activity", "activity-alias", "service", "receiver", "provider"):
    for el in root.iter(tag):
        filters = el.findall("intent-filter")
        if not filters:
            continue
        if el.get(q("exported")) is not None:
            continue
        launcher = False
        for f in filters:
            for action in f.findall("action"):
                if action.get(q("name")) == "android.intent.action.MAIN":
                    launcher = True
        el.set(q("exported"), "true" if launcher else "false")
        fixed.append((tag, el.get(q("name")), el.get(q("exported"))))

tree.write(path, encoding="utf-8", xml_declaration=True)
print("exported проставлен:", len(fixed))
for f in fixed[:8]:
    print("  ", f)
