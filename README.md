# Find Materials Backend

Backend Python para consultar materiales, precios y stock visible en tiendas de materiales electricos y revestimientos.

Tiendas configuradas: Polo Positivo, Cruzzolin, Electro Alem, Electrocity, LIESA, Edificor, Darsie y Ranco.

## Instalacion

```bash
python3 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

## API

```bash
python -m find_materials --database data/live_audit.sqlite serve --host 127.0.0.1 --port 8000
```

No ejecutes `src/find_materials/api.py` directo: el proyecto usa layout `src/` y debe correrse como paquete instalado.

Endpoints:

- `GET /health`
- `GET /stores`
- `POST /scrape/{store_id}`
- `POST /scrape`
- `GET /products?query=&store_id=&stock_status=`
- `GET /runs/{run_id}`

## CLI

```bash
python -m find_materials scrape --store polo_positivo
python -m find_materials diagnose
```

Los resultados se guardan por defecto en `data/find_materials.sqlite`.

## Tests

```bash
python -m pytest
```

Los tests principales no usan red. Para smoke tests livianos contra sitios reales:

```bash
FIND_MATERIALS_NETWORK_TESTS=1 python -m pytest -m network
```

## Politica de scraping

El backend usa requests normales, timeouts, retries limitados y rate limiting suave. No implementa CAPTCHA solving, evasion agresiva de WAF ni rotacion abusiva. Si una tienda bloquea automatizacion, el run queda con warnings o errores diagnosticables.
