"""SQL queries for dashboard KPIs and charts."""

# Overview queries

QUERY_TOTAL_REQUESTS = """
SELECT COUNT(*) as total
FROM audit_logs
"""

QUERY_REQUESTS_LAST_24H = """
SELECT COUNT(*) as total
FROM audit_logs
WHERE created_at >= NOW() - INTERVAL '24 hours'
"""

QUERY_REQUESTS_TIMESERIES_24H = """
SELECT 
    DATE_TRUNC('hour', created_at) as hour,
    COUNT(*) as requests
FROM audit_logs
WHERE created_at >= NOW() - INTERVAL '24 hours'
GROUP BY hour
ORDER BY hour
"""

QUERY_TOP_ENDPOINTS = """
SELECT 
    endpoint,
    COUNT(*) as count
FROM audit_logs
GROUP BY endpoint
ORDER BY count DESC
LIMIT 10
"""

QUERY_TOP_USERS = """
SELECT 
    user_id,
    COUNT(*) as count
FROM audit_logs
GROUP BY user_id
ORDER BY count DESC
LIMIT 10
"""

QUERY_AGENT_ALLOW_DENY = """
SELECT 
    action_status,
    COUNT(*) as count
FROM audit_logs
WHERE endpoint = '/agent/run'
GROUP BY action_status
"""

QUERY_DENY_REASONS = """
SELECT 
    response_json->>'deny_reason' as deny_reason,
    COUNT(*) as count
FROM audit_logs
WHERE action_status = 'denied'
  AND response_json->>'deny_reason' IS NOT NULL
GROUP BY deny_reason
ORDER BY count DESC
"""

QUERY_AVG_LATENCY = """
SELECT 
    endpoint,
    AVG((response_json->>'latency_ms')::float) as avg_latency_ms
FROM audit_logs
WHERE response_json->>'latency_ms' IS NOT NULL
GROUP BY endpoint
ORDER BY avg_latency_ms DESC
"""

QUERY_TICKETS_CREATED = """
SELECT COUNT(*) as total
FROM tickets
"""

# RAG queries

QUERY_DOCUMENTS_COUNT = """
SELECT COUNT(*) as total
FROM documents
"""

QUERY_CHUNKS_COUNT = """
SELECT COUNT(*) as total
FROM chunks
"""

QUERY_AVG_CHUNKS_PER_DOC = """
SELECT 
    COALESCE(AVG(chunk_count), 0) as avg_chunks
FROM (
    SELECT document_id, COUNT(*) as chunk_count
    FROM chunks
    GROUP BY document_id
) as doc_chunks
"""

QUERY_CITATION_COVERAGE = """
SELECT 
    COUNT(CASE 
        WHEN response_json->'citations' IS NOT NULL 
        AND jsonb_array_length(response_json->'citations') >= 1 
        THEN 1 
    END) * 100.0 / NULLIF(COUNT(*), 0) as coverage_pct
FROM audit_logs
WHERE endpoint IN ('/ask', '/agent/run')
"""

QUERY_TOP_QUESTIONS = """
SELECT 
    request_json->>'question' as question,
    COUNT(*) as count
FROM audit_logs
WHERE endpoint IN ('/ask', '/agent/run')
  AND request_json->>'question' IS NOT NULL
GROUP BY question
ORDER BY count DESC
LIMIT 10
"""

# Agent queries

QUERY_DECISIONS_COUNT = """
SELECT COUNT(*) as total
FROM decisions
"""

QUERY_CONFIDENCE_HISTOGRAM = """
SELECT 
    FLOOR((decision_json->>'confidence')::float * 10) / 10 as confidence_bucket,
    COUNT(*) as count
FROM decisions
WHERE decision_json->>'confidence' IS NOT NULL
GROUP BY confidence_bucket
ORDER BY confidence_bucket
"""

QUERY_RECENT_DECISIONS = """
SELECT 
    id,
    user_id,
    decision_json->>'action_status' as action_status,
    decision_json->>'confidence' as confidence,
    created_at
FROM decisions
ORDER BY created_at DESC
LIMIT 20
"""

# Governance queries

QUERY_ROLE_ACTION_OUTCOMES = """
SELECT 
    request_json->>'user_id' as user_id,
    action_status,
    COUNT(*) as count
FROM audit_logs
WHERE endpoint = '/agent/run'
GROUP BY user_id, action_status
ORDER BY user_id, action_status
"""

QUERY_OPA_TREND = """
SELECT 
    DATE_TRUNC('hour', created_at) as hour,
    action_status,
    COUNT(*) as count
FROM audit_logs
WHERE endpoint = '/agent/run'
  AND created_at >= NOW() - INTERVAL '24 hours'
GROUP BY hour, action_status
ORDER BY hour, action_status
"""

