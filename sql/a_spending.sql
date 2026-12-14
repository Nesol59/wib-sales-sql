-- Два разных знаменателя: все месяцы и только месяцы с покупками.
WITH bands(label, lo, hi) AS (VALUES ('18–25', 18, 25), ('26–35', 26, 35)),
monthly AS (
    SELECT p.userId, substr(p.date, 1, 7) AS month, SUM(i.price) AS amount
    FROM Purchases p JOIN Items i USING (itemId)
    WHERE p.date >= :start AND p.date < :end
    GROUP BY p.userId, month
)
SELECT b.label AS age_group, COUNT(DISTINCT u.userId) AS users,
       ROUND(SUM(COALESCE(m.amount, 0)) / (1200.0 * COUNT(DISTINCT u.userId)), 2)
           AS per_user_month_rub,
       ROUND(AVG(m.amount) / 100.0, 2) AS per_active_month_rub
FROM bands b
LEFT JOIN Users u ON u.age BETWEEN b.lo AND b.hi
LEFT JOIN monthly m ON m.userId = u.userId
GROUP BY b.label
ORDER BY b.label;
