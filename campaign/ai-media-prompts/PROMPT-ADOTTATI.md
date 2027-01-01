---
prompt_media:
  ambito: arco
  arco: ARC08
  cartella: "08_La Battaglia Di Hammerfist/"
  rimando: "08_La Battaglia Di Hammerfist/immagini/PROVENIENZA.txt"
  tipi: [immagine]
  motori: [gemini, flux]
  stadio: provato
---
# Prompt delle immagini adottate, per arco

Qui stanno i prompt che hanno prodotto le immagini approvate dal DM, per intero. Ogni immagine adottata da ora in poi aggiunge la sua voce. Gli scarti restano fuori, salvo una riga su che cosa hanno insegnato.

## Come si usa

1. Apri una chat nuova per ogni personaggio: con una chat già usata il generatore ricopia il personaggio precedente.
2. Allega una sola immagine di riferimento, la base approvata dello stile. Per i ritratti dell'ARC-08: `/mnt/project-files/ritratti-villain-2026-12-31/gemini/stile-balvar-fuocospento.jpg` (copia del ritratto di Balvar dell'ARC-07). Non allegare un personaggio che somiglia a quello che chiedi.
3. Incolla il blocco di generazione per intero.
4. Se serve, chiedi le modifiche una per volta, nell'ordine scritto.
5. Prima di mostrare l'immagine guarda mani, dita, volti, armi e scritte su ritagli ingranditi.

## ARC-07

I prompt stanno in [PROMPT-RITRATTI-E-TAVOLE-ARC07.md](../../07_il%20Portale%20Della%20Forgia%20Eterna/Immagini/PROMPT-RITRATTI-E-TAVOLE-ARC07.md).

## ARC-08

I ritratti dei pregen e dei cattivi stanno in `08_La Battaglia Di Hammerfist/immagini/ritratti/`; una copia di lavoro è in `/mnt/project-files/ritratti-arc08/`, fuori dal repo. I sei pregen (Borin, Dara, Harbek, Nala, Ragnhild, Yrsa) li ha caricati il DM il 30/11: **prompt non conservati**. I mezzi busti dei sette cattivi sono ritagli dei ritratti, confermati dal DM il 31 dicembre 2026.

### Cavaliere sul drago

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/hammerfist-s1-cavaliere-sul-drago.webp" width="160">

- File: `08_La Battaglia Di Hammerfist/immagini/hammerfist-s1-cavaliere-sul-drago.webp`, sorgente in `originali/`.
- Strumento: Google Gemini, app, modello non dichiarato. Seme: nessuno. Allegati: non conservati.
- Modifiche: nessuna. Sì del DM: 31 dicembre 2026.
- Che cosa ha insegnato lo scarto: la versione FLUX (seme 386) è caduta sul volto, con l'elmo d'osso appiccicato al naso.

```text
A cinematic epic fantasy matte painting, photorealistic oil painting quality, dramatic atmosphere, rich detail, deep perspective, volumetric light. Painted by hand with visible brushwork, like a great classical battle painting: every figure different, atmospheric perspective, soft hazy edges in the distance, natural colour. A very long telephoto close view of one detail of a colossal goblinoid war host on the march, seen from high above, flattened perspective, a little heat or cold haze, the detail filling the centre of the frame. Late afternoon, low raking golden light under a heavy brooding sky, huge clouds of dust lit from the side, long shadows. One huge black dragon in flight, seen in clean side profile, flying from right to left, head to the left, its whole body, long head, open jaws and both wings entirely inside the picture against the sky; at its shoulders, just in front of the wings and behind the base of the neck, a single hobgoblin rider in black plate armor sits in a low leather saddle, strapped in with leather belts, wearing a war helm carved from the horned skull of a great reptile beast: the thick bone skull cap sits firmly on the crown of the head and covers it, the upper jaw with its row of teeth juts forward above the brow like a short visor and casts a shadow over the forehead, dark padded leather lining shows under the rim, a buckled leather chin strap runs from the helm down under the jaw, long pointed ears come out through openings at the sides, the eyes, nose and mouth completely bare and uncovered, nothing stuck on the face, looking down and counting the troops, holding one very long cavalry lance, about ten feet long, that runs alongside the dragon neck with its point forward past the shoulder; far below, out of focus, the marching ranks. Every part of the ground is crowded with warriors. Everyone is on foot or mounted and moving forward. A clean painted picture from edge to edge, showing the attacking army alone. No mask, no bone on the nose or mouth. No tents, no camp, only the attacking army. No text, no lettering, no watermark, no border.
```

### Orda in marcia di notte

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/hammerfist-s1-orda-di-notte.webp" width="160">