QUERY_CHECKLIST_FAILURES = """
SELECT 
    jsonb_array_elements_text(response_json->'failed_controls') as failed_control,
    COUNT(*) as count
FROM audit_logs
WHERE response_json->'failed_controls' IS NOT NULL
  AND jsonb_array_length(response_json->'failed_controls') > 0
GROUP BY failed_control
ORDER BY count DESC
"""

# Audit Explorer queries

def build_audit_query(user_id=None, endpoint=None, action_status=None, 
                      start_date=None, end_date=None, limit=50, offset=0):
    """Build parameterized audit query with filters."""
    
    where_clauses = []
    params = {}
    
    if user_id:
        where_clauses.append("request_json->>'user_id' = :user_id")
        params['user_id'] = user_id
    
    if endpoint:
        where_clauses.append("endpoint = :endpoint")
        params['endpoint'] = endpoint
    
    if action_status:
        where_clauses.append("action_status = :action_status")
        params['action_status'] = action_status
    
    if start_date:
        where_clauses.append("created_at >= :start_date")
        params['start_date'] = start_date
    
    if end_date:
        where_clauses.append("created_at <= :end_date")
        params['end_date'] = end_date
    
    where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
    
    query = f"""
    SELECT 
        id,
        endpoint,
        request_json->>'user_id' as user_id,
        action_status,
        response_json->>'trace_id' as trace_id,
        response_json->>'deny_reason' as deny_reason,
        request_json,
        response_json,
        created_at
    FROM audit_logs
    WHERE {where_sql}
    ORDER BY created_at DESC
    LIMIT :limit OFFSET :offset
    """
    
    params['limit'] = limit
    params['offset'] = offset
    
    return query, params


def build_audit_count_query(user_id=None, endpoint=None, action_status=None,
                           start_date=None, end_date=None):
    """Build count query for pagination."""
    
    where_clauses = []
    params = {}
    
    if user_id:
        where_clauses.append("request_json->>'user_id' = :user_id")
        params['user_id'] = user_id
    
    if endpoint:
        where_clauses.append("endpoint = :endpoint")
        params['endpoint'] = endpoint
    
    if action_status:
        where_clauses.append("action_status = :action_status")
        params['action_status'] = action_status
    
    if start_date:
        where_clauses.append("created_at >= :start_date")
        params['start_date'] = start_date
    
    if end_date:
        where_clauses.append("created_at <= :end_date")
        params['end_date'] = end_date
    
    where_sql = " AND ".join(where_clauses) if where_clauses else "1=1"
    
    query = f"""
    SELECT COUNT(*) as total
    FROM audit_logs
    WHERE {where_sql}
    """
    
    return query, params


# ============================================================================
# WRAPPER FUNCTIONS FOR HOME.PY
# ============================================================================

def get_total_requests() -> int:
    """Get total number of requests from audit_logs.
    
    Returns:
        Total count as integer
    """
    from lib.db import run_query
    df = run_query(QUERY_TOTAL_REQUESTS)
    if df.empty:
        return 0
    return int(df.iloc[0]['total'])


def get_requests_last_24h() -> int:
    """Get number of requests in last 24 hours.
    
    Returns:
        Count as integer
    """
    from lib.db import run_query
    df = run_query(QUERY_REQUESTS_LAST_24H)
    if df.empty:
        return 0
    return int(df.iloc[0]['total'])


def get_agent_allow_deny_counts() -> dict:
    """Get allow/deny counts for agent decisions.
    
    Returns:
        Dict with 'allowed', 'denied', and 'total' counts
    """
    from lib.db import run_query
    df = run_query(QUERY_AGENT_ALLOW_DENY)
    
    result = {"allowed": 0, "denied": 0, "total": 0}
    
    if df.empty:
        return result
    
    for _, row in df.iterrows():
        status = row.get('action_status', '')
        count = int(row.get('count', 0))
        if status == 'allowed':
            result['allowed'] = count
        elif status == 'denied':
            result['denied'] = count
        result['total'] += count
    
    return result


def get_tickets_created_count() -> int:
    """Get total number of tickets created.
    
    Returns:
        Count as integer
    """
    from lib.db import run_query
    df = run_query(QUERY_TICKETS_CREATED)
    if df.empty:
        return 0
    return int(df.iloc[0]['total'])


def get_recent_audit_logs(limit: int = 10):
    """Get recent audit logs.
    
    Args:
        limit: Maximum number of records to return
        
    Returns:
        DataFrame with recent audit logs
    """
    import pandas as pd
    from lib.db import run_query
    
    query = """
    SELECT 
        id,
        endpoint,
        request_json->>'user_id' as user_id,
        action_status,
        created_at as timestamp
    FROM audit_logs
    ORDER BY created_at DESC
    LIMIT :limit
    """
    
    df = run_query(query, {"limit": limit})
    return df if not df.empty else pd.DataFrame()
