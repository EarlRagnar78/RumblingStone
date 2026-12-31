# SALITA: I QUATTRO FOGLI (VERSIONE SPECCHIATA)

> **Stato**: bozza approvata dal DM, versione specchiata: parete a est, vuoto a ovest.
> Scala 1,5 m a quadretto, griglia 20 × 25. Ogni foglio è generato dal suo contratto JSON in
> `sentiero-specchio/` (`compile_map_json.py`). Le curve sono a scaletta: il renderer
> non disegna curve: le pendenze sono a gradini di quadretto.

---

## SALITA FOGLIO 1 DI 4 (specchiata)

# SALITA FOGLIO 1 DI 4: parete a est, vuoto a ovest

**Dimensioni**: 30 m × 37,5 m (20 colonne × 25 righe, scala 1,5 m/quadretto)  
**Origine**: generata da `scripts/compile_map_json.py` (contratto JSON → griglia; non modificare la griglia a mano, rigenerala dal JSON)  
**SVG**: rigenerare con `python3 scripts/render_map_svg.py <questo-file>.md`  
**VTT**: esportare con `python3 scripts/export_uvtt.py <questo-file>.md`

## Griglia

```
SALITA FOGLIO 1 DI 4: parete a est, vuoto a ovest
COLONNE:  A B C D E F G H I J K L M N O P Q R S T
01 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
02 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
03 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
04 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🪝 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰
05 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ ⛰ ⛰ 🟫 🟫 🟫 🟫 🟫 ⛰ ⛰
06 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ ⛰ ⛰ 🟫 🟫 🟫 ⛰
07 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ ⛰ 🟫 🟫 🟫
08 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 ⛰
09 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰
10 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰
11 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰
12 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 🟤 🟤 🟤 ⬇ 🟤
13 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
14 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
15 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 🟫 🕳 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
16 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
17 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
18 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
19 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
20 🌫 🌫 ⛰ 🟫 🟫 🟫 🟤 🟤 🟤 🟤 🟤 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
21 🌫 🌫 🟫 🟫 🟫 🟤 🟤 🟤 🟤 🪨 🟤 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
22 🌫 🌫 🟫 🟫 🟫 🟤 🟤 🟤 🟤 🟤 🟤 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
23 🌫 🌫 ⛰ 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
24 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 🟫 🟫 🔵 🔵 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
25 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 🔵 🔵 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
LEGENDA · 🪝 appiglio A1

@north N
@tipo tattica esterno
@luogo Salita di Hammerfist, versante del sentiero
@dislivello +15 m ; ciglio del foglio, da +0 a +15 m
@curva +15 m ; R2
@curva +0 m ; R24
@nome 🕳 ; nicchia N1
@nome ⬇ ; fenditura F1
@nome 🪨 ; masso (spiazzo S1, frana, sperone)
@nome 🟤 ; riparo percorribile
@mark 1 ; J24 ; Borin
@mark 2 ; K24 ; Harbek
@mark 3 ; J25 ; Dara
@mark 4 ; K25 ; Nala
@path Giro della pattuglia ; K1 L3 Q5 Q9 M12 J16 F19 E23 ; #c81d25
```

### 🌍 AMBIENTE (cosa impone il terreno — regole, non prosa)

| Elemento | Dove (coord.) | Effetto meccanico 3.5 |
|---|---|---|
| Luce | … | [luce/oscurità, scurovisione a X m] |
| Terreno | … | [difficile ×2, copertura +4 CA, occultamento 20%…] |

### ⚔️ TATTICHE (come si comportano i nemici — round per round)

