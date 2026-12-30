## AgriAqua Assistant – Assistant agricole spécialisé dans la gestion de l'eau.

### Lancement du backend

Depuis la racine du dépôt, lancez l'API avec :

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --app-dir backend
```

`--app-dir backend` ajoute le dossier `backend` au chemin de recherche Python, où se trouve le package `app`.

### Indexation des documents

Depuis la racine du dépôt, lancez l'indexation avec :

```powershell
.\.venv\Scripts\python.exe -m service_IA.app.index_documents
```

La base vectorielle Chroma est stockée dans `service_IA/chroma_db`.