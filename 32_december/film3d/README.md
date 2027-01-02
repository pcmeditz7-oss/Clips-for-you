# 32 दिसंबर – 3D (Blender)

- `characters/` – 15 किरदारों की तस्वीरें: 3 ग्रुप-शीट (`1_`, `2_`, `3_`) और हर किरदार का अलग कार्ड।
- `blender/` – किरदार बनाने वाली scripts (Blender Python, `pip install bpy==5.2.6`).
  - `hum.py`, `hum2.py`, `parts.py` – शरीर, चमड़ी, आँखें, बाल, कपड़े
  - `gore.py` – घाव, फटे मुँह, दाँत, खोखली आँखें, नाखून
  - `chars.py` – ज़िंदा लोग; `mon1.py` … `mon5.py` – डरावने किरदार
  - `view.py` – तस्वीर render करता है; `cards.js` – नाम वाले कार्ड
- 3D फ़ाइल (mela-3d-character-scene) repo में नहीं है। चलाने के लिए उसे `$FILM3D_ROOT/z/mela-3d/` में खोलें।
- `film/` – पूरी 3D film बनाने वाली scripts:
  - `rig.py`, `act.py` – किरदारों को हिलाना, चेहरा, होंठ; `fixw.py` – कपड़ों और टोपियों की हड्डियाँ ठीक करना
  - `pl_*.py`, `city.py`, `kit.py` – जगहें (छत, लिफ़्ट, parking, सीढ़ियाँ, गलियारा, ballroom, मुर्दाघर, घंटाघर, studio, सड़क)
  - `props.py`, `gir.py`, `dog.py` – चीज़ें; `sc01.py` … `sc12.py` – हर scene के shots
  - `film.py` – shots render; `comp.py` – camera, effects, captions; `go.sh` – एक scene का पूरा render; `join.py` – video और आवाज़ जोड़ना
  - काम का folder `/tmp/film3d` माना गया है।
