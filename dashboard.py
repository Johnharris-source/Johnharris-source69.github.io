from flask import Flask, Response, stream_with_context
import psutil
import json
import httpx
import subprocess

app = Flask(__name__)

def get_stats():
    temps = {}
    try:
        t = psutil.sensors_temperatures()
        for name, entries in t.items():
            for e in entries:
                temps[e.label or name] = round(e.current, 1)
    except:
        pass
    return {
        "cpu": psutil.cpu_percent(interval=1),
        "ram": round(psutil.virtual_memory().percent, 1),
        "ram_used": round(psutil.virtual_memory().used / 1024**3, 1),
        "ram_total": round(psutil.virtual_memory().total / 1024**3, 1),
        "disk": round(psutil.disk_usage('/').percent, 1),
        "temps": temps
    }

@app.route('/api/stats')
def stats():
    return json.dumps(get_stats())

@app.route('/api/chat', methods=['POST'])
def chat():
    from flask import request
    msg = request.json.get('message', '')
    def generate():
        with httpx.Client(timeout=120) as client:
            with client.stream('POST', 'http://localhost:11434/api/generate', json={
                "model": "llama3.1:8b",
                "prompt": msg,
                "stream": True
            }) as r:
                for line in r.iter_lines():
                    if line:
                        data = json.loads(line)
                        yield data.get('response', '')
    return Response(stream_with_context(generate()), mimetype='text/plain')

@app.route('/')
def index():
    return open('/home/johny/dashboard.html').read()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
