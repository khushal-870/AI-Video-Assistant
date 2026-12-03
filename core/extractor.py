
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough, RunnableLambda
import os


def get_llm():
    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        groq_api_key=os.getenv("GROQ_API_KEY"),
        temperature=0.2,
        max_tokens=1500
    )


def build_chain(system_prompt: str):
    llm = get_llm()

    return (
        RunnablePassthrough()
        | RunnableLambda(lambda x: {"text": x})
        | ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            ("human", "{text}")
        ])
        | llm
        | StrOutputParser()
    )


def extract_all_details(transcript: str) -> str:

    chain = build_chain(
        """You are an expert meeting analyst.

Analyze the meeting transcript and extract these three sections:

1. ACTION ITEMS
For each action item provide:
- Task description
- Owner (if mentioned)
- Deadline (if mentioned, otherwise write 'Not specified')

2. KEY DECISIONS
Extract all important decisions made during the meeting.

3. OPEN QUESTIONS
Extract unresolved questions and topics requiring follow-up.

Use numbered lists under each heading.
Do not invent information.
If a section has no results, write 'None found'.

Keep the response concise and accurate."""
    )

    return chain.invoke(transcript)


# Individual functions retained for compatibility
# with other parts of your project.

def extract_action_items(transcript: str) -> str:
    chain = build_chain(
        """Extract all action items from the meeting transcript.

For each provide:
- Task description
- Owner
- Deadline (or 'Not specified')

Use a numbered list.
Do not invent information.
If none found, say 'No action items found.'"""
    )

    return chain.invoke(transcript)


def extract_key_decisions(transcript: str) -> str:
    chain = build_chain(
        """Extract all key decisions made in the meeting.
Use a numbered list.
Do not invent information.
If none found, say 'No key decisions found.'"""
    )

    return chain.invoke(transcript)


def extract_questions(transcript: str) -> str:
    chain = build_chain(
        """Extract all unresolved questions or topics needing follow-up.
Use a numbered list.
Do not invent information.
If none found, say 'No open questions found.'"""
    )

    return chain.invoke(transcript)
