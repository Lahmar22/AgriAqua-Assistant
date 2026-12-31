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

### Docker

Copiez la configuration d’exemple puis adaptez les mots de passe :

```powershell
Copy-Item .env.example .env
docker compose up --build -d
```

L’application démarre les migrations Alembic automatiquement.

- API FastAPI : http://localhost:8000
- Documentation Swagger : http://localhost:8000/docs
- ChromaDB : http://localhost:8001
- PostgreSQL : localhost:5432

Les données PostgreSQL et ChromaDB sont conservées dans des volumes Docker nommés.

Pour Ollama sur la machine hôte, installez puis lancez Ollama, puis chargez le modèle :

```powershell
ollama pull qwen2.5:1.5b
```