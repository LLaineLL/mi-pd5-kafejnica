// Kafejnīcas „Pupiņa” lapas darbība: ēdienkarte, pasūtīšana un statusa pārbaude.
// Tikai parasts JavaScript un fetch, bez ārējām bibliotēkām.

// Kategoriju virsraksti un secība, kādā tās rāda lapā
const KATEGORIJAS = [
    ["dzēriens", "Dzērieni"],
    ["ēdiens", "Ēdieni"],
    ["deserts", "Deserti"],
];

// Ēdienu cenas: {ediena_id: cena_centi}. Vajadzīgas kopsummas aprēķinam.
const cenas = {};

// Centus pārvērš tekstā formātā „12,34 €”
function formatetCenu(centi) {
    return (centi / 100).toFixed(2).replace(".", ",") + " €";
}

// Izveido HTML elementu ar tekstu. textContent pasargā no HTML koda ievades lietotāja tekstā.
function elements(tags, teksts, klase) {
    const el = document.createElement(tags);
    if (teksts !== undefined) el.textContent = teksts;
    if (klase) el.className = klase;
    return el;
}

// Nolasa daudzumu no lauka. Ja tas nav vesels skaitlis no 0 līdz 10, kopsummai to neskaita.
function nolasitDaudzumu(lauks) {
    const d = Number(lauks.value);
    return Number.isInteger(d) && d >= 0 && d <= 10 ? d : 0;
}

// Visi daudzuma lauki ēdienkartē
function daudzumaLauki() {
    return document.querySelectorAll("#edienkarte input[data-ediena-id]");
}

// ---------- Ēdienkarte ----------

async function ieladetEdienkarti() {
    const sadala = document.getElementById("edienkarte");
    let edieni;
    try {
        const atbilde = await fetch("/api/edieni");
        if (!atbilde.ok) throw new Error();
        edieni = await atbilde.json();
    } catch (e) {
        sadala.querySelector(".info").textContent = "Neizdevās ielādēt ēdienkarti.";
        sadala.querySelector(".info").className = "kluda";
        return;
    }

    // Noņem tekstu „Ielādē ēdienkarti…”
    sadala.querySelectorAll("p").forEach((p) => p.remove());

    // Sagrupē ēdienus pa kategorijām
    const grupas = {};
    for (const e of edieni) {
        if (!grupas[e.kategorija]) grupas[e.kategorija] = [];
        grupas[e.kategorija].push(e);
        cenas[e.id] = e.cena_centi;
    }

    // Zināmās kategorijas noteiktā secībā, pēc tam citas (ja tādas parādītos)
    const zinamas = KATEGORIJAS.map(([k]) => k);
    const seciba = zinamas.concat(Object.keys(grupas).filter((k) => !zinamas.includes(k)));

    for (const kategorija of seciba) {
        if (!grupas[kategorija]) continue;
        const virsraksts = (KATEGORIJAS.find(([k]) => k === kategorija) || [kategorija, kategorija])[1];
        sadala.appendChild(elements("h3", virsraksts));

        for (const e of grupas[kategorija]) {
            const rinda = elements("div", undefined, "ediens");
            const laukaId = "daudzums-" + e.id;

            const nosaukums = elements("label", e.nosaukums, "nosaukums");
            nosaukums.htmlFor = laukaId;

            const cena = elements("span", formatetCenu(e.cena_centi), "cena");

            const lauks = document.createElement("input");
            lauks.type = "number";
            lauks.id = laukaId;
            lauks.min = "0";
            lauks.max = "10";
            lauks.step = "1";
            lauks.value = "0";
            lauks.inputMode = "numeric";
            lauks.dataset.edienaId = e.id;
            lauks.setAttribute("aria-label", "Daudzums: " + e.nosaukums);
            lauks.addEventListener("input", atjaunotKopsummu);

            rinda.append(nosaukums, cena, lauks);
            sadala.appendChild(rinda);
        }
    }
}

// ---------- Pasūtījums ----------

