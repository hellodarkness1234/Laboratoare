MAGIC = {b"\x89PNG": "PNG", b"%PDF": "PDF", b"PK\x03\x04": "ZIP"}
 
def tip(head):
    # TODO: pentru fiecare (semnatura, nume) din MAGIC,
    #   daca head.startswith(semnatura) intoarce nume;
    #   dupa bucla, intoarce "necunoscut"
    for k,v in MAGIC.items():
        if head.startswith(k):
            return v
    return "necunoscut"

import os, hashlib
 
def amprenta_fisier(cale):
    with open(cale, "rb") as f:     
        date = f.read()
    # TODO: intoarce {"nume": os.path.basename(cale),
    #   "tip": tip(date[:8]),
    #   "sha256": hashlib.sha256(date).hexdigest()[:16]}
    return {"nume": os.path.basename(cale),"tip": tip(date[:8]),"sha256": hashlib.sha256(date).hexdigest()[:16]}

def scaneaza(folder):
    rez = []
    for nume in sorted(os.listdir(folder)):
        cale = os.path.join(folder, nume)
        if os.path.isfile(cale):
            # TODO: adauga amprenta_fisier(cale) la rez
            rez.append(amprenta_fisier(cale))
    return rez

import argparse
def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder")
    a = p.parse_args()
    rezultat = scaneaza(a.folder)
    for r in rezultat:
        print(f"{r["nume"]:14} {r["tip"]:11} {r["sha256"]}")

if __name__ == "__main__":
    print("A1")
    print(tip(b"\x89PNG\r\n"), tip(b"%PDF-1.4"), tip(b"text"))
    print("\nA2")
    print(amprenta_fisier("arsenal/forensics/probe/imagine.png"))
    print("\nA3")
    main()
