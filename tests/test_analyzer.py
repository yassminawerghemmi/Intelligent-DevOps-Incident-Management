from app.analyzer import analyze_logs

def test_database_detection():
    result=analyze_logs("ERROR database connection timeout\nERROR connection pool exhausted")
    assert result["category"]=="database"
    assert result["severity"] in ("medium","high")

def test_unknown_detection():
    assert analyze_logs("service started")["category"]=="unknown"
