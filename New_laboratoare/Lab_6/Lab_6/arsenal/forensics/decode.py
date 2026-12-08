from pathlib import Path
import re
import base64
from urllib.parse import unquote
import hashlib
import argparse
import json
from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS

BASE_DIR = Path(__file__).resolve().parents[2]

print("\nA1")
s = "Salut"
b = s.encode()          # bytes
print("bytes: ", b, b[0])  # b"Salut" 83
b_hex = b.hex()
print("hex: ", b_hex)
b_refacut = bytes.fromhex(b_hex)
print("bytes: ", b_refacut)

# Exercitiul 2
def ghici_strat(s):
    if re.search(r"%[0-9A-Fa-f]{2}", s):
        return "url"
    if len(s) % 2 == 0 and re.fullmatch(r"[0-9a-fA-F]+", s):
        return "hex"
    if re.fullmatch(r"[A-Za-z0-9+/]+={0,2}", s):
        return "base64"
    return "necunoscut"

print("A2")
print(ghici_strat("%2Fetc"))      # url
print(ghici_strat("48656c6c6f"))  # hex

# Exercitiul 3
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

def citibil(b):
    return all(32 <= c <= 126 for c in b)

def ruleaza_analiza():
    date_raport = {
        "mesaj_ascuns": "",
        "cheie_xor": None,
        "parole": [],
        "tipuri_fisiere": {},
        "gps": None,
        "arhiva": None,
        "mesaj_lsb": None,
    }

    print("\nA4")
    val = (BASE_DIR / "probe" / "mesaj.txt").read_text(encoding="utf-8").strip()
    rezultat_a4 = val
    for i in range(8):
        strat, b_res = desfa(val)
        if strat == "necunoscut":
            rezultat_a4 = val
            print("Rezultat final:", rezultat_a4)
            break
        print(f"Stratul {i+1}: {strat} -> {b_res}")
        try:
            val = b_res.decode("utf-8")
            rezultat_a4 = val
        except UnicodeDecodeError:
            rezultat_a4 = b_res.hex()
            print("Rezultat binar:", rezultat_a4)
            break
    else:
        rezultat_a4 = val
        print("Rezultat după 8 straturi:", rezultat_a4)
    date_raport["mesaj_ascuns"] = rezultat_a4

    print("\nA5")
    date_xor = (BASE_DIR / "probe" / "xor.bin").read_bytes()
    for k in range(256):
        clar = bytes(b_byte ^ k for b_byte in date_xor)
        if citibil(clar) and b"FLAG{" in clar:
            text_clar = clar.decode("utf-8", errors="replace")
            print("cheie:", k, text_clar)
            date_raport["cheie_xor"] = k
            break

    print("\nA6")
    wordlist_path = BASE_DIR / "probe" / "wordlist.txt"
    hashuri_path = BASE_DIR / "probe" / "hashuri.txt"
    if wordlist_path.exists() and hashuri_path.exists():
        cuvinte = [c.strip() for c in wordlist_path.open(encoding="latin1")]
        for linie in hashuri_path.open(encoding="utf-8"):
            tinta = linie.strip()
            if not tinta:
                continue
            print(len(tinta))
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
                    date_raport["parole"].append(cuv)
                    break

    # Preluare dinamica B1-B6 daca exista fisierele in probe/
    foto_path = BASE_DIR / "probe" / "foto.jpg"
    ascuns_path = BASE_DIR / "probe" / "ascuns.png"
    stego_path = BASE_DIR / "stego.png"

    for p_img in (foto_path, ascuns_path):
        if p_img.exists():
            cap = p_img.read_bytes()[:8]
            if cap.startswith(b"\x89PNG"):
                eticheta = "PNG"
            elif cap.startswith(b"\xff\xd8"):
                eticheta = "JPEG"
            elif cap.startswith(b"PK\x03\x04"):
                eticheta = "ZIP/DOCX"
            else:
                eticheta = "NECUNOSCUT"
            date_raport["tipuri_fisiere"][str(p_img.relative_to(BASE_DIR))] = f"{eticheta} ({cap.hex()})"

    if foto_path.exists():
        exif = Image.open(foto_path)._getexif() or {}
        for tag_id, val_exif in exif.items():
            if TAGS.get(tag_id) == "GPSInfo":
                date_raport["gps"] = val_exif

    if ascuns_path.exists():
        raw_ascuns = ascuns_path.read_bytes()
        idx_zip = raw_ascuns.find(b"PK\x03\x04")
        if idx_zip != -1:
            date_raport["arhiva"] = f"octetul {idx_zip}"

    if stego_path.exists():
        px_stego = list(Image.open(stego_path).convert("RGB").getdata())
        biti_extras = "".join(str(r & 1) + str(g & 1) + str(b_byte & 1) for (r, g, b_byte) in px_stego)
        octeti = bytearray()
        for i in range(0, len(biti_extras) - 7, 8):
            octet = int(biti_extras[i:i+8], 2)
            if octet == 0:
                break
            octeti.append(octet)
        date_raport["mesaj_lsb"] = octeti.decode("utf-8", errors="replace")

    return date_raport

def main():
    print("\nA7")
    p = argparse.ArgumentParser()
    p.add_argument("intrare")
    p.add_argument("--fisier", action="store_true")
    a = p.parse_args()
    print(a.fisier)

    date_raport = ruleaza_analiza()

    rezultate = []
    def text(b_val):
        try:
            return b_val.decode()
        except UnicodeDecodeError:
            return b_val.hex()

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

    raport_path = BASE_DIR / "raport.md"
    with raport_path.open("w", encoding="utf-8") as file:
        file.write(f"mesajul ascuns: {date_raport['mesaj_ascuns']}\n")
        file.write(f"cheia: {date_raport['cheie_xor']}\n")
        file.write("parole:\n")
        for c in date_raport["parole"]:
            file.write(f"{c}\n")

        if date_raport["tipuri_fisiere"]:
            file.write("\ntipul real al fisierelor:\n")
            for k_fis, v_tip in date_raport["tipuri_fisiere"].items():
                file.write(f"{k_fis}: {v_tip}\n")

        if date_raport["gps"] is not None:
            file.write(f"\nGPSInfo: {date_raport['gps']}\n")

        if date_raport["arhiva"] is not None:
            file.write(f"\narhiva: {date_raport['arhiva']}\n")

        if date_raport["mesaj_lsb"] is not None:
            file.write(f"\nmesaj LSB: {date_raport['mesaj_lsb']}\n")

if __name__ == "__main__":
    main()