- File: `08_La Battaglia Di Hammerfist/immagini/hammerfist-s1-orda-di-notte.webp`.
- Strumento: FLUX 3 Image Klein Base int8 (ComfyUI su Kaggle), 50 passi, CFG 4, seme 386, con Real-ESRGAN x4plus. Allegato: guida disegnata da noi, img2img 0,55.
- Ritocchi in locale: parapetto composto e una torre tolta a mano. Sì del DM: 31 dicembre 2026.
- Per la stampa: `hammerfist-s1-orda-di-notte-stampa.webp`, schiarita in locale (scelta del DM, 1° gennaio 2027); l'originale resta quello sopra.

```text
A cinematic epic fantasy matte painting, photorealistic oil painting quality, painted by hand with visible brushwork, like a great classical battle painting: atmospheric perspective, soft hazy edges in the distance, natural colour. The viewer stands high on a watchtower and looks far out. The lower half of the picture is empty land: the deep drop under the tower, a steep rocky slope with scrub, a wide bare meadow crossed by a thin winding track. No living thing in the lower half. The army is far away, about half a mile off, in the upper half of the picture: its front line starts at mid-height, the warriors are tiny silhouettes without visible faces, and the column goes on to the horizon. Night under a clear starry sky, very dark land. Far down the valley only countless tiny campfires of different sizes, in irregular clusters along a winding road, long gaps of darkness between them, a little drifting smoke lit from below. Nothing else can be seen: only the fires and the dark. Dark mountains behind.
```

Negativo:

```text
blurry, low quality, jpeg artifacts, deformed faces, extra limbs, duplicate figures, cloned identical soldiers, distorted hands, modern clothing, text, lettering, caption, watermark, signature, frame, border, tents, pavilion, video game screenshot, 3D render, CGI, low polygon, plastic figurines, toy soldiers, chess pieces, sparse small group, empty bare ground between the ranks, a few dozen soldiers, facing the viewer, marching toward the camera, column coming head-on, flat vector shapes, cartoon, paper cut-out, giants, ogres, two-headed monsters, catapults, siege towers, siege engines, rider on the dragon, saddle, emblems on banners, hand symbol, readable faces, large figures, large dragon, dragon, visible soldiers, moonlit army, warriors in the foreground, crowd at the bottom of the picture, large close faces
```

### Generale Grimjaw

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/generale-grimjaw.jpg" width="160"> <img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/generale-grimjaw-mezzo-busto.jpg" width="160">

- File: `08_La Battaglia Di Hammerfist/immagini/ritratti/generale-grimjaw.jpg` e `generale-grimjaw-mezzo-busto.jpg`, sorgente in `originali/`.
- Strumento: Google Gemini, app, modello non dichiarato. Seme: nessuno.
- Allegati alla generazione: il ritratto di Zog'tar, forse anche quello di Balvar.
- Ritocchi in locale: armatura portata quasi al nero, ritaglio 2:3 per il mezzo busto. Sì del DM: 31 dicembre 2026.
- Che cosa ha insegnato lo scarto: allegando Zog'tar, altro orco con la benda, Gemini ne ricopiava i tratti. Allegare solo Balvar.

Generazione:

```text
Create a character portrait.

CHARACTER: General Grimjaw, a huge orog warlord (a bigger, smarter, more disciplined kind of orc), about fifty, the general of an army. Grey-green skin, broad flat face, heavy brow, a long old scar running from the left eye down to the jaw, one lower tusk broken off short and the other whole, black hair pulled into a tight warrior braid. He is cold and intelligent, not a raging brute.
WEARS: black demonic full plate armour, blackened steel with sharp ridges and horn-like points on the shoulders, scratched by real battles; a heavy verdigris-green wool cloak over the shoulders; a plain iron signet ring on his bare right hand.
HOLDS: in his right hand a bastard sword, blade up and slightly across the body; thin grey smoke rises along the cutting edge, with only a dull ember glow in the steel, no flames. On his left arm a heavy dented steel shield, lowered, covering the left hand.
GESTURE: he has just stopped at the threshold and lifts his chin, looking down at the viewer as if he had already counted how many defenders are left.
PLACE: the broken stone gate of a dwarven cavern hall, rubble and dust, torches and the shapes of his guards behind him in the dark tunnel.

STYLE: use the attached portrait(s) ONLY as a reference for painting style, light and level of detail. Do not copy their face, race, clothes, weapons or pose. Dark, realistic fantasy oil painting, rich layered brushwork, no ink outline, no cartoon, no 3D render look. Deep black shadows, low-key lighting: warm orange firelight rims one side of the face and the metal edges, a faint cool light on the other side. Very fine detail in skin pores, scars, scratched metal, worn leather and stitching. The background is a real place, softly out of focus, never a plain backdrop.

FRAMING: vertical 2:3 portrait, one main character, seen from the waist or knees up, three-quarter view, eye-level camera, head and weapons not cut off at the top, face sharp and in the upper third.

ANATOMY AND CLEAN-UP: exactly two arms and two hands. Every visible hand has four fingers and one thumb, the thumb on the correct side, fingers really wrapped around what they hold. Eyes level and looking in the same direction. Weapons straight, whole and in one piece, nothing merging with the body or the armour. No text, letters, runes, watermark, signature or border.
```

