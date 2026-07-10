from typing import AsyncGenerator, Dict, Any
from agents.graph import build_unstructured_graph

class ToolAgent:
    """
    ToolAgent is a runtime adapter between the API/UI layer
    and the LangGraph agentic pipeline.

    - Owns graph lifecycle
    - Handles streaming
    - Exposes only safe final output
    - Future-ready for structured + hybrid graphs
    """

    def __init__(self):
       
        self.graph = build_unstructured_graph()
        self.enable_streaming = True
        self.enable_metadata = True

        print("✅ ToolAgent initialized with unstructured LangGraph")

    def run(self, user_query: str) -> Dict[str, Any]:
        """
        Run the agentic pipeline and return final response + metadata.
        Used by non-streaming clients or tests.
        """

        state = {
            "user_query": user_query
        }

        final_state = self.graph.invoke(state)

        return {
            "final_response": final_state.get(
                "final_response",
                "The requested information is not available in the official records."
            ),
            "response_meta": final_state.get("response_meta", {}),
            "routing_plan": final_state.get("routing_plan", {})
        }

    async def stream_llm(
        self,
        messages: list,
        user_input: str
    ) -> AsyncGenerator[str, None]:
        """
        Streaming adapter.

        - Runs LangGraph synchronously
        - Streams ONLY the final user-facing response
        - Keeps UI simple and safe
        """

        state = {
            "user_query": user_input
        }


        final_state = self.graph.invoke(state)

        final_response = final_state.get(
            "final_answer",
            "The requested information is not available in the official records."
        )

        for ch in final_response:
            yield ch

    def _select_graph(self, state: Dict[str, Any]):
        """
        FUTURE:
        Decide whether to run:
        - unstructured graph
        - structured graph
        - hybrid graph
        """
        return self.graph

    def _retry_strategy(self, state: Dict[str, Any]):
        """
        FUTURE:
        Implement retry / fallback / clarification strategy.
        """
        return state
