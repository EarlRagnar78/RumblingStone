import random
def run(ca, x, shaken=True, buio=False, fuoco=0, cd=21, dice=15, n=40000, seed=1, sfoca=False, cercanti=0, rifl=6):
    r=random.Random(seed); dead=0
    for _ in range(n):
        hp=104
        if fuoco:
            d=sum(r.randint(1,6) for _ in range(dice))
            if r.randint(1,20)+rifl>=cd: d//=2
            hp-=d
        frecce=cercanti
        for rd in range(5):
            for b in (17,17,12,7):
                if shaken: b-=2
                ignora=frecce>0
                frecce-=1
                if (buio or sfoca) and not ignora and r.random()<0.2: continue
                t=r.randint(1,20)
                cr=ca[rd] if isinstance(ca,tuple) else ca
                if t==1 or (t!=20 and t+b<cr): continue
                d=r.randint(1,8)+x
                if t==20:
                    c=r.randint(1,20)
                    if c+b>=cr: d+=2*x+r.randint(1,8)+r.randint(1,8)
                hp-=d
        dead+=hp<=0
    return 100*dead/n

# DEF-2 Scena 6, «Oppure il cavaliere»: Dara scossa, cinque round prima della carica.
# Arco 1d8+6 (ricavato: con CA 23 ridà i 53 e 24 su 100 del testo), colpo infuocato 12d6, CD 21.
if __name__ == "__main__":
    # A: 21 sempre. C: lo scudo (23) fino al round 5, poi lasciato cadere.
    casi = {"23": 23, "A, 21": 21, "C, Dara tira prima di lui": 23,
            "C, lui lascia lo scudo prima che tiri al round 5": (23, 23, 23, 23, 21)}
    for nome, ca in casi.items():
        print(nome, [round(run(ca, 6, buio=b, fuoco=f, dice=12)) for f in (0, 1) for b in (False, True)])

    # E: in sella niente scudo, pelle coriacea (+2) e sfocatura, Riflessi +7: CA 23.
    for k in (0, 5):
        print("E frecce ricercanti", k, [round(run(23, 6, sfoca=True, cercanti=k, fuoco=f, dice=12, rifl=7)) for f in (0, 1)])

    # Ragnhild (DEF-2): ritardata 13d6 CD 26 e rapida 10d6 CD 22 al round 1, rapida dopo.
    for rifl in (6, 7):
        r = random.Random(3); n = 100000; g1 = g2 = h1 = h2 = tot = 0
        palla = lambda d, cd: (lambda x: x // 2 if r.randint(1, 20) + rifl >= cd and True else x)(sum(r.randint(1, 6) for _ in range(d)))
        for _ in range(n):
            a = palla(13, 26) + palla(10, 22); f = palla(12, 21); b = palla(10, 22)
            tot += a; g2 += a + b >= 104; h1 += a + f >= 104; h2 += a + f + b >= 104
        print("palle, Riflessi", rifl, "media r1", round(tot / n), "giù r2", round(100 * g2 / n),
              "con colpo: r1", round(100 * h1 / n), "r2", round(100 * h2 / n))