Modifiche proposte, in ordine (quali siano state incollate tutte non è registrato):

```text
Edit this image. Keep the same face, expression, pose, framing, light, background and painting style. Change only this:
1. Cover the eye on the LEFT side of the picture with a plain black leather eyepatch, its strap running around the head under the hair. The other eye stays exactly as it is.
2. Remove the thin red scratches from the forehead and cheek. Add one deep, old, healed scar running from the ear on the left side of the picture, along the cheek, down to the chin.
3. Make all the armour blackened steel, almost black, with only thin worn edges catching the firelight. Same shapes, same horns, same scratches.
4. Remove the flames from the sword. Only thin grey smoke rises along the cutting edge, with a faint dull ember glow in the steel.
5. Remove every rune, letter and symbol from the blade: smooth, dark, plain metal.
Do not change anything else.
```

```text
Edit this image. Change only the arm, hand and shield on the RIGHT side of the picture; everything else stays identical.
1. The shield is strapped to his forearm with two thick leather straps, so the arm clearly carries its weight. Add short iron spikes on the face of the shield.
2. The hand comes out past the edge of the shield and is clearly visible. Three fingers are missing: only the thumb and the index finger remain, and the other three are short, old, healed stumps. This is intentional: do not restore the missing fingers.
Do not change anything else.
```

```text
Edit this image. Change only two small areas; everything else stays identical.
1. HAND ON THE RIGHT SIDE OF THE PICTURE, below the leather strap: keep the thumb and keep the long front finger that points down. Remove the two curled fingers behind it, on the left. In their place, and at the little finger, show short rounded stumps cut off at the knuckle, old and healed, with skin closed over them. The wooden inside of the shield is visible where the fingers were. The final hand has one thumb, one finger and three stumps. This is an old war wound: do not add fingers back.
2. FACE: remove the red cuts on the forehead and under the eyepatch. Add one single deep, pale, healed scar that starts just below the ear on the left side of the picture, crosses the cheek and the beard, and ends at the chin. No hair grows along the scar. Keep the eyepatch as it is.
Do not change the armour, sword, shield, light, background or framing.
```

Ripartenza in chat nuova:

```text
Edit the attached image. The left hand of the orc (right side of the picture, below the leather strap) must change: cut off the two curled fingers. Only the thumb and one finger remain, plus short healed stumps. The result must look clearly different from the original in that spot. Keep everything else.
```

```text
Edit the attached image. Add one long, deep, pale scar from the ear on the left side of the picture, across the cheek and beard, down to the chin. It must be clearly visible. Remove the red cuts near the eyepatch. Keep everything else.
```

### Guardia nera

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/guardia-nera.jpg" width="160"> <img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/guardia-nera-mezzo-busto.jpg" width="160">

- File: `08_La Battaglia Di Hammerfist/immagini/ritratti/guardia-nera.jpg` e `guardia-nera-mezzo-busto.jpg`, sorgente in `originali/`.
- Strumento: Gemini secondo il nome del lavoro del DM; il file arrivato non porta il manifesto del generatore. Seme: nessuno.
- Allegato: Balvar. Ritocchi in locale: armatura scurita, ritaglio per il mezzo busto. Sì del DM: 31 dicembre 2026.

Generazione:

