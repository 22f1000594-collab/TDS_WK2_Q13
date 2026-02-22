from http.server import BaseHTTPRequestHandler
import json
import statistics

DATA = [
  {"region":"apac","service":"checkout","latency_ms":134.19,"uptime_pct":98.205,"timestamp":20250301},
  {"region":"apac","service":"analytics","latency_ms":115.96,"uptime_pct":98.599,"timestamp":20250302},
  {"region":"apac","service":"analytics","latency_ms":198.82,"uptime_pct":98.579,"timestamp":20250303},
  {"region":"apac","service":"payments","latency_ms":183.19,"uptime_pct":98.08,"timestamp":20250304},
  {"region":"apac","service":"catalog","latency_ms":159.45,"uptime_pct":98.774,"timestamp":20250305},
  {"region":"apac","service":"payments","latency_ms":108.77,"uptime_pct":98.681,"timestamp":20250306},
  {"region":"apac","service":"recommendations","latency_ms":211.74,"uptime_pct":98.89,"timestamp":20250307},
  {"region":"apac","service":"recommendations","latency_ms":113.18,"uptime_pct":98.752,"timestamp":20250308},
  {"region":"apac","service":"recommendations","latency_ms":123.98,"uptime_pct":99.08,"timestamp":20250309},
  {"region":"apac","service":"catalog","latency_ms":140.78,"uptime_pct":97.234,"timestamp":20250310},
  {"region":"apac","service":"checkout","latency_ms":133.96,"uptime_pct":99.183,"timestamp":20250311},
  {"region":"apac","service":"checkout","latency_ms":239.33,"uptime_pct":97.373,"timestamp":20250312},
  {"region":"emea","service":"analytics","latency_ms":158.73,"uptime_pct":98.039,"timestamp":20250301},
  {"region":"emea","service":"catalog","latency_ms":181.58,"uptime_pct":98.276,"timestamp":20250302},
  {"region":"emea","service":"catalog","latency_ms":166.51,"uptime_pct":98.65,"timestamp":20250303},
  {"region":"emea","service":"support","latency_ms":172.57,"uptime_pct":98.618,"timestamp":20250304},
  {"region":"emea","service":"recommendations","latency_ms":140.84,"uptime_pct":99.09,"timestamp":20250305},
  {"region":"emea","service":"checkout","latency_ms":212.84,"uptime_pct":97.746,"timestamp":20250306},
  {"region":"emea","service":"payments","latency_ms":197.51,"uptime_pct":98.914,"timestamp":20250307},
  {"region":"emea","service":"catalog","latency_ms":110.38,"uptime_pct":97.996,"timestamp":20250308},
  {"region":"emea","service":"support","latency_ms":167.17,"uptime_pct":97.833,"timestamp":20250309},
  {"region":"emea","service":"checkout","latency_ms":170.61,"uptime_pct":97.835,"timestamp":20250310},
  {"region":"emea","service":"analytics","latency_ms":191.3,"uptime_pct":99.16,"timestamp":20250311},
  {"region":"emea","service":"recommendations","latency_ms":215.14,"uptime_pct":97.262,"timestamp":20250312},
  {"region":"amer","service":"payments","latency_ms":231.23,"uptime_pct":99.045,"timestamp":20250301},
  {"region":"amer","service":"support","latency_ms":169,"uptime_pct":97.824,"timestamp":20250302},
  {"region":"amer","service":"support","latency_ms":204.9,"uptime_pct":97.483,"timestamp":20250303},
  {"region":"amer","service":"recommendations","latency_ms":155.55,"uptime_pct":99.117,"timestamp":20250304},
  {"region":"amer","service":"payments","latency_ms":166.61,"uptime_pct":99.486,"timestamp":20250305},
  {"region":"amer","service":"support","latency_ms":146.23,"uptime_pct":97.478,"timestamp":20250306},
  {"region":"amer","service":"recommendations","latency_ms":177.53,"uptime_pct":97.95,"timestamp":20250307},
  {"region":"amer","service":"analytics","latency_ms":206.3,"uptime_pct":97.869,"timestamp":20250308},
  {"region":"amer","service":"catalog","latency_ms":229.64,"uptime_pct":98.92,"timestamp":20250309},
  {"region":"amer","service":"checkout","latency_ms":142.31,"uptime_pct":98.633,"timestamp":20250310},
  {"region":"amer","service":"checkout","latency_ms":188.78,"uptime_pct":98.229,"timestamp":20250311},
  {"region":"amer","service":"recommendations","latency_ms":192.52,"uptime_pct":98.717,"timestamp":20250312},
]

CORS_HEADERS = {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Content-Type": "application/json",
}

def compute_p95(values):
    if not values:
        return 0
    sorted_vals = sorted(values)
    idx = int(len(sorted_vals) * 0.95)
    if idx >= len(sorted_vals):
        idx = len(sorted_vals) - 1
    return sorted_vals[idx]

class handler(BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        self.send_response(200)
        for k, v in CORS_HEADERS.items():
            self.send_header(k, v)
        self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        try:
            payload = json.loads(body)
            regions = payload.get("regions", [])
            threshold_ms = payload.get("threshold_ms", 180)
        except Exception:
            self.send_response(400)
            for k, v in CORS_HEADERS.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(json.dumps({"error": "invalid JSON"}).encode())
            return

        result = {}
        for region in regions:
            records = [r for r in DATA if r["region"] == region]
            if not records:
                result[region] = {"avg_latency": None, "p95_latency": None, "avg_uptime": None, "breaches": 0}
                continue
            latencies = [r["latency_ms"] for r in records]
            uptimes = [r["uptime_pct"] for r in records]
            result[region] = {
                "avg_latency": round(statistics.mean(latencies), 4),
                "p95_latency": round(compute_p95(latencies), 4),
                "avg_uptime": round(statistics.mean(uptimes), 4),
                "breaches": sum(1 for l in latencies if l > threshold_ms),
            }

        self.send_response(200)
        for k, v in CORS_HEADERS.items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(json.dumps(result).encode())
