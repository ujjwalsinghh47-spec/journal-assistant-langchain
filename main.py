# Import guardrail functions
from guardrails import check_input, check_output
from langchain_core.messages import HumanMessage, AIMessage

# Import storage initialization
from journal_storage import initialize_storage

# Import agent functions
from journal_agent import (
    create_journal_agent,
    chat_with_agent,
    check_input,
    check_output
)


# Start the Journal Assistant application
def main() -> None:

    # Initialize SQLite and ChromaDB
    initialize_storage()

    # Create the journal agent
    agent_executor = create_journal_agent()

    # Maintain conversation history
    chat_history = []

    print("\n===================================")
    print("       JOURNAL ASSISTANT")
    print("===================================")
    print("Welcome! How are you feeling today?")
    print("Type 'exit' to close the application.\n")

    # Continuously accept user messages
    while True:

        user_input = input("You: ")

        # Exit the application
        if user_input.strip().lower() == "exit":
            print("\nJournal Assistant: Goodbye! Take care.")
            break

        # Validate user input
        is_valid, message = check_input(user_input)

        if not is_valid:
            print(f"\nJournal Assistant: {message}\n")
            continue

        # Get response from the agent
        response = chat_with_agent(
            agent_executor,
            message,
            chat_history
        )

        # Clean the agent's response
        response = check_output(response)

        # Display assistant response
        print(f"\nJournal Assistant: {response}\n")

        # Add user message to conversation history
        chat_history.append(HumanMessage(content=message))

        # Add assistant response to conversation history
        chat_history.append(AIMessage(content=response))


# Run the application
if __name__ == "__main__":
    main()
