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
    date TEXT NOT NULL
);

CREATE INDEX purchases_by_date ON Purchases(date);
