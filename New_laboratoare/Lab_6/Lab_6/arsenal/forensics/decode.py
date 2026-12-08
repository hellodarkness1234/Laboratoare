from pathlib import Path
BASE_DIR = Path(__file__).resolve().parents[2]
print("\nA1")
s = "Salut"
b = s.encode()          # bytes
print("bytes: ",b, b[0])          # b"Salut" 83
# TODO: tipareste b.hex() si refa bytes din hex
#       cu bytes.fromhex(…)
b = b.hex() 
print("hex: ", b) 
b = bytes.fromhex(b) 
print("bytes: ",b)

pentru_raport = []
#Exercitiul 2
import re
def ghici_strat(s):
    # TODO: daca are %xx -> "url"
    if re.search(r"%[0-9A-Fa-f]{2}", s):
        return "url"
    # TODO: daca doar 0-9 a-f si lungime para -> "hex"
    if len(s) % 2 == 0 and re.fullmatch(r"[0-9a-fA-F]+", s):
        return "hex"
    # TODO: daca doar A-Za-z0-9+/= -> "base64"
    if re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", s):
        return "base64"
    return "necunoscut"
print("A2")
print(ghici_strat("%2Fetc"))   # url
print(ghici_strat("48656c6c6f"))  # hex

#Exercitiul 3
import base64
from urllib.parse import unquote
def desfa(s):
    strat = ghici_strat(s)

    if strat == "base64":
        return strat, base64.b64decode(s)

    if strat == "hex":
        return strat, bytes.fromhex(s)

    if strat == "url":
        return strat, unquote(s).encode()

    return "necunoscut", s.encode()
print("\nA3")
print(desfa("%2Fetc"))
print(desfa("48656c6c6f"))

pentru_raport = []

print("\nA4")
def citibil(b):
    return all(32 <= c <= 126 for c in b)

val = (BASE_DIR / "probe" / "mesaj.txt").read_text(encoding="utf-8").strip()
rezultat_a4 = val

for i in range(8):
    strat, b = desfa(val)

    if strat == "necunoscut":
        rezultat_a4 = val
        print("Rezultat final:", rezultat_a4)
        break

    print(f"Stratul {i+1}: {strat} -> {b}")

    try:
        val = b.decode("utf-8")
        rezultat_a4 = val
    except UnicodeDecodeError:
        rezultat_a4 = b.hex()
        print("Rezultat binar:", rezultat_a4)
        break
else:
    rezultat_a4 = val
    print("Rezultat după 8 straturi:", rezultat_a4)

pentru_raport.append(rezultat_a4)

print("\nA5")
date = (BASE_DIR / "probe" / "xor.bin").read_bytes()
for k in range(256):
    clar = bytes(b ^ k for b in date)
    if citibil(clar) and b"FLAG{" in clar:
        text_clar = clar.decode("utf-8", errors="replace")
        print("cheie:", k, text_clar)
        pentru_raport.append(k)
        break

print("\nA6")
import hashlib

wordlist_path = BASE_DIR / "probe" / "wordlist.txt"
cuvinte = [c.strip() for c in wordlist_path.open(encoding="latin1")]

for linie in (BASE_DIR / "probe" / "hashuri.txt").open(encoding="utf-8"):
    tinta = linie.strip()
    if not tinta:
        continue
    print(len(tinta))  # 32 md5 / 40 sha1 / 64 sha256
    for cuv in cuvinte:
        if len(tinta) == 32:
            h = hashlib.md5(cuv.encode()).hexdigest()
        elif len(tinta) == 40:
            h = hashlib.sha1(cuv.encode()).hexdigest()
        elif len(tinta) == 64:
            h = hashlib.sha256(cuv.encode()).hexdigest()
        else:
            continue
        if h == tinta:
            print("gasit:", cuv)
            pentru_raport.append(cuv)
            break

print("\nA7")
import argparse, json

def main():
    p = argparse.ArgumentParser()
    p.add_argument("intrare")  # sir sau cale
    p.add_argument("--fisier", action="store_true")
    a = p.parse_args()
    print(a.fisier)

    rezultate = []

    def text(b):
        try:
            return b.decode()
        except UnicodeDecodeError:
            return b.hex()

    if a.fisier:
        for linie in open(a.intrare, "rb"):
            data = linie.strip()
            if not data:
                continue
            strat, rez = desfa(data.decode("utf-8", errors="replace"))
            rezultate.append({strat: text(rez)})
    else:
        strat, rez = desfa(a.intrare)
        rezultate.append({strat: text(rez)})

    fisa_path = BASE_DIR / "arsenal" / "forensics" / "fisa.json"
    fisa_path.parent.mkdir(parents=True, exist_ok=True)
    with fisa_path.open("w", encoding="utf-8") as f:
        json.dump(rezultate, f, indent=2, ensure_ascii=False)

    print(json.dumps(rezultate, indent=2, ensure_ascii=False))

    if len(pentru_raport) >= 3:
        with open("raport.md", "w", encoding="utf-8") as file:
            file.write(f"mesajul ascuns: {pentru_raport[0]}\n")
            file.write(f"cheia: {pentru_raport[1]}\n")
            file.write("parole:\n")
            for c in pentru_raport[2:]:
                file.write(f"{c}\n")

if __name__ == "__main__":
    main()
