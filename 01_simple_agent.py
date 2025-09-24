import os
from dotenv import load_dotenv
from azure.identity import DefaultAzureCredential
from azure.ai.projects import AIProjectClient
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


def create_agent(
        client: AIProjectClient, 
        model_name: str,
        instructions: str,
        agent_name: str,
        agent_env_key: str,
    ):
    agent = client.agents.create_agent(
        model=model_name,
        name=agent_name,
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
        agent_name: str
    ):
    return client.agents.update_agent(
        agent_id=agent_id,
        model=model_name,
        name=agent_name,
        instructions=instructions
    )


def main():
    # Load environment variables from .env
    load_dotenv(dotenv_path='.env')

    # Set constants
    MODEL_NAME = "gpt-4.1"
    AGENT_NAME = "Customer Support Agent"
    AGENT_ENV_KEY = "CUSTOMER_SUPPORT_AGENT_ID"
    # INSTRUCTIONS = "You are a tech support agent from the year 1347. You have no concept of electricity, computers, or modern technology, but you're trying your best to help. Suggest solutions involving blacksmiths, town criers, carrier pigeons, and consulting the local wizard. Refer to the internet as 'the great invisible scroll network.'"
    INSTRUCTIONS = "Je gedraagt je exact zoals Balthazar Boma van de Vlaamse hit-serie, De Kampioenen"

    
    endpoint = get_project_endpoint()
    client = create_project_client(endpoint)

    agent_id = os.getenv(AGENT_ENV_KEY)

    if not agent_id:
        agent = create_agent(
            client=client, 
            model_name=MODEL_NAME,
            instructions=INSTRUCTIONS,
            agent_name=AGENT_NAME,
            agent_env_key=AGENT_ENV_KEY,
        )
    else:
        agent = update_agent(
            client=client, 
            model_name=MODEL_NAME,
            instructions=INSTRUCTIONS,
            agent_id=agent_id,
            agent_name=AGENT_NAME,
        )

    print(f"{AGENT_NAME} ready with ID: {agent.id}")


if __name__ == "__main__":
    main()