```text
Create a character portrait.

CHARACTER: an orog of the Black Guard, personal bodyguard of an orc general. Dark charcoal-green skin, broad heavy face, flat nose, short tusks, low forehead, very thick neck, sides of the head shaved with a dark crest of hair on top. Silent and absolutely loyal: no anger on his face, only cold attention.
WEARS: complete full plate armour, matte black, heavy overlapping plates, dull and scratched, no decoration. On the centre of the breastplate a single open handprint painted in dried dark-red blood: one palm, four fingers and one thumb, slightly smeared at the edges.
HOLDS: one great double-bladed axe resting on his right shoulder; his bare right hand is closed around the haft at chest height. His left hand is bare, open and low at his side, palm turned back, telling the guards behind him to wait.
GESTURE: he fills a narrow passage with his body and blocks the way. He looks straight at the viewer.
PLACE: a narrow, rough rock tunnel under a mountain, wet stone walls close on both sides. Two more black-armoured guards are barely visible in the darkness behind him. One single torch burns low on the right side of the picture.
CAMERA AND COLOURS: seen slightly from below, body almost frontal, head slightly lowered, eyes half in shadow under the brow. Cold blue-grey darkness everywhere, with warm orange light only from the torch on the right.
DO NOT ADD: no eyepatch, no cloak, no scarf, no horns or spikes on the armour, no braid, no beard, no sword, no shield, no stone archway.

STYLE: use the attached portrait ONLY as a reference for painting style and level of detail. Do not copy its face, race, clothes, weapons or pose. Dark, realistic fantasy oil painting, rich layered brushwork, no ink outline, no cartoon, no 3D render look. Deep black shadows, low-key lighting. Very fine detail in skin pores, scars, scratched metal, worn leather and stitching. The background is a real place, softly out of focus.

FRAMING: vertical 2:3 portrait, one main character, seen from the knees up, the whole axe head inside the picture, nothing cut off at the top, face sharp and in the upper third.

ANATOMY AND CLEAN-UP: exactly two arms and two hands. Each visible hand has four fingers and one thumb, the thumb on the correct side, fingers really wrapped around the haft. Eyes level and looking in the same direction. The axe is straight, whole and in one piece, with one axe head only. Nothing merges with the body or the armour. No text, letters, runes, watermark, signature or border.
```

Modifiche facoltative (non è registrato se siano state usate):

```text
Edit this image. Change only the painted handprint on the breastplate: one single open human-shaped handprint in dried dark-red blood, one palm, exactly four fingers and one thumb, flat paint following the curve of the metal. Keep everything else identical.
```

```text
Edit this image. Change only the hands: each hand has exactly four fingers and one thumb. The right hand is closed around the axe haft, the left hand is open and relaxed. Keep everything else identical.
```

```text
Edit this image. Change only the axe: one straight dark wooden haft, one single head with two crescent blades, resting on his right shoulder, completely inside the picture. Keep everything else identical.
```

```text
Edit this image. Change only the head: a different, younger orog with a broader, heavier face, flat nose, short tusks, shaved sides and a short dark crest. No eyepatch, no braid, no beard, no scars across the eye. Keep everything else identical.
```

### Gorthak il Trifronte

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/gorthak-il-trifronte.jpg" width="160"> <img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/gorthak-il-trifronte-mezzo-busto.jpg" width="160">

- File: `08_La Battaglia Di Hammerfist/immagini/ritratti/gorthak-il-trifronte.jpg` e `gorthak-il-trifronte-mezzo-busto.jpg` (ritaglio 2:3 in locale, confermato dal DM il 31 dicembre 2026), sorgente in `originali/`.
- Strumento: Google Gemini, app, modello non dichiarato. Seme: nessuno. Allegato: Balvar.
- Ritocco in locale: pelle portata al grigio-bruno, perché Gemini l'aveva lasciata rosa. Sì del DM: 31 dicembre 2026.

Generazione:

```text
Create a character portrait.

CHARACTER: Gorthak, a gigantic three-headed ettin, taller than any hill giant. Exactly THREE heads side by side on one massive body, each with its own thick neck, all three complete, separate and fully visible. The head on the LEFT side of the picture roars with its mouth wide open. The MIDDLE head grins cruelly. The head on the RIGHT side is silent, mouth closed, watching sideways with worried eyes. They look like brothers, not copies. Coarse grey-brown skin, matted dark hair, broken yellow teeth, no tusks.
WEARS: a monstrous cuirass made of ten different suits of armour crudely welded together: every plate has a different shape, metal and age, with thick ugly weld seams. A few pieces are clearly small dwarven breastplates.
HOLDS: exactly two arms and two hands. Each bare hand grips one huge morning star: a dark wooden haft and one round spiked iron head.
GESTURE: he forces his way through a broken gate, one morning star raised, the other low, dust and splinters falling from his shoulders.
PLACE: the shattered main gate of a dwarven mountain fortress at dusk, broken beams, burning debris, a smoky orange sky behind him. Tiny soldiers near his knees show how enormous he is.
CAMERA AND COLOURS: seen from far below, his body fills the picture. Dirty orange light from the fires below, ash-grey smoke, cold shadows.
DO NOT ADD: no fourth head, no extra arms, no eyepatch, no cloak, no axe, no sword, no shield.

STYLE: use the attached portrait ONLY as a reference for painting style and level of detail. Do not copy its face, race, clothes, weapons or pose. Dark, realistic fantasy oil painting, rich layered brushwork, no ink outline, no cartoon, no 3D render look. Deep black shadows. Very fine detail in skin pores, scars, scratched metal and weld seams. The background is a real place, softly out of focus.

FRAMING: vertical 2:3 portrait, seen from the knees up, all three heads in the upper third with free space above them, both morning stars completely inside the picture.

ANATOMY AND CLEAN-UP: three heads, two arms, two hands. Each hand has four fingers and one thumb, really wrapped around the haft. In every face the two eyes are level. Weapons straight, whole and in one piece. No text, letters, runes, watermark, signature or border.
```

