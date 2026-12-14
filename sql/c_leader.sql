-- Границы скользящего года передаются отдельно от календарного отчёта.
WITH sales AS (
    SELECT p.itemId, SUM(i.price) AS total
    FROM Purchases p JOIN Items i USING (itemId)
    WHERE p.date >= :since AND p.date < :until
    GROUP BY p.itemId
)
SELECT itemId, total / 100.0 AS revenue_rub
FROM sales
WHERE total = (SELECT MAX(total) FROM sales)
ORDER BY itemId;
