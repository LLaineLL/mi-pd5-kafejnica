-- v1: ēdienkarte, kurā ir tikai pieejamie ēdieni.
SELECT nosaukums, kategorija, cena_centi  -- kuras kolonnas rādīt rezultātā
FROM edieni                               -- dati no ēdienu tabulas
WHERE pieejams = 1                        -- tikai tie ēdieni, kas šobrīd ir pieejami
ORDER BY kategorija, cena_centi;          -- kārto pēc kategorijas, tās ietvaros pēc cenas (no lētākā)
