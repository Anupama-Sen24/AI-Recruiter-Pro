import json
import httpx
from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END
from loguru import logger

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3"

class InterviewState(TypedDict):
    messages: List[Dict[str, str]] # [{'role': 'ai'|'candidate', 'content': '...'}]
    mode: str
    difficulty: str
    resume_context: str
    job_context: str
    is_completed: bool
    feedback: str
    communication_score: float
    technical_score: float

async def ask_question_node(state: InterviewState):
    """Generates the next interview question using Llama 3."""
    history = "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in state["messages"]])
    
    prompt = f"""You are an expert interviewer conducting a {state['mode']} interview at a {state['difficulty']} level.

Candidate's Context:
{state['resume_context']}

Job Description:
{state['job_context']}

Interview History:
{history}

Based on the history, what is the NEXT logical question to ask the candidate? 
Ensure the question aligns with the {state['mode']} interview style and {state['difficulty']} difficulty.
If the candidate just answered a question, probe deeper or move to the next topic.
DO NOT include conversational filler, greetings, or acknowledgements. Output ONLY the question text.
"""
    
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            res = await client.post(OLLAMA_URL, json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.7}
            })
            res.raise_for_status()
            question = res.json().get("response", "").strip()
    except Exception as e:
        logger.error(f"Ollama error: {e}")
        question = "I'm having trouble connecting to my thought process right now. Let's pause for a moment."

    new_messages = state["messages"] + [{"role": "ai", "content": question}]
    return {"messages": new_messages}

async def evaluate_interview_node(state: InterviewState):
    """Evaluates the entire interview transcript to generate scores and feedback."""
    history = "\n".join([f"{msg['role'].capitalize()}: {msg['content']}" for msg in state["messages"]])
    
    prompt = f"""You are an expert interviewer evaluating a completed {state['mode']} interview.
Transcript:
{history}

Evaluate the candidate's performance. You MUST return ONLY a raw JSON object with no markdown formatting or extra text.
Format:
{{"communication_score": float (0-100), "technical_score": float (0-100), "detailed_feedback": "string"}}
"""

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            res = await client.post(OLLAMA_URL, json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.1}
            })
            res.raise_for_status()
            result_text = res.json().get("response", "").strip()
            
            # Very basic JSON cleanup if Ollama includes markdown
            if result_text.startswith("```json"):
                result_text = result_text[7:-3]
            
            evaluation = json.loads(result_text)
            return {
                "communication_score": float(evaluation.get("communication_score", 0.0)),
                "technical_score": float(evaluation.get("technical_score", 0.0)),
                "feedback": evaluation.get("detailed_feedback", "Feedback generation failed.")
            }
    except Exception as e:
        logger.error(f"Evaluation error: {e}")
        return {
            "communication_score": 0.0,
            "technical_score": 0.0,
            "feedback": "Failed to generate evaluation due to AI service error."
        }

def route_next_step(state: InterviewState):
    if state.get("is_completed", False):
        return "evaluate"
    return END

# Build the Graph
workflow = StateGraph(InterviewState)

workflow.add_node("ask", ask_question_node)
workflow.add_node("evaluate", evaluate_interview_node)

# Conditional routing from the entry point? 
# Usually, LangGraph executes nodes. We enter at `ask` or `evaluate`.
# For our use case, we invoke a specific node based on the user action.
# Actually, it's easier to use the graph strictly for state tracking, or just call nodes directly.
# Let's set it up as a standard graph:
workflow.set_conditional_entry_point(
    route_next_step,
    {
        "evaluate": "evaluate",
        END: "ask"
    }
)

workflow.add_edge("ask", END)
workflow.add_edge("evaluate", END)

interview_graph = workflow.compile()
