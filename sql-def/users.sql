CREATE TABLE Users (
    UserId       INT IDENTITY PRIMARY KEY,
    Name         TEXT NOT NULL,
    PasswordHash TEXT NOT NULL,
    TimeCreated  INT,
    Settings     TEXT,
    Authority    INT
);
