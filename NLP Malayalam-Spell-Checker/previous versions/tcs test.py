import networkx as nx
import matplotlib.pyplot as plt

# ---------------- DFA Definition ----------------
states = {("q0", "p0"), ("q0", "p1"), ("q1", "p0"), ("q1", "p1")}
alphabet = {"0", "1"}

transitions = {
    (("q0", "p0"), "0"): ("q1", "p0"),
    (("q0", "p0"), "1"): ("q0", "p1"),
    (("q0", "p1"), "0"): ("q1", "p1"),
    (("q0", "p1"), "1"): ("q0", "p0"),
    (("q1", "p0"), "0"): ("q0", "p0"),
    (("q1", "p0"), "1"): ("q1", "p1"),
    (("q1", "p1"), "0"): ("q0", "p1"),
    (("q1", "p1"), "1"): ("q1", "p0"),
}

start = ("q0", "p0")
accept_states = {("q0", "p0")}  # you can change this if needed


# ---------------- DFA Simulation ----------------
def run_dfa(input_string):
    current_state = start
    print(f"Start at state: {current_state}")

    for symbol in input_string:
        if (current_state, symbol) in transitions:
            next_state = transitions[(current_state, symbol)]
            print(f"On input '{symbol}', move from {current_state} → {next_state}")
            current_state = next_state
        else:
            print(f"Rejected: No transition from {current_state} on input '{symbol}'")
            return False

    if current_state in accept_states:
        print(f"Accepted! Ended in state {current_state}")
        return True
    else:
        print(f"Rejected! Ended in state {current_state}")
        return False


# ---------------- DFA Graph Plot ----------------
def plot_dfa():
    G = nx.DiGraph()

    for (state, symbol), next_state in transitions.items():
        G.add_edge(state, next_state, label=symbol)

    pos = nx.spring_layout(G, seed=42)  # stable layout

    # Draw nodes
    nx.draw(G, pos, with_labels=True, node_size=2000,
            node_color="lightblue", font_size=10, font_weight="bold")

    # Draw edge labels
    edge_labels = nx.get_edge_attributes(G, 'label')
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)

    # Highlight start state
    nx.draw_networkx_nodes(G, pos, nodelist=[start], node_color="lightgreen")

    # Highlight accept states
    nx.draw_networkx_nodes(G, pos, nodelist=accept_states, node_color="orange")

    plt.title("DFA State Diagram")
    plt.show()


# ---------------- Main ----------------
if __name__ == "_main_":
    # Example DFA run
    test_string = "1010"  # 🔹 Change this input as needed
    print("\n--- DFA Simulation ---")
    run_dfa(test_string)

    print("\n--- Plotting DFA Graph ---")
    plt.show(block=True)