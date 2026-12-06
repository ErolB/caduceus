from deepagents import create_deep_agent
import tools
import utils

def build_agent(patient_name):
    db_interface = utils.MongoDBInterface()
    data = db_interface.retrieve_documents(patient_name)
    semantic_search_function = tools.build_vector_search(data)
    keyword_search_function = tools.build_keyword_search(data)
    agent = create_deep_agent(
        model="anthropic:claude-opus-5",
        tools=[semantic_search_function, keyword_search_function],
        system_prompt="Answer all questions about the patient's condition thoroughly"
    )
    return agent

if __name__ == '__main__':
    agent = build_agent('patient1')
    response = agent.invoke({"messages": [{"role": "user", "content": "Have any medications worsened the patient's condition?"}]})
    print(response['messages'][-1].content)