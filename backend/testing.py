from agents.graph import build_graph
from agents.state import AgentState

def run_graph_test(user_query: str):
    print("\n" + "=" * 80)
    print("USER QUERY:", user_query)
    print("=" * 80)

    graph = build_graph()

    # Initial state EXACTLY like ToolAgent would pass
    state = AgentState(
        user_query=user_query,
        retry_count=0
    )

    final_state = graph.invoke(state)

    print("\n--- FINAL STATE ---")
    for k, v in final_state.items():
        print(f"{k}: {v}")

    print("\nFINAL ANSWER:")
    print(final_state.get("final_answer"))

if __name__ == "__main__":
    run_graph_test("what is fee for bca")
    run_graph_test("what is the first period in day order 1 ")