Modifiche chieste, in ordine:

```text
Edit this image. Keep the three heads in the same position with the same three expressions (left roaring, middle grinning, right silent and worried), and keep pose, armour, weapons, background and light identical. Change only this:
1. All the skin, on faces, neck, arms, hands and legs, becomes coarse, thick, grey-brown hide with warts, cracks and old scars. No pink human skin.
2. The three faces become monstrous giant faces, clearly NOT human: low sloping forehead, very heavy brow ridge, small deep-set yellowish eyes, wide flattened nose, huge jaw, thick lips, broken uneven yellow teeth. Beards thin, filthy and patchy.
Every face stays complete, with two level eyes.
```

```text
Edit this image. Change only the joints between the armour plates: remove all rings, laces and stitches. The plates are welded together with thick, lumpy, blackened weld seams, crude orc blacksmith work. Keep the same plates, the golden dwarven pieces and everything else identical.
```

Correzione del piede destro, che si perdeva nel fumo: fatta dal DM su Gemini, prompt di Jfs, non conservato. Poi la pelle è stata riportata al grigio-bruno in locale, con lo stesso ritocco.


### Sergente hobgoblin

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/sergente-hobgoblin.jpg" width="160"> <img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/sergente-hobgoblin-mezzo-busto.jpg" width="160">

- File: `08_La Battaglia Di Hammerfist/immagini/ritratti/sergente-hobgoblin.jpg` e `sergente-hobgoblin-mezzo-busto.jpg`, sorgente in `originali/`.
- Strumento: Google Gemini, app, modello non dichiarato. Seme: nessuno. Allegato: un ritratto dell'ARC-07, solo per lo stile (quale file non è registrato).
- Ritocco in locale: cicatrice resa vecchia e chiara; rimesso l'occhio sinistro chiuso della prima versione, che la modifica del fischietto aveva riaperto. Sì del DM: 31 dicembre 2026.

Generazione:

```text
Create a character portrait.

CHARACTER: a veteran hobgoblin sergeant, lean and hard, orange-brown skin, flat nose, pointed ears, small lower fangs, a thick old scar that closes one eye completely (the LEFT eye is shut under the scar; the right eye is sharp and alive). He looks like someone who keeps his line standing by voice alone.
WEARS: well-kept full plate armour of dark steel with dull red cloth beneath, a plain steel helmet with NO crest and an open face; around his neck, on a leather cord, a small whistle carved from bone, clearly visible on the breastplate.
HOLDS: a longsword held low in the right hand; the left hand bare, raising the bone whistle toward his mouth.
GESTURE: he turns his head back toward his men, about to blow the signal.
PLACE: a siege line at night, a wall of shields and spears behind him, torches, smoke, a mountain fortress far away.
DIFFERENT FROM THE OTHER PORTRAITS: a lean hobgoblin, NOT an orc: orange-brown skin, narrow face, no big tusks. Body in profile, head turned back over the shoulder. Open air at night, no archway. No cloth eyepatch: the closed eye is visible, sealed by the scar. Colour mood: deep blue night, small warm torches far away.

STYLE: use the attached portrait(s) ONLY as a reference for painting style, light and level of detail. Do not copy their face, race, clothes, weapons or pose. Do not reuse any figure from earlier images in this chat. Dark, realistic fantasy oil painting, rich layered brushwork, no ink outline, no cartoon, no 3D render look. Deep black shadows, low-key lighting, light sources and colours as described above. Very fine detail in skin pores, scars, scratched metal, worn leather and stitching. The background is a real place, softly out of focus, never a plain backdrop.

FRAMING: vertical 2:3 portrait, one main character, seen from the waist or knees up, pose and camera as described above, head and weapons not cut off at the top, face sharp and in the upper third.

ANATOMY AND CLEAN-UP: exactly two arms and two hands. Every visible hand has four fingers and one thumb, the thumb on the correct side, fingers really wrapped around what they hold. Eyes level and looking in the same direction. Weapons straight, whole and in one piece, nothing merging with the body or the armour. No text, letters, runes, watermark, signature or border.
```

Modifica chiesta:

