import pandas as pd
from pymongo import MongoClient
from pymongo.operations import SearchIndexModel
from anthropic import Anthropic
import dotenv
import os

dotenv.load_dotenv()

class PatientData:
    def __init__(self, patient_name, data_dir='patient_data'):
        # exit if patient cannot be found
        if patient_name not in os.listdir(data_dir):
            print('patient not found')
            return
        # load text files
        self.text_docs = []
        self.structured_docs = []
        text_dir = '/'.join([data_dir, patient_name, 'raw_data', 'documents'])
        for file_name in os.listdir(text_dir):
            file_path = text_dir + '/' + file_name
            with open(file_path, 'r') as text_file:
                new_doc = {'file': file_name, 'patient': patient_name, 'data_type': 'text', 'text': text_file.read()}
                self.text_docs.append(new_doc)
        # load structured files
        structured_dir = '/'.join([data_dir, patient_name, 'raw_data', 'structured'])
        for file_name in os.listdir(structured_dir):
            if file_name.split('.')[-1] != 'csv':
                continue
            file_path = structured_dir + '/' + file_name
            json_doc = pd.read_csv(file_path).to_json()
            new_doc = {'file': file_name, 'patient': patient_name, 'data_type': 'tabular', 'text': json_doc}
            self.structured_docs.append(new_doc) 
    

    def get_text_docs(self):
        return self.text_docs

    def get_structured_docs(self):
        return self.structured_docs


class LLMInterface:
    def __init__(self):
        key = os.environ.get("ANTHROPIC_API_KEY")
        self.client = Anthropic(api_key=key)

    def make_call(self, prompt):
        message = self.client.messages.create(
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            model="claude-opus-5-5",
        )
        return " ".join([block.text for block in message.content if block.type=='text'])


class MongoDBInterface:
    def __init__(self, uri='localhost:27017', db='caduceus'):
        self.client = MongoClient(host=uri)
        self.db = self.client.get_database(db)

    def retrieve_documents(self, patient_name, collection='patients'):
        patient_data = self.db.get_collection(collection)
        return list(patient_data.find({'patient': patient_name}))

    def keyword_search(self, patient_name, search_term, collection='patients'):
        patient_data = self.db.get_collection(collection)
        result = patient_data.find({"patient": patient_name, "text": {"$regex": search_term}})
        return(list(result))

    def add_data(self, patient_obj, collection='patients'):
        patient_data = self.db.get_collection(collection)
        patient_data.insert_many(patient_obj.get_text_docs())
        patient_data.insert_many(patient_obj.get_structured_docs())


if __name__ == '__main__':
    db_interface = MongoDBInterface()
    patient_data = PatientData('patient2')
    db_interface.add_data(patient_data)

        