-- Знаменатель оконной функции включает и товары за пределами тройки.
WITH sales AS (
    SELECT p.itemId, SUM(i.price) AS total
    FROM Purchases p JOIN Items i USING (itemId)
    WHERE p.date >= :start AND p.date < :end
    GROUP BY p.itemId
)
SELECT itemId, total / 100.0 AS revenue_rub,
       ROUND(100.0 * total / NULLIF(SUM(total) OVER (), 0), 2) AS share_pct
FROM sales
ORDER BY total DESC, itemId ASC
LIMIT 3;