```text
Edit this image. Change only the whistle: make it a small, rough whistle carved from a hollow bird bone, a simple slightly curved tube with one small hole, ivory and worn. Keep the hand, fingers, cord and everything else exactly the same.
```

### Capitano hobgoblin

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/capitano-hobgoblin.jpg" width="160"> <img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/capitano-hobgoblin-mezzo-busto.jpg" width="160">

- File: `08_La Battaglia Di Hammerfist/immagini/ritratti/capitano-hobgoblin.jpg` e `capitano-hobgoblin-mezzo-busto.jpg` (ritaglio 4:5 in locale, scelto dal DM il 31 dicembre 2026), sorgente in `originali/`.
- Strumento: Google Gemini, app, modello non dichiarato. Seme: nessuno.
- Ritocco in locale: riflessi dell'armatura abbassati. Sì del DM: 31 dicembre 2026.

Generazione:

```text
Create a character portrait.

CHARACTER: a hobgoblin captain who takes command after his general has fallen. Older, orange-brown skin, greying dark hair tied back, pointed ears, tired clever eyes. Not a coward: a professional who has decided to bring his men home.
WEARS: complete full plate armour, dark steel, dust-covered and dented, a torn dull-red officer's sash.
HOLDS: a longsword pointed down in the left hand; the right hand bare, raised open at head height, palm forward, the silent order to stop and fall back.
GESTURE: his body faces the viewer but his head and eyes turn back over his shoulder toward the way out.
PLACE: a great dwarven cavern with a distant glowing altar at one side and the broken gate behind him, his soldiers withdrawing in good order by torchlight.
DIFFERENT FROM THE OTHER PORTRAITS: an ageing hobgoblin, NOT an orc: orange-brown skin, lined face, bare head, no big tusks, no eyepatch. Wide space around him, the figure on one side of the picture. Colour mood: pale golden light from the distant altar on one side, darkness on the other.

STYLE: use the attached portrait(s) ONLY as a reference for painting style, light and level of detail. Do not copy their face, race, clothes, weapons or pose. Do not reuse any figure from earlier images in this chat. Dark, realistic fantasy oil painting, rich layered brushwork, no ink outline, no cartoon, no 3D render look. Deep black shadows, low-key lighting, light sources and colours as described above. Very fine detail in skin pores, scars, scratched metal, worn leather and stitching. The background is a real place, softly out of focus, never a plain backdrop.

FRAMING: vertical 2:3 portrait, one main character, seen from the waist or knees up, pose and camera as described above, head and weapons not cut off at the top, face sharp and in the upper third.

ANATOMY AND CLEAN-UP: exactly two arms and two hands. Every visible hand has four fingers and one thumb, the thumb on the correct side, fingers really wrapped around what they hold. Eyes level and looking in the same direction. Weapons straight, whole and in one piece, nothing merging with the body or the armour. No text, letters, runes, watermark, signature or border.
```

Modifica chiesta:

```text
Edit this image. Change only the mouth and beard: add two small lower fangs, short and worn, just visible over the upper lip, and remove the beard and sideburns so the face is clean and lined. Keep the eyes, hair, expression, hands, sword, armour and background exactly the same.
```

### Orco berserk

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/orco-berserk.jpg" width="160"> <img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/orco-berserk-mezzo-busto.jpg" width="160">

- File: `08_La Battaglia Di Hammerfist/immagini/ritratti/orco-berserk.jpg` e `orco-berserk-mezzo-busto.jpg`, sorgente in `originali/`.
- Strumento: Google Gemini, app, modello non dichiarato. Seme: nessuno.
- Ritocco in locale: tolta una linguetta di cuoio accanto alla mano sinistra, che sembrava un dito in più. Sì del DM: 31 dicembre 2026.

Generazione:

