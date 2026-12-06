# caduceus

A prototype of a tool allowing clinicians to integrate and draw insights from both clinical data and medical literature.

Caduceus loads a patient's records (clinical notes and tabular data) and a collection of medical papers into MongoDB. It then gives a Claude agent tools to search them. A Flask dashboard lets you ask questions about a patient. It streams the agent's answer and lists the documents the agent retrieved.

> **All patient data in this repository is synthetic.** The patients in `patient_data/` are fictional. See the README in each patient's `raw_data/` folder.

## How it works

```
patient_data/<patient>/raw_data/   ──PatientData──┐
                                                   ├──► MongoDB (caduceus db) ──► AgentBuilder ──► Flask dashboard
literature/*.pdf  ──Literature (chunked)──────────┘                                  │
                                                                                      ├─ semantic_search   (Voyage embeddings, patient records)
                                                                                      ├─ keyword_search    (substring match, patient records)
                                                                                      └─ literature_search (Voyage embeddings, papers; optional)
```

| File | Purpose |
|---|---|
| `utils.py` | `PatientData` loads a patient's text documents and CSV files. `Literature` extracts text from PDFs and splits it into chunks. `MongoDBInterface` stores and retrieves both. |
| `search.py` | `VectorIndex` (Voyage AI embeddings, nearest-neighbor search) and `KeywordSearch`. |
| `tools.py` | Wraps the searches as LangChain tools for the agent. |
| `agent.py` | `AgentBuilder` loads a patient's data and the literature, builds the search indexes, and creates a [Deep Agents](https://github.com/langchain-ai/deepagents) agent with or without literature search. |
| `app.py`, `templates/index.html` | The Flask dashboard. |

## Requirements

- Python 3.12
- MongoDB running locally on `localhost:27017`
- An [Anthropic API key](https://console.anthropic.com/) for the agent and a [Voyage AI API key](https://www.voyageai.com/) for embeddings

Install the Python packages:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project folder. It is listed in `.gitignore`, so it won't be committed.

```
ANTHROPIC_API_KEY=your-anthropic-key
VOYAGE_API_KEY=your-voyage-key
```

## Loading data into MongoDB

The dashboard reads from the `patients` and `literature` collections of the `caduceus` database, so load them first.

**Patients:** run once per patient.

```python
import utils
db = utils.MongoDBInterface()
db.add_data(utils.PatientData('patient1'))
db.add_data(utils.PatientData('patient2'))
```

**Literature:** extracts and chunks every PDF in `literature/`.

```bash
python utils.py
```

Each of these inserts new documents every time it runs. Run each one only once, or clear the collection first. Otherwise documents are duplicated.

## Running the dashboard

```bash
python app.py              # starts with the first patient in MongoDB
python app.py patient2     # or choose the starting patient
```

Then open <http://127.0.0.1:5000>.

- **Loading screen:** shown while a patient's data and the literature are embedded. This can take a minute. Each patient is built the first time they are selected and cached after that.
- **Patient dropdown** (top left): switches between the patients in MongoDB.
- **Search bar:** ask a question about the selected patient.
- **Include literature** switch: lets the agent search the medical literature as well as the patient's records.
- **Agent response** (left panel): the answer, streamed as it is written.
- **Documents used** (right panel): each document the agent's searches returned, and which search found it. Click a document to see its text.

## Data

- `patient_data/patient1`: stage II hepatocellular carcinoma (synthetic)
- `patient_data/patient2`: chronic hepatitis B (synthetic)

Each patient folder also contains evaluation material: a question set with expected answers, and a list of planted findings. These are not loaded into MongoDB, because only `documents/` and the CSV files in `structured/` are read.

`literature/` holds the PDFs used for literature search.

## License

[MIT](LICENSE)
