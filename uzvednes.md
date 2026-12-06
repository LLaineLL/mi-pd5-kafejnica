# Uzvedņu veidnes

Trīs atkārtoti izmantojamas veidnes darbam ar MI aģentu. Nokopē veidni un aizvieto
visus laukus `<...>` ar savu tekstu. Pirms nosūtīšanas pārbaudi, ka neviens lauks nav
palicis neaizpildīts: aģents tad nezinās, ko darīt.

---

## 1. Plāns pirms koda

Izmanto, kad uzdevums ir liels vai neskaidrs. Vispirms saņem plānu, pārbaudi to un tikai tad ļauj rakstīt kodu.

```
Izlasi <dokuments un sadaļas, piem. prasibas.md sadaļu „REST API”>.
NERAKSTI KODU un nemaini failus. Uzraksti plānu:
1) kādi faili un funkcijas būs vajadzīgas: <faili>;
2) <kas jāizplāno, piem. kādas pārbaudes un kādus statusa kodus atgriezīs>;
3) kā tiks ievērotas prasības: <prasību saraksts, piem. P1–P4>;
4) kā to varēs pārbaudīt ar <testa komanda>.
Ja prasībās kaut kas nav skaidrs, jautā man, neizdomā pats.
```

---

## 2. Jauna funkcionalitāte ar ierobežojumiem un testiem

Izmanto, kad plāns ir apstiprināts un jāuzraksta jauns kods.

```
Izveido <kas jāizveido> failos <faili> pēc <avots, piem. apstiprinātā plāna vai prasibas.md sadaļas „...”>.
Ierobežojumi:
- Maini tikai failus <faili>. Ja jāmaina vēl kāds fails, vispirms paskaidro, kāpēc.
- Nemaini <aizliegtie faili, piem. testi.py, shema.sql>.
- <tehnoloģiju ierobežojums, piem. tikai HTML, CSS un parasts JavaScript, bez bibliotēkām>.
Kad pabeidz, palaid <testa komanda>.
Ja tests neizdodas, labo <faili>, nevis testus.
Beigās uzraksti, kuri faili mainīti, ko tie dara un kurš tests pārbauda kuru daļu.
```

---

## 3. Precīza izmaiņa vienā failā

Izmanto mazām, skaidri aprakstītām izmaiņām (dizains, teksts, viena kļūda).

```
Maini TIKAI failu <fails>.
Prasība <prasības nosaukums>: „<pilns prasības teksts>”.
Nemaini <kas jāatstāj kā ir, piem. HTML, JavaScript un klašu nosaukumus>.
Ja kāda prasības daļa jau ir izpildīta, nemaini to un pasaki, kur tā ir.
Pēc izmaiņas palaid <testa komanda> un parādi, kuras rindas mainīji.
```
