
from langchain_classic.agents import create_tool_calling_agent, AgentExecutor
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.messages import BaseMessage

from config import get_llm

# importing all five journal tools
from journal_tools import (
    analyze_entry,
    save_entry,
    search_journal,
    get_mood_average,
    breathing_exercise
)


# Create the journal agent and connect all tools
def create_journal_agent() -> AgentExecutor:

    llm = get_llm()

    # Collect all available tools
    tools = [
        analyze_entry,
        save_entry,
        search_journal,
        get_mood_average,
        breathing_exercise
    ]

    # Define instructions for the journal assistant
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are a helpful and supportive Journal Assistant.

            Your responsibilities:
            1. Help users understand their emotions and moods.
            2. Analyze journal entries when requested.
            3. Save journal entries when requested.
            4. Search previous journal entries when requested.
            5. Calculate average mood scores when requested.
            6. Suggest breathing exercises when users need relaxation.

            Rules:
            - Use the available tools whenever appropriate.
            - Do not invent information about previous journal entries.
            - Be supportive, friendly and respectful.
            - Give simple and understandable answers.
            - Never judge the user's feelings.
            """
        ),

        # Maintain previous conversation messages
        MessagesPlaceholder(variable_name="chat_history"),

        # Receive the user's current message
        ("human", "{input}"),

        # Required by the tool-calling agent
        MessagesPlaceholder(variable_name="agent_scratchpad")
    ])

    # Create an agent that can call the five tools
    agent = create_tool_calling_agent(
        llm,
        tools,
        prompt
    )

    # Execute the agent and its tools
    agent_executor = AgentExecutor(
        agent=agent,
        tools=tools,
        verbose=True
    )

    return agent_executor


# Send user input to the agent and get its response
def chat_with_agent(
    agent_executor: AgentExecutor,
    user_input: str,
    chat_history: list[BaseMessage]
) -> str:

    # Invoke the agent with conversation history
    response = agent_executor.invoke({
        "input": user_input,
        "chat_history": chat_history
    })

    return response["output"]


def check_input(user_input: str) -> tuple[bool, str]:

    user_input = user_input.strip()

    if not user_input:
        return False, " enter something..."

    return True, user_input


# Clean the agent's final response
def check_output(response: str) -> str:


    response = response.strip()

    if not response:
        return "Sorry, I could not generate a response."

    return response
