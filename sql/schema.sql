PRAGMA foreign_keys = ON;

CREATE TABLE Users (
    userId INTEGER PRIMARY KEY,
    age INTEGER NOT NULL CHECK (typeof(age) = 'integer' AND age BETWEEN 0 AND 120)
);

CREATE TABLE Items (
    itemId INTEGER PRIMARY KEY,
    price INTEGER NOT NULL CHECK (typeof(price) = 'integer' AND price >= 0)
);

CREATE TABLE Purchases (
    purchaseId INTEGER PRIMARY KEY,
    userId INTEGER NOT NULL REFERENCES Users(userId),
    itemId INTEGER NOT NULL REFERENCES Items(itemId),
    date TEXT NOT NULL CHECK (
        length(date) = 10 AND date >= '0001-01-01'
        AND date(date, '+0 days') IS date
    )
);

CREATE INDEX purchases_by_date ON Purchases(date);
CREATE INDEX purchases_by_item ON Purchases(itemId);

-- В исходной схеме нет цены сделки. После первой продажи цена фиксируется.
CREATE TRIGGER fixed_price_update BEFORE UPDATE OF price ON Items
WHEN NEW.price <> OLD.price
     AND EXISTS (SELECT 1 FROM Purchases WHERE itemId = OLD.itemId)
BEGIN
    SELECT RAISE(ABORT, 'Цена проданного товара зафиксирована');
END;

CREATE TRIGGER fixed_price_replace BEFORE INSERT ON Items
WHEN EXISTS (
    SELECT 1 FROM Items i JOIN Purchases p USING (itemId)
    WHERE i.itemId = NEW.itemId AND i.price <> NEW.price
)
BEGIN
    SELECT RAISE(ABORT, 'Цена проданного товара зафиксирована');
END;
