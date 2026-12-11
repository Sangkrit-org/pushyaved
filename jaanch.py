#!/usr/bin/env python3
"""पुष्यवेद : हर व्यञ्जन की स्वचालित जाँच।

चलाइए : python3 jaanch.py
हर pull request पर GitHub Actions इसे अपने आप चलाता है।
कोई त्रुटि हो तो सन्देश छपता है और प्रोग्राम 1 के साथ समाप्त होता है।
"""
import pathlib
import re
import sys

MOOL = pathlib.Path(__file__).parent / "vyanjan"
AAVASHYAK = ["naam", "kshetra", "yogdankarta"]
KHAND = ["सामग्री", "विधि"]
CHITRA_SEEMA = 2 * 1024 * 1024  # 2 MB

# सामग्री में ये शब्द नहीं होने चाहिए (पुष्यवेद : निरामिष, अण्डा-रहित)
VARJIT = [
    "मांस", "माँस", "गोश्त", "मछली", "अण्डा", "अंडा", "अण्डे", "अंडे",
    "जिलेटिन", "चिकन", "मटन", "झींगा", "चर्बी",
    "egg", "meat", "chicken", "mutton", "fish", "prawn", "shrimp",
    "gelatin", "gelatine", "beef", "pork", "lard", "anchovy",
]
FONE = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def mukhpatra(paath):
    """ऊपर के --- से --- तक के खाने पढ़ता है।"""
    m = re.match(r"---\n(.*?)\n---\n", paath, re.S)
    if not m:
        return None
    khane = {}
    for pankti in m.group(1).splitlines():
        if ":" in pankti:
            k, v = pankti.split(":", 1)
            khane[k.strip()] = v.strip()
    return khane


def khand_paath(paath, naam):
    m = re.search(r"^## " + naam + r"\s*\n(.*?)(?=^## |\Z)", paath, re.S | re.M)
    return m.group(1) if m else None


def jaancho(phail):
    galtiyan = []
    paath = phail.read_text(encoding="utf-8")
    khane = mukhpatra(paath)
    if khane is None:
        return ["ऊपर --- से --- तक के खाने नहीं मिले (ढाँचा देखिए)"]
    for k in AAVASHYAK:
        if not khane.get(k) or khane[k].startswith("("):
            galtiyan.append(f"'{k}' खाना भरिए")
    for k in KHAND:
        if khand_paath(paath, k) is None:
            galtiyan.append(f"'## {k}' खण्ड नहीं मिला")
    samagri = (khand_paath(paath, "सामग्री") or "").lower()
    for shabd in VARJIT:
        if shabd.isascii():
            namuna = r"\b" + re.escape(shabd) + r"s?\b"  # eggplant को नहीं पकड़ता
        else:
            namuna = r"(?<![\wऀ-ॿ])" + re.escape(shabd)
        if re.search(namuna, samagri):
            galtiyan.append(f"सामग्री में '{shabd}' है : पुष्यवेद में केवल निरामिष व्यञ्जन")
    if FONE.search(paath) or EMAIL.search(paath):
        galtiyan.append("पाठ में फ़ोन नम्बर या ईमेल है : इसे हटाइए")
    udaharan = khane.get("parivar") == "उदाहरण-व्यञ्जन"
    chitra = [p for p in phail.parent.iterdir()
              if p.suffix.lower() in (".jpg", ".jpeg", ".png")]
    if not chitra and not udaharan:
        galtiyan.append("फ़ोल्डर में chitra.jpg या chitra.png नहीं है")
    for p in chitra:
        if p.stat().st_size > CHITRA_SEEMA:
            galtiyan.append(f"{p.name} 2 MB से बड़ा है : छोटा कीजिए")
    return galtiyan


def main():
    phailen = sorted(p for p in MOOL.glob("*/*/README.md")
                     if not p.parent.name.startswith("_"))
    kul = 0
    for phail in phailen:
        galtiyan = jaancho(phail)
        sthan = phail.parent.relative_to(MOOL.parent)
        if galtiyan:
            kul += len(galtiyan)
            print(f"✗ {sthan}")
            for g in galtiyan:
                print(f"    - {g}")
        else:
            print(f"✓ {sthan}")
    print(f"\n{len(phailen)} व्यञ्जन जाँचे, {kul} त्रुटियाँ।")
    sys.exit(1 if kul else 0)


if __name__ == "__main__":
    main()
