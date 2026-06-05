# Find Materials Web

Svelte + Vite frontend for the Find Materials API.

## Development

Run the API from the project root:

```bash
PYTHONPATH=src python3 -m find_materials --database data/live_audit.sqlite serve --host 127.0.0.1 --port 8000
```

Run the web app:

```bash
npm install
npm run dev
```

Open `http://127.0.0.1:5173`.

Set `VITE_API_BASE_URL` if the API is not running on `http://127.0.0.1:8000`.

## Checks

```bash
npm test
npm run build
```
