WITH monthly AS (
    SELECT substr(p.date, 1, 7) AS month, SUM(i.price) AS total
    FROM Purchases p
    JOIN Users u USING (userId)
    JOIN Items i USING (itemId)
    WHERE u.age >= 35 AND p.date >= :start AND p.date < :end
    GROUP BY month
)
SELECT month, total / 100.0 AS revenue_rub
FROM monthly
WHERE total = (SELECT MAX(total) FROM monthly)
ORDER BY month;