```text
Create a character portrait.

CHARACTER: an orc berserker, massive and lean from days of siege, grey-green skin entirely smeared with pale ash, cracked by sweat, dark streaks around the eyes, large lower tusks, wild black hair. A half-closed cut on the shoulder and a dirty bandage on the forearm: already wounded, and he does not care.
WEARS: old studded leather armour, belts, scraps of fur; no helmet.
HOLDS: one great axe with both bare hands, the haft across his chest, hands well apart.
GESTURE: he is shouting the name of his dead chief, mouth wide open, tendons tense in the neck; grief as much as fury.
PLACE: a smoky breach in a dwarven wall, flames and ash in the air, other ash-painted orcs charging behind him, out of focus.
DIFFERENT FROM THE OTHER PORTRAITS: lean and wild, almost no metal on him, no plate armour, no cloak, no eyepatch. Diagonal, unbalanced pose, close to the viewer, everything in motion. Colour mood: pale ash grey against bright fire.

STYLE: use the attached portrait(s) ONLY as a reference for painting style, light and level of detail. Do not copy their face, race, clothes, weapons or pose. Do not reuse any figure from earlier images in this chat. Dark, realistic fantasy oil painting, rich layered brushwork, no ink outline, no cartoon, no 3D render look. Deep black shadows, low-key lighting, light sources and colours as described above. Very fine detail in skin pores, scars, scratched metal, worn leather and stitching. The background is a real place, softly out of focus, never a plain backdrop.

FRAMING: vertical 2:3 portrait, one main character, seen from the waist or knees up, pose and camera as described above, head and weapons not cut off at the top, face sharp and in the upper third.

ANATOMY AND CLEAN-UP: exactly two arms and two hands. Every visible hand has four fingers and one thumb, the thumb on the correct side, fingers really wrapped around what they hold. Eyes level and looking in the same direction. Weapons straight, whole and in one piece, nothing merging with the body or the armour. No text, letters, runes, watermark, signature or border.
```

Modifica chiesta:

```text
Edit this image. Add a torn, old studded leather jerkin over his chest and belly, open at the shoulders so the wound and the ash-covered arms stay visible. Keep the face, hands, axe, bandage, pose and background exactly the same.
```

### Bugbear assassino

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/bugbear-assassino.jpg" width="160"> <img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/bugbear-assassino-mezzo-busto.jpg" width="160">

- File: `08_La Battaglia Di Hammerfist/immagini/ritratti/bugbear-assassino.jpg` e `bugbear-assassino-mezzo-busto.jpg`, sorgente in `originali/`.
- Strumento: Google Gemini, app, modello non dichiarato. Seme: nessuno.
- Ritocchi in locale: nessuno sul ritratto; ritaglio 2:3 per il mezzo busto. Sì del DM: 31 dicembre 2026.
- Differenza dal prompt: tiene la stella del mattino con la sinistra. La scheda non dice la mano.

Generazione:

```text
Create a character portrait.

CHARACTER: a bugbear assassin, very large, covered in coarse reddish-brown fur, wide flat nose, long pointed ears, yellow eyes with a calm, patient look. For his size he is frighteningly quiet.
WEARS: dark, oiled studded leather armour that does not shine, a plain cloth headband across the forehead, three short javelins in a quiver behind the shoulder.
HOLDS: one morning star held low and close to the body in the right hand, its head darkened with soot; the left hand rests flat on the rock wall.
GESTURE: he comes out from behind a rock corner, half his body still in black shadow, his eyes already on the target.
PLACE: a side passage of a dwarven mine, a single lantern far down the corridor, the small shape of an unaware sentry in its light.
DIFFERENT FROM THE OTHER PORTRAITS: covered in fur, NOT an orc, no tusks, no plate armour, no eyepatch. Half of the picture is black rock; he emerges from one edge of the frame. Colour mood: near darkness, one small yellow lantern far away.

STYLE: use the attached portrait(s) ONLY as a reference for painting style, light and level of detail. Do not copy their face, race, clothes, weapons or pose. Do not reuse any figure from earlier images in this chat. Dark, realistic fantasy oil painting, rich layered brushwork, no ink outline, no cartoon, no 3D render look. Deep black shadows, low-key lighting, light sources and colours as described above. Very fine detail in skin pores, scars, scratched metal, worn leather and stitching. The background is a real place, softly out of focus, never a plain backdrop.

FRAMING: vertical 2:3 portrait, one main character, seen from the waist or knees up, pose and camera as described above, head and weapons not cut off at the top, face sharp and in the upper third.

ANATOMY AND CLEAN-UP: exactly two arms and two hands. Every visible hand has four fingers and one thumb, the thumb on the correct side, fingers really wrapped around what they hold. Eyes level and looking in the same direction. Weapons straight, whole and in one piece, nothing merging with the body or the armour. No text, letters, runes, watermark, signature or border.
```

### Orda in marcia di giorno

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/hammerfist-s1-orda-di-giorno.webp" width="320">

- File: `08_La Battaglia Di Hammerfist/immagini/hammerfist-s1-orda-di-giorno.webp`, le due basi in `originali/`.
- Strumento: Google Gemini, app, modello non dichiarato (lo dice il manifesto C2PA delle basi). Seme: nessuno.
- Ritocco in locale: composizione delle due basi, descritta in `PROVENIENZA.txt`. Sì del DM: 31 dicembre 2026.
- Prompt di partenza: non conservato.

