import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
from azure.ai.agents.models import AzureAISearchTool, AzureAISearchQueryType
from azure.ai.projects.models import ConnectionType

def get_project_endpoint() -> str:
    endpoint = os.getenv("PROJECT_ENDPOINT")
    if not endpoint:
        raise EnvironmentError("PROJECT_ENDPOINT is not set in the environment.")
    return endpoint


def create_project_client(endpoint: str) -> AIProjectClient:
    return AIProjectClient(
        endpoint=endpoint, 
        credential=DefaultAzureCredential()
    )


def load_ai_search_tool(client: AIProjectClient) -> AzureAISearchTool:
    # Define the Azure AI Search connection ID and index name
    azure_ai_conn_id = client.connections.get_default(ConnectionType.AZURE_AI_SEARCH).id
    
    # find the index name in your AI Search Azure resource page under Search Management -> Indexes
    index_name = "company-docs"

    # Initialize the Azure AI Search tool
    ai_search = AzureAISearchTool(
        index_connection_id=azure_ai_conn_id,
        index_name=index_name,
        query_type=AzureAISearchQueryType.SIMPLE,  # Use SIMPLE query type
        top_k=5,  # Retrieve the top 5 results
        filter="",  # Optional filter for search results
    )

    return ai_search


def create_agent(
        client: AIProjectClient, 
        model_name: str,
        instructions: str,
        agent_name: str,
        agent_env_key: str,
        ai_search_tool: AzureAISearchTool
    ):
    agent = client.agents.create_agent(
        model=model_name,
        name=agent_name,
        tools=ai_search_tool.definitions,
        tool_resources=ai_search_tool.resources,
        instructions=instructions
    )
    with open(".env", "a") as f:
        f.write(f"\n{agent_env_key}={agent.id}")
    return agent


def update_agent(
        client: AIProjectClient, 
        model_name: str,
        instructions: str,
        agent_id: str, 
        agent_name: str,
        ai_search_tool: AzureAISearchTool
    ):
    return client.agents.update_agent(
        agent_id=agent_id,
        model=model_name,
        name=agent_name,
        tools=ai_search_tool.definitions,
        tool_resources=ai_search_tool.resources,
        instructions=instructions
    )


def main():
    # Load environment variables from .env
    load_dotenv(dotenv_path='.env')

    # Set constants
    MODEL_NAME = "gpt-4.1"
    AGENT_NAME = "Customer Support Agent"
    AGENT_ENV_KEY = "CUSTOMER_SUPPORT_AGENT_ID"
    INSTRUCTIONS = "Search for the answers to the questions about the U2U IT Training Company using Bing."

    
    endpoint = get_project_endpoint()
    client = create_project_client(endpoint)
    tool = load_ai_search_tool(client)

    agent_id = os.getenv(AGENT_ENV_KEY)

    if not agent_id:
        agent = create_agent(
            client=client, 
            model_name=MODEL_NAME,
            instructions=INSTRUCTIONS,
            agent_name=AGENT_NAME,
            agent_env_key=AGENT_ENV_KEY,
            ai_search_tool=tool,
        )
    else:
        agent = update_agent(
            client=client, 
            model_name=MODEL_NAME,
            instructions=INSTRUCTIONS,
            agent_id=agent_id,
            agent_name=AGENT_NAME,
            ai_search_tool=tool,
        )

    print(f"{AGENT_NAME} ready with ID: {agent.id}")


if __name__ == "__main__":
    main()