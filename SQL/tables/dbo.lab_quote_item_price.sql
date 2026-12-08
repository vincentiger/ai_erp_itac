IF OBJECT_ID(N'dbo.lab_quote_item_price', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.lab_quote_item_price (
        id          INT IDENTITY(1,1) NOT NULL PRIMARY KEY,
        item_id     INT NOT NULL,
        item_name   NVARCHAR(200) NOT NULL,
        currency    VARCHAR(10) NOT NULL,
        unit_price  DECIMAL(18,2) NOT NULL CONSTRAINT DF_lab_quote_item_price_unit_price DEFAULT(0),
        active      BIT NOT NULL CONSTRAINT DF_lab_quote_item_price_active DEFAULT(1),
        created_at  DATETIME NOT NULL CONSTRAINT DF_lab_quote_item_price_created_at DEFAULT(GETDATE()),
        updated_at  DATETIME NOT NULL CONSTRAINT DF_lab_quote_item_price_updated_at DEFAULT(GETDATE()),
        CONSTRAINT UQ_lab_quote_item_price_item_currency UNIQUE(item_id, currency)
    );
END
GO
