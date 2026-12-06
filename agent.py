from deepagents import create_deep_agent
import tools
import utils

class AgentBuilder:
    def __init__(self, patient_name):
        db_interface = utils.MongoDBInterface()
        data = db_interface.retrieve_documents(patient_name)
        literature = db_interface.retrieve_literature()
        self.semantic_search_function = tools.build_semantic_search(data)
        self.keyword_search_function = tools.build_keyword_search(data)
        self.literature_search_function = tools.build_literature_search(literature)

    def build_agent(self, use_literature=True):
        if use_literature:
            agent = create_deep_agent(
                model="anthropic:claude-opus-5",
                tools=[self.semantic_search_function, self.keyword_search_function, self.literature_search_function],
                system_prompt="Answer all questions about the patient's condition thoroughly without exposing protected health information"
            )
        else:
            agent = create_deep_agent(
                model="anthropic:claude-opus-5",
                tools=[self.semantic_search_function, self.keyword_search_function],
                system_prompt="Answer all questions about the patient's condition thoroughly without exposing protected health information"
            )
        return agent

if __name__ == '__main__':
    agent_builder = AgentBuilder('patient1')
    agent = agent_builder.build_agent(use_literature=True)
    response = agent.invoke({"messages": [{"role": "user", "content": "Have any medications worsened the patient's condition?"}]})
    print(response['messages'][-1].content)