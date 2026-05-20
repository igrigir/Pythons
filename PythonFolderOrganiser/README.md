# Python Folder Organiser

Desktop aplikacija (Tkinter + SQLite) za organizaciju foldera po kategorijama.

## Pokretanje

```powershell
cd C:\Users\lu000702127\Desktop\PythonFolderOrganiser
python main.py
```

## Struktura (MVC)

- `models/database.py` - SQLite pristup i upiti
- `views/main_view.py` - glavna forma (UI)
- `views/dialogs.py` - add/edit dijalozi
- `controllers/app_controller.py` - logika i povezivanje UI + model
- `main.py` - entry point

## Funkcije

- 2 grida: kategorije i folderi
- Dodavanje/izmjena/sakrivanje kategorija
- Dodavanje/izmjena/sakrivanje foldera
- Otvaranje odabranog foldera u Windows Exploreru
- Sakrivanje foldera radi samo u bazi (`hidden=1`), folder na disku se ne brise

## Baza

Aplikacija automatski kreira SQLite bazu `folder_organiser.db` sa tabelama:
- `categories (id, name, description, hidden)`
- `folders (id, categoryId, name, description, path, dateAdded, hidden)`