// Pārrēķina „Kopā: …”, kad mainās kāds daudzums
function atjaunotKopsummu() {
    let kopa = 0;
    daudzumaLauki().forEach((lauks) => {
        kopa += nolasitDaudzumu(lauks) * cenas[lauks.dataset.edienaId];
    });
    document.getElementById("kopa").textContent = "Kopā: " + formatetCenu(kopa);
}

function paraditPasutijumaZinojumu(teksts, irKluda) {
    const z = document.getElementById("pasutijuma-zinojums");
    z.textContent = teksts;
    z.className = "zinojums " + (irKluda ? "kluda" : "veiksme");
}

async function nosutitPasutijumu(notikums) {
    notikums.preventDefault(); // neļauj pārlūkam pārlādēt lapu

    // Sūta tikai ēdienus, kuru daudzums ir lielāks par 0
    const rindas = [];
    daudzumaLauki().forEach((lauks) => {
        const d = Number(lauks.value);
        if (lauks.value !== "" && d !== 0) {
            rindas.push({ ediena_id: Number(lauks.dataset.edienaId), daudzums: d });
        }
    });

    const dati = {
        klients: document.getElementById("klients").value,
        rindas: rindas,
    };

    const poga = notikums.target.querySelector("button");
    poga.disabled = true;
    try {
        const atbilde = await fetch("/api/pasutijumi", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(dati),
        });
        const j = await atbilde.json();

        if (atbilde.status === 201) {
            paraditPasutijumaZinojumu(
                "Pasūtījums Nr. " + j.id + " pieņemts. Kopā " + formatetCenu(j.kopsumma_centi) + ".",
                false
            );
            notirtFormu();
        } else {
            // Servera kļūdas teksts no lauka „kluda”
            paraditPasutijumaZinojumu(j.kluda || "Pasūtījumu neizdevās nosūtīt.", true);
        }
    } catch (e) {
        paraditPasutijumaZinojumu("Neizdevās sazināties ar serveri.", true);
    } finally {
        poga.disabled = false;
    }
}

// Pēc veiksmīga pasūtījuma notīra vārdu un daudzumus
function notirtFormu() {
    document.getElementById("klients").value = "";
    daudzumaLauki().forEach((lauks) => (lauks.value = "0"));
    atjaunotKopsummu();
}

// ---------- Statusa pārbaude ----------

async function parbauditStatusu(notikums) {
    notikums.preventDefault();
    const rezultats = document.getElementById("statusa-rezultats");
    rezultats.replaceChildren();

    const nr = document.getElementById("pasutijuma-nr").value.trim();
    if (!/^\d+$/.test(nr)) {
        rezultats.appendChild(elements("p", "Ievadi pasūtījuma numuru.", "kluda"));
        return;
    }

    try {
        const atbilde = await fetch("/api/pasutijumi/" + nr);
        if (atbilde.status === 404) {
            rezultats.appendChild(elements("p", "Pasūtījums nav atrasts", "kluda"));
            return;
        }
        const p = await atbilde.json();
        if (!atbilde.ok) {
            rezultats.appendChild(elements("p", p.kluda || "Neizdevās pārbaudīt pasūtījumu.", "kluda"));
            return;
        }

        rezultats.appendChild(elements("p", "Pasūtījums Nr. " + p.id + " (" + p.klients + ")"));
        const statuss = elements("p");
        statuss.append("Statuss: ", elements("strong", p.statuss));
        rezultats.appendChild(statuss);

        const saraksts = document.createElement("ul");
        for (const r of p.rindas) {
            saraksts.appendChild(elements("li",
                r.nosaukums + " × " + r.daudzums + " – " + formatetCenu(r.daudzums * r.cena_centi)));
        }
        rezultats.appendChild(saraksts);
        rezultats.appendChild(elements("p", "Kopā: " + formatetCenu(p.kopsumma_centi), "kopa"));
    } catch (e) {
        rezultats.appendChild(elements("p", "Neizdevās sazināties ar serveri.", "kluda"));
    }
}

// ---------- Palaišana ----------

document.getElementById("pasutijuma-forma").addEventListener("submit", nosutitPasutijumu);
document.getElementById("statusa-forma").addEventListener("submit", parbauditStatusu);
ieladetEdienkarti();
