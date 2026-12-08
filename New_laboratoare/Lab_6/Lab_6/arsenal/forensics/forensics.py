
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
if not (BASE_DIR / "probe").exists() and len(Path(__file__).resolve().parents) > 3:
    BASE_DIR = Path(__file__).resolve().parents[3]
print("\nB1")
def tip_real(cale):
    with open(cale, "rb") as f:
        cap = f.read(8)

    if cap.startswith(b"%PDF"):
        tip = "pdf"
    elif cap.startswith(b"\x89PNG"):
        tip = "png"
    elif cap.startswith(b"\xff\xd8"):
        tip = "jpg"
    elif cap.startswith(b"PK\x03\x04"):
        tip = "zip/docx"
    else:
        tip = "necunoscut"

    return tip, cap.hex()
print(tip_real("probe/foto.jpg"))
print(tip_real("probe/ascuns.png"))

def dms_to_dec(dms, ref):
    grade, minute, secunde = [float(x) for x in dms]
    val = grade + minute / 60.0 + secunde / 3600.0
    if ref in ("S", "W"):
        val = -val
    return round(val, 6)
print("\nB2")
import re
date = open("probe/ascuns.png", "rb").read()
# TODO: for m in re.findall(rb"[ -~]{4,}", date):
#           print(m.decode())
# cauta un indiciu: o cale, un mesaj, un nume de fisier
for m in re.findall(rb"[ -~]{4,}", date):
    print(m.decode())

    #la print se afiseaza doua linii interesante
    #secret.txtFLAG{ascuns_prin_carving}
    #secret.txtPK

print("\nB3")
from PIL import Image
from PIL.ExifTags import TAGS

with Image.open(BASE_DIR / "probe/foto.jpg") as img_exif:
    exif = img_exif._getexif() or {}

for tag_id, val in exif.items():
    if TAGS.get(tag_id) == "GPSInfo":
        lat_ref, lat_dms = val[1], val[2]
        lon_ref, lon_dms = val[3], val[4]

        lat_dec = dms_to_dec(lat_dms, lat_ref)
        lon_dec = dms_to_dec(lon_dms, lon_ref)

        print("GPSInfo:")
        print(f"  Latitudinea: {lat_ref} {lat_dms} -> {lat_dec}")
        print(f"  Longitudinea: {lon_ref} {lon_dms} -> {lon_dec}")


print("\nB4")
date = open("probe/ascuns.png", "rb").read()
i = date.find(b"PK\x03\x04")
# TODO: daca i != -1:
#   open("gasit.zip","wb").write(date[i:])
#   print("arhiva extrasa de la octetul", i)
# apoi dezarhiveaza si vezi ce era inauntru
if i != -1:
    open("gasit.zip","wb").write(date[i:])
    print("arhiva extrasa de la octetul", i)

     # inauntru la arhiva este un fisier secret.txt, in care era urmatorul text "FLAG{ascuns_prin_carving}"

from PIL import Image

print("\nB5")
img = Image.open("probe/foto.jpg").convert("RGB")
px = list(img.getdata())

mesaj = b"FLAG{ascuns_in_pixeli}\x00"
biti = "".join(f"{x:08b}" for x in mesaj)

px_nou = []
k = 0
for (r, g, b) in px:
    canale = [r, g, b]
    for c in range(3):
        if k < len(biti):
            canale[c] = (canale[c] & ~1) | int(biti[k])
            k += 1
    px_nou.append(tuple(canale))

img.putdata(px_nou)
img.save("stego.png")
print(biti)

print("\nB6")
px_stego = list(Image.open("stego.png").convert("RGB").getdata())
biti_extras = "".join(str(r & 1) + str(g & 1) + str(b & 1) for (r, g, b) in px_stego)

octeti = bytearray()
for i in range(0, len(biti_extras) - 7, 8):
    octet = int(biti_extras[i:i+8], 2)
    if octet == 0:
        break
    octeti.append(octet)

print(octeti.decode("utf-8", errors="replace"))
