# DecisionDesk Dashboard

Executive-grade Streamlit dashboard for DecisionDesk: RAG KPIs, agent outcomes, governance signals (OPA/checklist), audit explorer, and ops/observability links.

## Features

### Pages

1. **Home** - Executive KPI snapshot with demo mode toggle
2. **Overview** - High-level platform metrics and trends
3. **RAG KPIs** - Document ingestion and retrieval metrics
4. **Agent Actions** - Agent decisions, confidence scores, and tickets
5. **Governance** - OPA policy enforcement and checklist validation
6. **Audit Explorer** - Searchable audit logs with JSON drill-down and CSV export
7. **Ops & Observability** - Health checks and external tool links

### Key Capabilities

- **Real-time KPIs**: Total requests, deny rate, tickets created, citation coverage
- **Interactive Charts**: Plotly-powered time-series, bar charts, histograms, and gauges
- **Audit Search**: Filter by user, endpoint, status, and date range
- **JSON Drill-down**: View request/response JSON for any audit log entry
- **CSV Export**: Export audit logs and decision data
- **Health Monitoring**: Live API and database health checks
- **External Links**: Quick access to Jaeger, MinIO, and Swagger

## Running Locally (Host)

### Prerequisites

- Python 3.11+
- PostgreSQL database running and accessible
- Backend API running (optional, for health checks)

### Setup

1. **Install dependencies**:

```bash
cd dashboard
pip install -r requirements.txt
```

2. **Set environment variables**:

```bash
export POSTGRES_HOST=localhost
export POSTGRES_PORT=5432
export POSTGRES_DB=decisiondesk
export POSTGRES_USER=decisiondesk
export POSTGRES_PASSWORD=decisiondesk_pw
export API_BASE_URL=http://localhost:8000
export JAEGER_UI=http://localhost:16686
export MINIO_CONSOLE=http://localhost:9001
export SWAGGER_URL=http://localhost:8000/docs
```

Or create a `.env` file in the dashboard directory:

```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=decisiondesk
POSTGRES_USER=decisiondesk
POSTGRES_PASSWORD=decisiondesk_pw
API_BASE_URL=http://localhost:8000
JAEGER_UI=http://localhost:16686
MINIO_CONSOLE=http://localhost:9001
SWAGGER_URL=http://localhost:8000/docs
```

3. **Run Streamlit**:

```bash
streamlit run Home.py
```

4. **Open browser**: [http://localhost:8501](http://localhost:8501)

## Running with Docker Compose

### Prerequisites

- Docker and Docker Compose installed
- `.env` file in project root with database credentials

### Setup

1. **Build and start all services**:

```bash
cd ..
docker compose up --build
```

2. **Access dashboard**: [http://localhost:8501](http://localhost:8501)

3. **Stop services**:

```bash
docker compose down
```

## Deploying to Streamlit Cloud

### Prerequisites

- GitHub repository with dashboard code
- Publicly accessible PostgreSQL database (or use SSH tunnel)

### Steps

1. **Connect repository** to Streamlit Cloud

2. **Set main file**: `dashboard/Home.py`

3. **Configure secrets** in Streamlit Cloud settings:

```toml
POSTGRES_HOST = "your-db-host.com"
POSTGRES_PORT = "5432"
POSTGRES_DB = "decisiondesk"
POSTGRES_USER = "decisiondesk"
POSTGRES_PASSWORD = "your-password"
API_BASE_URL = "https://your-api.com"
JAEGER_UI = "http://localhost:16686"
MINIO_CONSOLE = "http://localhost:9001"
SWAGGER_URL = "https://your-api.com/docs"
```

4. **Deploy**: Streamlit Cloud will automatically deploy

### Important Notes

- Your PostgreSQL database must be reachable from Streamlit Cloud
- For local databases, consider using [ngrok](https://ngrok.com/) or SSH tunneling
- For interviews, running locally is recommended for simplicity

## Demo Mode

The dashboard includes a **Demo Mode** toggle on the Home page that:

- Shows last 10 audit logs
- Highlights allow/deny examples
- Provides quick health check
- Perfect for 2-minute demos and interviews

## Troubleshooting

### Database Connection Failed

- Verify `POSTGRES_HOST` is correct (`localhost` for host, `postgres` for Docker)
- Check database is running: `docker ps` or `pg_isready`
- Verify credentials in `.env` file

### No Data Displayed

- Dashboard shows "no data yet" when tables are empty
- Run demo traffic: `make demo` or use curl commands from [DEMO.md](../DEMO.md)
- Check audit_logs table: `SELECT COUNT(*) FROM audit_logs;`

### API Health Check Failed

- Verify `API_BASE_URL` is correct
- Check backend is running: `curl http://localhost:8000/health`
- For Docker: use `http://api:8000` instead of `localhost`

### Port Already in Use

- Streamlit default port is 8501
- Change port: `streamlit run Home.py --server.port=8502`
- Or stop conflicting service

## Architecture

### Data Sources

- **PostgreSQL**: Primary data source for audit_logs, decisions, tickets, documents, chunks
- **MongoDB**: Optional for raw_events (gracefully hidden if not available)
- **API**: Health checks via `/health` endpoint

### Caching Strategy

- **Database engine**: Cached with `st.cache_resource` (persistent)
- **Query results**: Cached with `st.cache_data` (TTL=10s)
- **Refresh**: Manual refresh button clears cache

### Security

- Passwords are never displayed in UI
- Environment variables are filtered for safe display
- SQL queries are parameterized to prevent injection
- No sensitive data in logs

## Development

### Adding New Pages

1. Create `dashboard/pages/XX_PageName.py`
2. Follow naming convention: `01_`, `02_`, etc.
3. Import libraries from `lib/`
4. Use `st.set_page_config()` for page settings

### Adding New Queries

1. Add query to `lib/queries.py`
2. Use parameterized queries with `:param_name`
3. Handle empty results gracefully
4. Test with empty database

### Adding New Charts

1. Add chart function to `lib/charts.py`
2. Use Plotly for consistency
3. Include "no data" handling
4. Set appropriate height and styling

## License

See [LICENSE](../LICENSE) file in project root.

## Support

For issues or questions, see [RUNBOOK.md](../RUNBOOK.md) or contact the platform team.
