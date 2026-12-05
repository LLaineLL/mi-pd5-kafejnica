-- v3: trīs visvairāk pārdotie ēdieni.
SELECT e.nosaukums,                       -- ēdiena nosaukums
       SUM(r.daudzums) AS pardots         -- cik gabalu no šī ēdiena pārdots visos pasūtījumos kopā
FROM pasutijuma_rindas AS r               -- ņem pasūtījuma rindas (saīsinājums r)
JOIN edieni AS e                          -- pievieno ēdienu tabulu (saīsinājums e), lai zinātu nosaukumu
  ON e.id = r.ediena_id                   -- rinda attiecas uz ēdienu, ja numuri sakrīt
GROUP BY e.id, e.nosaukums                -- saskaita atsevišķi katram ēdienam
ORDER BY pardots DESC, e.nosaukums        -- vispirms visvairāk pārdotie, vienādiem pēc nosaukuma alfabētiski
LIMIT 3;                                  -- rāda tikai pirmos trīs
