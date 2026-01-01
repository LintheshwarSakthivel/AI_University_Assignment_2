import warnings
import asyncio
import json
from google.adk import Runner
from google.adk.agents import LlmAgent
from google.adk.sessions import InMemorySessionService
from google.genai import types
from google.adk.models.lite_llm import LiteLlm
from litellm import close_litellm_async_clients

from tools.document_loader import load_pdf_documents
from tools.vector_store_initialiser import build_vectorstore
from tools.vector_store_retriever import query_vectorstore
from tools.format_output import format_output
from constants import constants
from app.logging_config import setup_logging, logger

# Set up logging at the start of the application
setup_logging()

warnings.filterwarnings(
    "ignore",
    category=RuntimeWarning,
)

async def main():
    """
    The main entry point for the agent application.
    Initializes and runs the agent, handling user queries for document loading and question answering.
    """
    logger.info("Starting agent application...")

    # creating ADK agent 
    agent = LlmAgent(
        name=constants.AGENT_NAME,
        model=LiteLlm(model=constants.MODEL_NAME),
        tools=[load_pdf_documents, query_vectorstore, format_output]
    )

    # Set up session service and runner 
    session_service = InMemorySessionService()
    runner = Runner(
        app_name=constants.APP_NAME,
        agent=agent,
        session_service=session_service
    )

    #create a session
    user_id = constants.DEFAULT_USER_ID
    session_id = constants.DEFAULT_SESSION_ID
    await session_service.create_session(
        app_name=constants.APP_NAME,
        user_id=user_id,
        session_id=session_id
    )
    logger.info("Created session %s for user %s", session_id, user_id)

    # Get input from the user
    user_query = input("Enter your query: ")

    # If the user is asking a question, first retrieve context from the vector store.
    if constants.LOAD_COMMAND not in user_query.lower():
        logger.info("Retrieving context from vector store for query: '%s'", user_query)
        context = query_vectorstore(user_query)
        
        # Augment the user's query with the retrieved context
        augmented_query = constants.AGENT_INSTRUCTIONS.format(
            context=context,
            user_query=user_query
        )
        
        new_message = types.Content(
            parts=[types.Part(text=augmented_query)],
            role="user",
        )
    else:
        logger.info("Load command detected. Passing query directly to agent.")
        # If the user wants to load documents, pass the query directly.
        new_message = types.Content(
            parts=[types.Part(text=user_query)],
            role="user",
        )

    # Run the agent and process events
    events = runner.run(
        user_id=user_id,
        session_id=session_id,
        new_message=new_message,
    )

    # If the user was loading documents, find the tool output and build the vector store.
    if constants.LOAD_COMMAND in user_query.lower():
        docs = []
        for event in events:
            if (
                event.content.parts
                and event.content.parts[0].function_response
                and event.content.parts[0].function_response.name == "load_pdf_documents"
            ):
                response = event.content.parts[0].function_response.response
                if response and "result" in response:
                    docs = response["result"]
                    break  # Found the documents, no need to loop further
        
        if docs:
            logger.info("Building vector store...")
            build_vectorstore(docs, directory=constants.VECTORSTORE_DIRECTORY)
            logger.info("Vector store built successfully in the '%s' directory.", constants.VECTORSTORE_DIRECTORY)
        else:
            logger.warning("Could not find loaded documents in the agent's response.")

    # If the user was asking a question, find the final text response.
    else:
        final_response = ""
        for event in events:
            if event.content and event.content.parts and event.content.parts[0].text:
                final_response = event.content.parts[0].text

        if final_response:
            logger.info("Agent generated a final response.")
            try:
                # The agent might wrap the final formatted response in JSON, so we parse it.
                data = json.loads(final_response)
                if isinstance(data, dict):
                    # Pretty print the JSON
                    print(json.dumps(data, indent=4))
                else:
                    print(final_response)
            except json.JSONDecodeError:
                # If it's not JSON, it's likely the already formatted string.
                print(f'\n{final_response} \n')
        else:
            logger.warning("The agent did not provide a final text response.")
    
    await close_litellm_async_clients()
    logger.info("Application finished running.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Application interrupted by user. Shutting down.")
    except Exception as e:
        logger.critical("An unhandled exception occurred: %s", e, exc_info=True)