SQLite version 3.38.5 2022-05-06 15:25:27
Enter ".help" for usage hints.
Connected to a transient in-memory database.
Use ".open FILENAME" to reopen on a persistent database.
sqlite> .open mydatabase.db
sqlite> ALTER TABLE users ADD COLUMN company TEXT;
sqlite> UPDATE users SET company = 'LeonardCOM';