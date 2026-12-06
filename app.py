"""Caduceus dashboard.

Usage:  python app.py [patient_name]      (default: first patient in MongoDB)

Each patient gets an AgentBuilder (patient data + literature indexes), created
in a background thread the first time that patient is selected and cached
afterwards. The page shows a loading screen until /api/status reports that the
patient is ready. Two agents are built from each AgentBuilder, with and without
the literature tool, and each query picks one according to the
"Include literature" toggle.
"""
import functools
import json
import sys
import threading

from flask import Flask, Response, jsonify, render_template, request, stream_with_context

import search
import utils
import agent as agent_module

app = Flask(__name__)


def list_patients():
    """Patients that have records in MongoDB (see MongoDBInterface.add_data)."""
    return sorted(utils.MongoDBInterface().db.get_collection('patients').distinct('patient'))


# ---------------------------------------------------------------------------
# Per-patient agent state, built in the background on first use
#   patients[name] = {'status': 'building'|'ready'|'error', 'error': str|None,
#                     'agents': {True: agent with literature, False: without}}
# ---------------------------------------------------------------------------
patients = {}
patients_lock = threading.Lock()


def _build(name):
    entry = patients[name]
    try:
        # the slow part (loading data, embedding) happens once, in AgentBuilder
        builder = agent_module.AgentBuilder(name)
        # building an agent from it is cheap, so prepare both variants now
        entry['agents'] = {
            True: builder.build_agent(use_literature=True),
            False: builder.build_agent(use_literature=False),
        }
        entry['status'] = 'ready'
    except Exception as exc:  # surface the failure on the loading screen
        app.logger.exception('Agent build failed for %s', name)
        entry['error'] = f'{type(exc).__name__}: {exc}'
        entry['status'] = 'error'


def ensure_building(name):
    """Start building `name`'s agents unless already built or in progress.
    A previous failed build is retried."""
    with patients_lock:
        entry = patients.get(name)
        if entry is None or entry['status'] == 'error':
            patients[name] = {'status': 'building', 'error': None, 'agents': {}}
            threading.Thread(target=_build, args=(name,), daemon=True).start()
        return patients[name]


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
            # the literature tool also uses VectorIndex; label it separately
            doc_label = 'literature search' if doc.get('data_type') == 'literature' else label
            retrieved.append((doc_label, term, doc))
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
                # patient records have 'file'; literature chunks have 'paper'
                'file': doc.get('file') or doc.get('paper') or 'unknown',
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
DEFAULT_PATIENT = sys.argv[1] if len(sys.argv) > 1 else None


@app.get('/')
def index():
    try:
        names = list_patients()
    except Exception as exc:
        app.logger.exception('Could not list patients')
        return (f'Could not read the patient list from MongoDB '
                f'({type(exc).__name__}: {exc}). Is MongoDB running?'), 500
    if not names:
        return 'No patients found in MongoDB. Load one with MongoDBInterface.add_data().', 500

    # ?patient=... in the URL keeps the selection across page reloads
    patient = request.args.get('patient') or DEFAULT_PATIENT
    if patient not in names:
        patient = names[0]
    ensure_building(patient)
    return render_template('index.html', patient=patient, patients=names)


@app.post('/api/load')
def load():
    """Select a patient: starts building their agent if needed."""
    name = (request.get_json(silent=True) or {}).get('patient')
    if name not in list_patients():
        return jsonify(error=f'Unknown patient: {name}'), 404
    entry = ensure_building(name)
    return jsonify(status=entry['status'], error=entry['error'])


@app.get('/api/status')
def status():
    entry = patients.get(request.args.get('patient'))
    if entry is None:
        return jsonify(error='That patient has not been loaded.'), 404
    return jsonify(status=entry['status'], error=entry['error'])


@app.post('/api/query')
def query():
    payload = request.get_json(silent=True) or {}
    entry = patients.get(payload.get('patient'))
    if entry is None or entry['status'] != 'ready':
        return jsonify(error="This patient's agent is not ready yet."), 503

    question = (payload.get('query') or '').strip()
    if not question:
        return jsonify(error='Please enter a question.'), 400
    agent = entry['agents'][bool(payload.get('use_literature', True))]

    def generate():
        # One JSON object per line (NDJSON): "token" events while the model
        # writes, then a single "documents" event (or an "error" event).
        with query_lock:
            retrieved.clear()
            try:
                for chunk, metadata in agent.stream(
                        {'messages': [{'role': 'user', 'content': question}]},
                        stream_mode='messages'):
                    # only text from the main agent's model calls, not tool output
                    if metadata.get('langgraph_node') == 'model' and chunk.text:
                        yield json.dumps({'type': 'token', 'text': chunk.text}) + '\n'
                yield json.dumps({'type': 'documents', 'documents': collect_documents()}) + '\n'
            except Exception as exc:
                app.logger.exception('Agent query failed')
                yield json.dumps({'type': 'error',
                                  'error': f'The agent failed: {type(exc).__name__}: {exc}'}) + '\n'

    return Response(stream_with_context(generate()), mimetype='application/x-ndjson')


if __name__ == '__main__':
    # start on the default patient's agent right away, before a browser connects
    try:
        names = list_patients()
        if names:
            ensure_building(DEFAULT_PATIENT if DEFAULT_PATIENT in names else names[0])
    except Exception:
        app.logger.exception('Could not list patients at startup')
    # use_reloader=False: the reloader would start a second process and build
    # the agents twice.
    app.run(debug=False, use_reloader=False)
