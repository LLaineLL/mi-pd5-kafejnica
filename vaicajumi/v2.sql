-- v2: katra pasūtījuma kopsumma centos.
SELECT p.id,                                          -- pasūtījuma numurs
       p.klients,                                     -- klienta vārds
       SUM(r.daudzums * r.cena_centi) AS kopsumma_centi  -- katrai rindai daudzums × cena, tad visas rindas saskaita
FROM pasutijumi AS p                                  -- ņem pasūtījumu tabulu (saīsinājums p)
JOIN pasutijuma_rindas AS r                           -- pievieno pasūtījuma rindas (saīsinājums r)
  ON r.pasutijuma_id = p.id                           -- rinda pieder pasūtījumam, ja numuri sakrīt
GROUP BY p.id, p.klients                              -- saskaita atsevišķi katram pasūtījumam
ORDER BY p.id;                                        -- kārto pēc pasūtījuma numura augošā secībā