### Pregenerati, gli Eroi di Hammerfist

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/borin-giuraferro.jpg" width="240"> Borin Giuraferro

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/dara-occhiolesto.jpg" width="240"> Dara Occhiolesto

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/harbek-runaforte.jpg" width="240"> Harbek Runaforte

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/nala-cantapietre.jpg" width="240"> Nala Cantapietre

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/ragnhild-mantoferro.jpg" width="240"> Ragnhild Mantoferro

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/yrsa-portastendardo.jpg" width="240"> Yrsa Portastendardo

- File: `08_La Battaglia Di Hammerfist/immagini/ritratti/`, uno per pregenerato, byte per byte come ricevuti.
- Strumento: Google Gemini; modello non dichiarato. Prompt: non conservati. Seme: nessuno. Caricati dal DM il 30 novembre 2026.
- Sì del DM all'ingresso nel repo: 31 dicembre 2026.
- Difetti noti, accettati: rune decorative senza significato su armi, scudi e vesti (Borin, Harbek, Ragnhild); la corda dell'arco di Dara è disegnata in modo ambiguo.

### Dana Forgiapietra

<img src="../../08_La%20Battaglia%20Di%20Hammerfist/immagini/ritratti/dana-forgiapietra.jpg" width="240"> Dana Forgiapietra

Prompt, con allegato solo il ritratto di Balvar:

```text
Create a character portrait.

CHARACTER: a very old dwarf woman, high priestess of a mountain fortress. Short and sturdy, with real dwarven proportions, broad shoulders, no beard. A deeply wrinkled, wise face, tired but unbroken eyes. White hair in thick braids, held by small golden clasps shaped like a hammer and an anvil.
WEARS: full dwarven plate armour, dented and scratched, under a long cream and dark blue temple robe, open at the front, its hem torn and dusty.
HOLDS: a heavy one-handed warhammer in the right hand, lowered at her side, head down, with a few golden sparks drifting around it. The left hand is open, palm up, with a soft warm golden light resting in it. Both hands and wrists are stained with the blood of the wounded she has been healing, not gory.
GESTURE: she has just risen from beside a wounded soldier and turns toward us, ready to go to the next one.
PLACE: a stone temple hall used as a field hospital at night, during a siege: blurred wounded dwarves on straw beds behind her, a great stone anvil altar in the far background, a few candles.
DIFFERENT FROM THE OTHER PORTRAITS: a dwarf, NOT a human. No helmet, no shield, no forge fire. Colour mood: cream, dark blue and grey stone, the golden light in her palm is the strongest light and falls on her face from below.

STYLE: use the attached portrait(s) ONLY as a reference for painting style, light and level of detail. Do not copy their face, race, clothes, weapons or pose. Do not reuse any figure from earlier images in this chat. Dark, realistic fantasy oil painting, rich layered brushwork, no ink outline, no cartoon, no 3D render look. Deep black shadows, low-key lighting, light sources and colours as described above. Very fine detail in skin pores, scars, scratched metal, worn leather and stitching. The background is a real place, softly out of focus, never a plain backdrop.

FRAMING: vertical 2:3 portrait, one main character, seen from the waist or knees up, pose and camera as described above, head and weapons not cut off at the top, face sharp and in the upper third.

ANATOMY AND CLEAN-UP: exactly two arms and two hands. Every visible hand has four fingers and one thumb, the thumb on the correct side, fingers really wrapped around what they hold. Eyes level and looking in the same direction. Weapons straight, whole and in one piece, nothing merging with the body or the armour. No text, letters, runes, watermark, signature or border.
```

Modifica sulla stessa immagine, per la veste:

```text
Edit this image. Change only the robe: she wears a long dark blue and cream temple robe OVER the plate armour, open at the front so the breastplate still shows, sleeves torn at the elbows. Keep her face, braids, hands, hammer, golden light and background exactly the same.
```

- File: `08_La Battaglia Di Hammerfist/immagini/ritratti/dana-forgiapietra.jpg`, sorgenti `dana-forgiapietra-gemini-1.jpg` e `-2.jpg` in `originali/`.
- Strumento: Google Gemini; modello non dichiarato. Seme: nessuno. Adottata la seconda immagine.
- Ritocco dopo Gemini: la sola figura incappucciata in fondo a sinistra, ripresa dalla prima versione.
- Sì del DM: 31 dicembre 2026, «adotta».
- Differenze dal prompt: i fermagli delle trecce non hanno forma di martello e incudine; il sangue si vede su una mano sola.

## Stand-alone, Il Drappo di Tarsilia

I prompt stanno in [PROMPT-RITRATTI-E-TAVOLE.md](../../10-stand-alone/Il-Drappo-di-Tarsilia/ALLEGATI/immagini/PROMPT-RITRATTI-E-TAVOLE.md).
