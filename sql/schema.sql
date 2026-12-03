CREATE TABLE IF NOT EXISTS Debt_Data (
    Data_ID INT AUTO_INCREMENT PRIMARY KEY,

    Country_ID INT NOT NULL,
    Indicator_ID INT NOT NULL,

    Year INT NOT NULL,
    Debt_Value DOUBLE NOT NULL,

    CONSTRAINT uq_country_indicator_year
    UNIQUE (Country_ID, Indicator_ID, Year),

    FOREIGN KEY (Country_ID)
        REFERENCES Countries(Country_ID)
        ON DELETE CASCADE,

    FOREIGN KEY (Indicator_ID)
        REFERENCES Indicators(Indicator_ID)
        ON DELETE CASCADE
);