**Forze in campo** (astrazione per unità — un blocco = un'unità, non un token per creatura):

| Fazione | Unità | Token | Q.tà | GS/EL | Area (coord.) |
|---|---|---|---|---|---|
| — | Borin | 🔵 | 1 | — | J24 |
| — | Harbek | 🔵 | 1 | — | K24 |
| — | Dara | 🔵 | 1 | — | J25 |
| — | Nala | 🔵 | 1 | — | K25 |

- Foglio 1, da +0 a +15 m. La pattuglia di tre goblin su worg scende e risale su questo foglio.
- Vie di fuga, salendo: S1 (riga 21), N1 (riga 16), F1 (colonna O, riga 10), A1 (colonna F, riga 6). F1 copre tutti e quattro senza Nascondersi.
- Caduta: 3 m 1d6, 6 m 2d6, 12 m 4d6. Chi è scoperto passa all allarme e alla spinta del worg.

### 🔄 EVOLUZIONE (come cambia la mappa — stati, non copione)

| Stato | Trigger | Cosa cambia sulla griglia | Effetto meccanico |
|---|---|---|---|
| A (iniziale) | — | com'è disegnata | — |
| pattuglia in vista | fiuto entro 9 m o gruppo visto | invariata | allarme: i goblin sbarrano la cengia e tirano con l arco |
| spinta del worg | worg adiacente | A1 o F1 | Forza contrapposta, +3 (in carica +5); esce chi è sul quadretto esterno |

> Gli stati sono **esiti aperti** (D13): il trigger è dei dadi e delle scelte dei PG, mai del copione.

---

## SALITA FOGLIO 2 DI 4 (specchiata)

# SALITA FOGLIO 2 DI 4: parete a est, vuoto a ovest

**Dimensioni**: 30 m × 37,5 m (20 colonne × 25 righe, scala 1,5 m/quadretto)  
**Origine**: generata da `scripts/compile_map_json.py` (contratto JSON → griglia; non modificare la griglia a mano, rigenerala dal JSON)  
**SVG**: rigenerare con `python3 scripts/render_map_svg.py <questo-file>.md`  
**VTT**: esportare con `python3 scripts/export_uvtt.py <questo-file>.md`

## Griglia

```
SALITA FOGLIO 2 DI 4: parete a est, vuoto a ovest
COLONNE:  A B C D E F G H I J K L M N O P Q R S T
01 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
02 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
03 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
04 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🪝 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
05 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
06 🌫 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
07 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
08 🌫 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
09 🌫 🌫 🌫 🟫 🟫 🟫 🟤 🟤 🟤 🟤 🟤 🟤 🟤 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
10 🌫 🌫 🌫 🟫 🟫 🟫 🟤 🟤 🟤 🟤 🟤 🪨 🟤 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
11 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 🟤 🟤 🟤 🟤 🟤 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
12 🌫 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
13 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
14 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
15 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
16 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ ⛰ 🟫 🪨 🟫 🟤 🟤 🟤 ⬇ 🟤 ⛰
17 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ ⛰ ⛰ 🟫 🪨 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
18 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ ⛰ 🟫 🟫 🪨 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
19 🌫 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
20 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
21 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
22 🌫 🌫 🌫 🟫 🟫 🟫 🕳 🟤 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
23 🌫 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
24 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
25 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
LEGENDA · 🪝 appiglio A2

@north N
@tipo tattica esterno
@luogo Salita di Hammerfist, versante del sentiero
@dislivello +30 m ; ciglio del foglio, da +15 a +30 m
@curva +30 m ; R2
@curva +15 m ; R24
@nome 🕳 ; nicchia N2
@nome ⬇ ; fenditura F2
@nome 🪨 ; masso (spiazzo S2, frana, sperone)
@nome 🟤 ; riparo percorribile
@path Giro della pattuglia ; K1 I5 F9 I12 M15 I19 F22 J25 ; #c81d25
```

### 🌍 AMBIENTE (cosa impone il terreno — regole, non prosa)

| Elemento | Dove (coord.) | Effetto meccanico 3.5 |
|---|---|---|
| Luce | … | [luce/oscurità, scurovisione a X m] |
| Terreno | … | [difficile ×2, copertura +4 CA, occultamento 20%…] |

### ⚔️ TATTICHE (come si comportano i nemici — round per round)

- Foglio 2, da +15 a +30 m. Caduta massi sul tratto F14-H17, dove il gomito sporge sul vuoto.
- Vie di fuga: prima dei massi N2 (riga 19); dopo F2 (colonna O, riga 13), S2 (colonna O, riga 7), A2 (colonna F, riga 4).
- Sul tratto: Riflessi CD 15, fallita 3d6 e spinta oltre il ciglio (presa CD 20). Caduta: 18 m 6d6, 21 m 7d6, 30 m 10d6.

### 🔄 EVOLUZIONE (come cambia la mappa — stati, non copione)

| Stato | Trigger | Cosa cambia sulla griglia | Effetto meccanico |
|---|---|---|---|
| A (iniziale) | — | com'è disegnata | — |
| caduta massi | corsa sul tratto o rumore forte; i worg al passo no | F14-H17 sul tratto | Riflessi CD 15 per scansarsi; fallita 3d6 e spinta |
| pattuglia distratta | fragore dei massi | invariata | +5 a Muoversi Silenziosamente per un round |

> Gli stati sono **esiti aperti** (D13): il trigger è dei dadi e delle scelte dei PG, mai del copione.

---

## SALITA FOGLIO 3 DI 4 (specchiata)

# SALITA FOGLIO 3 DI 4: parete a est, vuoto a ovest

**Dimensioni**: 30 m × 37,5 m (20 colonne × 25 righe, scala 1,5 m/quadretto)  
**Origine**: generata da `scripts/compile_map_json.py` (contratto JSON → griglia; non modificare la griglia a mano, rigenerala dal JSON)  
**SVG**: rigenerare con `python3 scripts/render_map_svg.py <questo-file>.md`  
**VTT**: esportare con `python3 scripts/export_uvtt.py <questo-file>.md`

## Griglia

```
SALITA FOGLIO 3 DI 4: parete a est, vuoto a ovest
COLONNE:  A B C D E F G H I J K L M N O P Q R S T
01 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
02 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟤 🟤 🟤 🟤 🟤 🟤 🟤 ⛰ ⛰ ⛰
03 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 🟤 🟤 🟤 🟤 🪨 🟤 ⛰ ⛰ ⛰
04 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 🟤 🟤 🟤 🟤 🟤 ⛰ ⛰ ⛰
05 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
06 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
07 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 🟫 🟤 🟤 🟤 ⬇ 🟤 ⛰ ⛰ ⛰ ⛰ ⛰
08 🌫 🌫 🌫 🌫 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
09 🌫 🌫 🌫 🌫 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
10 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
11 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
12 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌉 🌉 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫
13 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌉 🌉 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫
14 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌉 🌉 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫
15 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌉 🌉 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫
16 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
17 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
18 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
19 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
20 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
21 🌫 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
22 🌫 🌫 🌫 🌫 🟫 🟫 🟫 🕳 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
23 🌫 🌫 🌫 🌫 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
24 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🪝 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
25 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
LEGENDA · 🪝 appiglio A3

@north N
@tipo tattica esterno
@luogo Salita di Hammerfist, versante del sentiero
@dislivello +45 m ; ciglio del foglio, da +30 a +45 m
@curva +45 m ; R2
@curva +30 m ; R24
@nome 🕳 ; nicchia N3
@nome ⬇ ; fenditura F3
@nome 🪨 ; masso (spiazzo S3, frana, sperone)
@nome 🟤 ; riparo percorribile
@path Giro della pattuglia ; K1 K5 G8 J12 J17 G20 H24 ; #c81d25
```

### 🌍 AMBIENTE (cosa impone il terreno — regole, non prosa)

| Elemento | Dove (coord.) | Effetto meccanico 3.5 |
|---|---|---|
| Luce | … | [luce/oscurità, scurovisione a X m] |
| Terreno | … | [difficile ×2, copertura +4 CA, occultamento 20%…] |

### ⚔️ TATTICHE (come si comportano i nemici — round per round)

- Foglio 3, da +30 a +45 m. Il ponte 3 x 6 m sul canalone, il tratto più scoperto.
- Camminando non si tira niente. Di corsa Equilibrio CD 12; fallita di 5 o più si scivola (presa CD 15).
- Caduta dal ponte 12d6 (36 m). Sul resto del foglio 33 m 11d6, 39 m 13d6, 42 m 14d6.

### 🔄 EVOLUZIONE (come cambia la mappa — stati, non copione)

| Stato | Trigger | Cosa cambia sulla griglia | Effetto meccanico |
|---|---|---|---|
| A (iniziale) | — | com'è disegnata | — |
| ponte di corsa | chi corre sul ponte | ponte L12-M15 | Equilibrio CD 12; fallita di 5 o più scivola |
| caduta dal ponte | scivolata non presa | canalone | 12d6, il canalone arriva al fondo |

> Gli stati sono **esiti aperti** (D13): il trigger è dei dadi e delle scelte dei PG, mai del copione.

---

## SALITA FOGLIO 4 DI 4 (specchiata)

# SALITA FOGLIO 4 DI 4: parete a est, vuoto a ovest

**Dimensioni**: 30 m × 37,5 m (20 colonne × 25 righe, scala 1,5 m/quadretto)  
**Origine**: generata da `scripts/compile_map_json.py` (contratto JSON → griglia; non modificare la griglia a mano, rigenerala dal JSON)  
**SVG**: rigenerare con `python3 scripts/render_map_svg.py <questo-file>.md`  
**VTT**: esportare con `python3 scripts/export_uvtt.py <questo-file>.md`

## Griglia

```
SALITA FOGLIO 4 DI 4: parete a est, vuoto a ovest
COLONNE:  A B C D E F G H I J K L M N O P Q R S T
01 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
02 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
03 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
04 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
05 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🟫 🔴 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
06 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🔴 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
07 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🔴 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
08 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
09 🌫 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 🟤 🟤 🟤 🟤 🟤 🟤 ⛰ ⛰
10 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🪨 🟫 🟫 🟫 🟫 🟤 🟤 🟤 🪨 🟤 ⛰ ⛰
11 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 🟤 🟤 🟤 🟤 🟤 🟤 ⛰ ⛰
12 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
13 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
14 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 🟤 🟤 🟤 ⬇ 🟤 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
15 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
16 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
17 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
18 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ ⛰ 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
19 🌫 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 🕳 🟤 🟤 ⛰ ⛰ ⛰ ⛰ ⛰
20 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ ⛰ 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
21 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
22 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
23 🌫 🌫 🌫 🌫 🌫 🟫 🪝 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
24 🌫 🌫 🌫 🌫 🌫 🟫 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
25 🌫 🌫 🌫 🌫 🌫 🌫 ⛰ 🟫 🟫 🟫 🟫 ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰ ⛰
LEGENDA · 🪝 appiglio A4

@north N
@tipo tattica esterno
@luogo Salita di Hammerfist, versante del sentiero
@dislivello +60 m ; ciglio del foglio, da +45 a +60 m
@curva +60 m ; R2
@curva +45 m ; R24
@nome 🕳 ; nicchia N4
@nome ⬇ ; fenditura F4
@nome 🪨 ; masso (spiazzo S4, frana, sperone)
@nome 🟤 ; riparo percorribile
@mark 1 ; I5 ; goblin su worg
@mark 2 ; I6 ; goblin su worg
@mark 3 ; J7 ; goblin su worg
@path Giro della pattuglia ; K1 I5 K10 H15 J20 J25 ; #c81d25
```

### 🌍 AMBIENTE (cosa impone il terreno — regole, non prosa)

| Elemento | Dove (coord.) | Effetto meccanico 3.5 |
|---|---|---|
| Luce | … | [luce/oscurità, scurovisione a X m] |
| Terreno | … | [difficile ×2, copertura +4 CA, occultamento 20%…] |

### ⚔️ TATTICHE (come si comportano i nemici — round per round)

**Forze in campo** (astrazione per unità — un blocco = un'unità, non un token per creatura):

| Fazione | Unità | Token | Q.tà | GS/EL | Area (coord.) |
|---|---|---|---|---|---|
| — | goblin su worg | 🔴 | 1 | — | I5 |
| — | goblin su worg | 🔴 | 1 | — | I6 |
| — | goblin su worg | 🔴 | 1 | — | J7 |

- Foglio 4, da +45 a +60 m. Il vento da nord, con raffiche di Forza 15.
- Una raffica ogni 1d4+1 round. Fallita di 5 o più: il vento porta oltre il ciglio (Riflessi CD 20). Al preavviso chi si aggrappa alla parete non tira.
- Caduta: 48 m 16d6, 54 m 18d6, 60 m 20d6. Il torrione è in cima.

### 🔄 EVOLUZIONE (come cambia la mappa — stati, non copione)

| Stato | Trigger | Cosa cambia sulla griglia | Effetto meccanico |
|---|---|---|---|
| A (iniziale) | — | com'è disegnata | — |
| raffica | 1d4+1 round dalla precedente | ciglio del foglio | Forza CD 15; fallita di 5 o più oltre il ciglio, Riflessi CD 20 (regola di casa RC-003) |
| pattuglia in vista | fiuto entro 4,5 m o 18 m | invariata | allarme e corno del capo al primo turno libero |

> Gli stati sono **esiti aperti** (D13): il trigger è dei dadi e delle scelte dei PG, mai del copione.
