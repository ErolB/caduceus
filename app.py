"""Caduceus dashboard.

Usage:  python app.py [patient_name]      (default: patient1)

The agent is built in a background thread when the server starts; the page
shows a loading screen until /api/status reports that it is ready.
"""
import functools
import sys
import threading

from flask import Flask, jsonify, render_template, request

import search
import agent as agent_module

PATIENT = sys.argv[1] if len(sys.argv) > 1 else 'patient1'

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Agent state (built once, in the background)
# ---------------------------------------------------------------------------
state = {'status': 'building', 'error': None, 'agent': None}


def build_agent():
    try:
        state['agent'] = agent_module.build_agent(PATIENT)
        state['status'] = 'ready'
    except Exception as exc:  # surface the failure on the loading screen
        app.logger.exception('Agent build failed')
        state['error'] = f'{type(exc).__name__}: {exc}'
        state['status'] = 'error'


# ---------------------------------------------------------------------------
# Recording which documents the agent retrieves
#
# The tools in tools.py call VectorIndex.search and KeywordSearch.search.
# Wrapping those two methods here (without editing search.py) lets us record
# every document returned during a query, including searches made by any
# sub-agents. Queries are serialized by `query_lock`, so one shared list is
# enough.
# ---------------------------------------------------------------------------
query_lock = threading.Lock()
retrieved = []  # (tool label, search text, document) for the current query


def _recording(method, label):
    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        docs = method(self, *args, **kwargs)
        term = args[0] if args else kwargs.get('query', '')
        for doc in docs:
            retrieved.append((label, term, doc))
        return docs
    return wrapper


search.VectorIndex.search = _recording(search.VectorIndex.search, 'semantic search')
search.KeywordSearch.search = _recording(search.KeywordSearch.search, 'keyword search')


def collect_documents():
    """Deduplicate the recorded documents, keeping first-retrieved order."""
    docs = {}
    for label, term, doc in retrieved:
        key = str(doc.get('_id', doc.get('file')))
        if key not in docs:
            docs[key] = {
                'file': doc.get('file', 'unknown'),
                'data_type': doc.get('data_type', ''),
                'text': doc.get('text', ''),
                'found_by': [],
            }
        hit = {'tool': label, 'query': str(term)}
        if hit not in docs[key]['found_by']:
            docs[key]['found_by'].append(hit)
    return list(docs.values())


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get('/')
def index():
    return render_template('index.html', patient=PATIENT)


@app.get('/api/status')
def status():
    return jsonify(status=state['status'], error=state['error'])


@app.post('/api/query')
def query():
    if state['status'] != 'ready':
        return jsonify(error='The agent is not ready yet.'), 503

    question = ((request.get_json(silent=True) or {}).get('query') or '').strip()
    if not question:
        return jsonify(error='Please enter a question.'), 400

    with query_lock:
        retrieved.clear()
        try:
            result = state['agent'].invoke(
                {'messages': [{'role': 'user', 'content': question}]})
        except Exception as exc:
            app.logger.exception('Agent query failed')
            return jsonify(error=f'The agent failed: {type(exc).__name__}: {exc}'), 500
        documents = collect_documents()

    answer = result['messages'][-1].text
    return jsonify(answer=answer, documents=documents)


if __name__ == '__main__':
    threading.Thread(target=build_agent, daemon=True).start()
    # use_reloader=False: the reloader would start a second process and build
    # the agent twice.
    app.run(debug=False, use_reloader=False)
