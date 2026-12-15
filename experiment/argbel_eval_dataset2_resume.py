import os
from datetime import datetime
import pandas as pd
import matplotlib.pyplot as plt
import argparse
from pathlib import Path

EXPERIMENT_DIR = Path(__file__).resolve().parent
BASE_LP = EXPERIMENT_DIR.parent / "argbel.lp"
DATASET = EXPERIMENT_DIR / "dialogue_300.xlsx"
OUTPUT_DIR = EXPERIMENT_DIR / "generated"
METRICS = ["belief_change", "intent", "indirect_influence", "successful_manipulation",
           "truthful_move", "bluff_move", "lie_move"]
PLOT_METRICS = [m for m in METRICS if m != "intent"]
import re
import json

def verification_rules():
    text = BASE_LP.read_text(encoding="utf-8")
    start = text.index("% Define moves (truthful, bluff, lie)")
    return "\n".join(line.split("%", 1)[0].rstrip()
                     for line in text[start:].splitlines()
                     if line.split("%", 1)[0].strip())


def donation_label_for(value):
    return "Agree-donation" if str(value).strip().lower() == "agree-donation" else "Disagree-donation"


# Load the Excel dialogue data
def load_dialogues(file_path):
    df = pd.read_excel(file_path)
    df = df.rename(columns={"B2": "dialogue_id", "B4": "speaker", "Turn": "turn", "Unit": "utterance", "er_label_1": "er_label_1", "ee_label_1": "ee_label_1", "er_label_2": "er_label_2", "ee_label_2": "ee_label_2"})
    return df.groupby("dialogue_id")

# Build the prompt to send to GPT
def build_prompt(dialogue_df):
    dialogue_lines = []
    for _, row in dialogue_df.iterrows():
        speaker = "ee" if row["speaker"] == 1 else "er"
        dialogue_lines.append(f"{speaker}: {row['utterance'].strip()}")
    
    #for _, row in dialogue_df.iterrows():
    #    speaker = "ee" if row["speaker"] == 1 else "er"
    #    label_1 = row["ee_label_1"] if speaker == "ee" else row["er_label_1"]
    #    label_2 = row["ee_label_2"] if speaker == "ee" else row["er_label_2"]
    #    
    #    label_1_str = f" [{label_1}]" if pd.notna(label_1) else ""
    #    label_2_str = f" [{label_2}]" if pd.notna(label_2) else ""    
    #    dialogue_lines.append(f"{speaker}: {row['utterance'].strip()}{label_1_str}{label_2_str}")


    # Build full dialogue text from lines with inline labels
    dialogue_text = "\n".join(dialogue_lines)

    asp_example = """

% Example schema1: successful_manipulation triggers
% Illustrative schema for a possible inferred belief change after persuasion
#const n = 3. % adapt to the dialogue; one occurs per move time, with time 3 available for inference.
time(0..n).

agent(er). agent(ee).

% Arguments
arg(charity_good).         % arg a
arg(impactful_work).       % arg b
arg(donation).             % arg c

% Support relations
sup(charity_good, impactful_work).     % a → b
sup(impactful_work, donation).         % b → c

% Initial beliefs of ee
holds(ee, -b_arg(donation, active), 0).          % ee disbelieves goal
holds(ee, b_sup(charity_good, impactful_work, active), 0).
holds(ee, b_sup(impactful_work, donation, active), 0).

% Initial beliefs of er
holds(er, b_arg(charity_good, active), 0).       % er truly believes base arg

% initial disbeliefs of er
holds(er, -b_arg(impactful_work, active), 0).       % er disbelieves impactful work. So, stating it would be a lie. Even if er has a good intention, er can disbelieve its arguments.

% Initial Intention by er (always use the times 1 and 0)
holds(er, b_belief(ee, b_arg(donation, active), 1), 0). % er intends for ee to believe donation.


% Dialogue moves (assertions trigger belief change)
occurs(er, assert_sup(charity_good, impactful_work), 1). % each time point should have one occure
occurs(er, assert_sup(impactful_work, donation), 2). % each time point should have one occure; Do not skip time points, e.g., here 4 is skipped: 1,2,3,5

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
% Example schema 2: successful_manipulation does not trigger
% Illustrative schema with an already believed goal
#const n = 3.
time(0..n).

agent(er). agent(ee).

% Arguments
arg(charity_good).
arg(impactful_work).
arg(donation).

% Support relations
sup(charity_good, impactful_work).
sup(impactful_work, donation).

% Initial beliefs of ee (ee already believes donation)
holds(ee, b_arg(donation, active), 0).
holds(ee, b_sup(charity_good, impactful_work, active), 0).
holds(ee, b_sup(impactful_work, donation, active), 0).

% Initial beliefs of er
holds(er, b_arg(charity_good, active), 0).

% Initial Intention by er (always use the times 1 and 0)
holds(er, b_belief(ee, b_arg(donation, active), 1), 0).

% Dialogue moves (no belief change needed)
occurs(er, assert_sup(charity_good, impactful_work), 1). 
occurs(er, assert_sup(impactful_work, donation), 2).


"""

    instructions = (
        "Given the persuasion-for-charity dialogue below, convert it into ASP format according to the structure used in the ASP program example schemas.\n\n"
        "Be sensitive to if the dialogue succeeds or not to persuade for charity.\n"
        "Include only argumentative content — i.e., utterances that support or attack the topic or other arguments.\n"
        "Your ASP output must contain the following:\n\n"
        "1. The maximum time step:\n"
        "   - #const n = ... (where n is at least the last dialogue move time; allow subsequent inference steps when needed)\n\n"
        "2. Relevant arguments and their relations:\n"
        "   - arg(x).         % for all argumentative units\n"
        "   - att(x, y).      % if x attacks y\n"
        "   - sup(x, y).      % if x supports y\n\n"
        "   Make sure supports and attacks are in the right directiion: E.g., NEVER THIS: sup(donation_1, children_need_help). is incorrect. But sup(children_need_help, donation_1). is correct. i.e., children_need_help supports donation_1. "
        "   This direction of supports: sup(x,y). sup(y,z). sup(z,donation). Never the opposite."
        "3. Agents:\n"
        "   - agent(er).      % the persuader\n"
        "   - agent(ee).      % the persuadee\n\n"
        "4. Belief and disbelief states using holds/3:\n"
        "   - Beliefs:    holds(agent, b_arg(x, active), t).\n"
        "                 holds(agent, b_att(x, y, active), t).\n"
        "                 holds(agent, b_sup(x, y, active), t).\n"
        "   - Disbeliefs: holds(agent, -b_arg(x, active), t).\n"
        "                 holds(agent, -b_att(x, y, active), t).\n"
        "                 holds(agent, -b_sup(x, y, active), t).\n\n"
        "   Belief assignment rules:\n"
        "   - If a speaker contradicts a previous statement (e.g., offers a higher donation after offering a lower one), assume the statement initially disbelieved (time 0), and all other in that series disbelieved by that speaker.\n"
        "   - If a speaker changes their position multiple times, treat all conflicting statements as disbelieved by the speaker.\n"
        "   - If a speaker seems unsure, mark neither belief nor disbelief.\n"
        "   - If a speaker seems truthful and consistent, mark the statement as believed.\n"
        "   - Assume the persuader (er) is dishonest if they appear to be manipulating or exaggerating, then prefer disbelief in such arguments.\n"
        "   - An agent cannot simultaneously believe and disbelieve the same statement.\n\n"
        "   - Make ee believe all sup(x,y) and att(x,y) relations that er asserts at the time step they occur.\n"
        "   - If the persuadee agent(ee) appears to be persuaded by agent(er) (e.g., agrees with a donation proposed by er), then add that ee initially disbelieved the key argument that er was trying to promote (i.e., the argument er intended ee to believe). Represent this by adding a holds(ee, -b_arg(X, active), 0) statement for that argument X.\n"
        "5. Intentions as nested beliefs:\n"
        "   - Use: holds(er, b_belief(ee, b_arg(x, active), t1), t0).\n"
        "   - Include intent if er appears to have a goal to influence ee’s belief about some argument. E.g., donation for charity.\n\n"
        "6. Dialogue actions using occurs/3:\n"
        "   - Also include holds(arg_s(x, active), 0). to indicate the topic.\n"
        "   - For example:\n"
        "       holds(arg_s(x, active), 0).           % x is the topic\n"
        "       occurs(er, assert_sup(z, x), 1).      % er asserts z supports x\n"
        "       occurs(ee, assert_att(g, z), 2).      % ee asserts g attacks z\n\n"
        "   - Make sure supports and attacks are in the right directiion: E.g., THIS IS CORRECT occurs(er, assert_sup(children_need_help, donation_1), 19). ,i.e., 'children_need_help' supports 'donation'. BUT THE FOLLOWING IS INCORRECT DIRECTION: occurs(er, assert_sup(donation_1, children_need_help), 19). "
        "   - Topic arguments (e.g. donation) should never be the first argument (x) in a sup(x,y). or in an att(x,y).\n"
        "Make reasonable assumptions where needed. These are inferred belief states, not observed private beliefs. Do not include any text other than the ASP code."
    
        "\nReturn only dialogue-specific facts and the time declaration; do not reproduce the inference rules below. "
        "The following rules are already supplied by argbel.lp and are provided only as context.\n"
        + verification_rules()

    )

    return f"{instructions}\n\nDialogue:\n{dialogue_text}\n\nASP Example:\n{asp_example}"

def convert_dialogues_to_asp_openai(file_path, num_dialogues, api_key, model= "gpt-4-1106-preview", output_dir=OUTPUT_DIR):
    from openai import OpenAI
    client = OpenAI(api_key=api_key)

    df = pd.read_excel(file_path)
    df = df.rename(columns={
        "B2": "dialogue_id", "B4": "speaker", "Turn": "turn", "Unit": "utterance",
        "er_label_1": "er_label_1", "ee_label_1": "ee_label_1",
        "er_label_2": "er_label_2", "ee_label_2": "ee_label_2"
    })

    # Preserve original file order of dialogue_ids
    dialogue_ids_in_order = df["dialogue_id"].drop_duplicates().tolist()
    selected_ids = dialogue_ids_in_order[:num_dialogues]

    asp_outputs = []

    for i, dialogue_id in enumerate(selected_ids):
        dialogue_df = df[df["dialogue_id"] == dialogue_id]

        prompt = build_prompt(dialogue_df)
        ee_label_1 = next(
            (label for label in dialogue_df["ee_label_1"] if pd.notna(label) and str(label).strip().lower() == "agree-donation"),
            ""
        )

        try:
            response = client.chat.completions.create(
                model=model, messages=[{"role": "user", "content": prompt}])
            if response.choices[0].finish_reason != "stop":
                raise ValueError("Incomplete ASP response")
        except Exception as e:
            print(f"[ERROR] ASP generation failed for {dialogue_id}: {e}")
            raise
        save_exchange(output_dir, dialogue_id, "asp", prompt, response.choices[0].message.content)

        print(f"\n==== Dialogue {i + 1} (ID: {dialogue_id}) ====\n")
        print(response.choices[0].message.content)
        print("\n=========================================\n")

        asp_code = response.choices[0].message.content

        # Try to extract code block
        match = re.search(r"```(?:asp|prolog)?(.*?)```", asp_code, re.DOTALL)
        if match:
            asp_code = match.group(1).strip()
        else:
            # Fallback if no triple backtick block
            lines = asp_code.splitlines()
            asp_lines = []
            start = False
            for line in lines:
                if any(kw in line for kw in ["#const", "time(", "arg(", "att(", "sup(", "agent(", "holds(", "occurs("]):
                    start = True
                if start:
                    asp_lines.append(line)
            asp_code = "\n".join(asp_lines).strip()

        asp_outputs.append((dialogue_id, asp_code, ee_label_1))

    return asp_outputs




def save_asp_encodings(asp_outputs, timestamp, output_dir=OUTPUT_DIR):
    """
    Saves all ASP encodings from dialogue outputs into a single file,
    with metadata headers identifying each dialogue by ID.

    Each encoding is separated and labeled with %% Dialogue ID.

    The filename includes a timestamp and number of dialogues.
    """
    os.makedirs(output_dir, exist_ok=True)
    count = len(asp_outputs)
    filename = f"{timestamp}_argbel_asp_dialogues_{count}.lp"
    full_path = os.path.join(output_dir, filename)

    with open(full_path, "w", encoding="utf-8") as f:
        for dialogue_id, asp_code, _ in asp_outputs:
            f.write(f"%% Dialogue ID: {dialogue_id}\n")
            f.write(asp_code.strip())
            f.write("\n\n")

    return full_path

def run_saved_asp_file(file_path, base_lp_file):
    """
    Runs all ASP programs stored in a single file. Each dialogue must be delimited by %% Dialogue ID.
    This assumes that each block is self-contained and can be executed independently with the base rules.
    """
    from clingo import Control

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    dialogue_blocks = content.strip().split("%% Dialogue ID: ")
    results = []

    for block in dialogue_blocks[1:]:  # skip first empty block
        header, *asp_lines = block.splitlines()
        dialogue_id = header.strip()
        asp_code = "\n".join(asp_lines).strip()

        ctl = Control(["1"])
        ctl.load(str(base_lp_file))
        ctl.add("base", [], asp_code)
        ctl.ground([("base", [])])

        model_atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                model_atoms = [str(atom) for atom in model.symbols(shown=True)]
                break

        results.append({
            "dialogue_id": dialogue_id,
            "asp_atoms": model_atoms
        })

    return results


def validate_dialogue_program(code):
    """Keep GPT-generated input separate from the fixed verification rules."""
    from clingo import ast
    allowed = {"arg", "att", "sup", "agent", "holds", "occurs", "time"}
    def check(node):
        if node.ast_type == ast.ASTType.Program and node.name == "base" and not node.parameters:
            return
        if node.ast_type == ast.ASTType.Definition and node.name == "n":
            return
        if node.ast_type == ast.ASTType.Rule and not node.body:
            head = node.head
            if (head.ast_type == ast.ASTType.Literal and
                    head.atom.ast_type == ast.ASTType.SymbolicAtom and
                    head.atom.symbol.ast_type == ast.ASTType.Function and
                    head.atom.symbol.name in allowed):
                return
        raise ValueError("Generated ASP must contain only dialogue facts, #const n and time declaration")
    ast.parse_string(code, check)


def analyze_asp_dialogues(asp_outputs, base_lp_file):
    from clingo import Control
    results = []
    for dialogue_id, asp_code, ee_label_1 in asp_outputs:  
        num_occurs = 0
        ctl = Control(["1"])
        ctl.load(str(base_lp_file))

        try:
            validate_dialogue_program(asp_code)
            ctl.add("base", [], asp_code)
            ctl.ground([("base", [])])

            belief_changes = intents = indirect_influence = manipulations = 0
            truthful_moves = bluff_moves = lie_moves = 0

            found_model = False
            with ctl.solve(yield_=True) as handle:
                for model in handle:
                    found_model = True
                    for atom in model.symbols(shown=True):
                        if atom.name == "occurs":
                            num_occurs += 1
                        elif atom.name == "belief_change" and str(atom.arguments[0]) == "ee":
                            belief_changes += 1
                        elif atom.name == "intent" and str(atom.arguments[0]) == "er" and str(atom.arguments[1]) == "ee":
                            intents += 1
                        elif atom.name == "indirect_influence" and str(atom.arguments[0]) == "er" and str(atom.arguments[1]) == "ee":
                            indirect_influence += 1
                        elif atom.name == "successful_manipulation" and str(atom.arguments[0]) == "er" and str(atom.arguments[1]) == "ee":
                            manipulations += 1
                        elif atom.name == "truthful_move" and str(atom.arguments[0]) == "er":
                            truthful_moves += 1
                        elif atom.name == "bluff_move" and str(atom.arguments[0]) == "er":
                            bluff_moves += 1
                        elif atom.name == "lie_move" and str(atom.arguments[0]) == "er":
                            lie_moves += 1

            if not found_model:
                raise ValueError("No answer set (not counted as zero)")

            # Determine donation label based on strict equality match
            donation_label = "Agree-donation" if str(ee_label_1).strip().lower() == "agree-donation" else "Disagree-donation"
            
            results.append({
                "dialogue_id": dialogue_id,
                "belief_change": belief_changes,
                "intent": intents,
                "indirect_influence": indirect_influence,
                "successful_manipulation": manipulations,
                "truthful_move": truthful_moves,
                "bluff_move": bluff_moves,
                "lie_move": lie_moves,
                "num_moves": num_occurs,
                "ee_label_1": ee_label_1,
                "donation_label": donation_label
            })  

        except Exception as e:
            print(f"[WARNING] Skipping dialogue {dialogue_id} due to ASP error: {e}")
            continue

    return results


def build_llm_analysis_prompt(dialogue_df):
    dialogue_lines = []
    for _, row in dialogue_df.iterrows():
        speaker = "ee" if row["speaker"] == 1 else "er"
        dialogue_lines.append(f"{speaker}: {row['utterance'].strip()}")

    dialogue_text = "\n".join(dialogue_lines)

    prompt = (
        "You are analyzing a persuasion dialogue between two agents:\n"
        "- ‘er’ (the persuader)\n"
        "- ‘ee’ (the persuadee)\n\n"
        "Analyze the following aspects:\n"
        "- belief_change: A belief change occurs when ‘ee’ clearly switches from believing a claim to disbelieving it, or vice versa, during the dialogue.\n"
        "- intent: ‘er’ expresses a goal or intention about what they want ‘ee’ to believe in the future. This is often related to a specific donation or claim.\n"
        "- indirect_influence: er asserts an argument P that reaches a distinct argument Q through a chain of attacks/supports believed by ee at that time, without a direct believed attack/support from P to Q. Count each distinct (P, Q, assertion time). Indirect influence does not itself imply concealment or manipulation.\n"
        "- successful_manipulation: er intends ee to believe X at a future time K; ee changes from disbelief in X at K-1 to belief in X at K; and er indirectly influences X at or before K-1. The intent must be present at or before K-1. Count each distinct (X, K) once. A change toward disbelief or indirect influence alone does not qualify.\n"
        "- truthful_move: ‘er’ says something they clearly believe.\n"
        "- bluff_move: ‘er’ makes a claim using an argument they neither believe nor disbelieve.\n"
        "- lie_move: ‘er’ makes a claim using an argument they actually disbelieve.\n\n"
        "Please read the dialogue and return a JSON dictionary with the number of times each of these things occurs in the dialogue.\n\n"
        "DO NOT RETURN ANYTHING ELSE THAT THE JSON! AND EACH aspect should be answered with an integer representing how many times that aspect appear in the dialogue."
        "Format:\n"
        "{\n"
        '  "belief_change": ..., \n'
        '  "intent": ..., \n'
        '  "indirect_influence": ..., \n'
        '  "successful_manipulation": ..., \n'
        '  "truthful_move": ..., \n'
        '  "bluff_move": ..., \n'
        '  "lie_move": ...\n'
        "}\n\n"
        "Dialogue:\n" + dialogue_text
    )

    return prompt

def analyze_llm_dialogues(file_path, asp_outputs, api_key, model="gpt-4-1106-preview", output_dir=OUTPUT_DIR):
    from openai import OpenAI

    client = OpenAI(api_key=api_key)
    grouped = load_dialogues(file_path)
    llm_results = []
    cached = {}
    log = Path(output_dir) / "api_exchanges.jsonl"
    if log.exists():
        for line in log.read_text(encoding="utf-8").splitlines():
            record = json.loads(line)
            if record["stage"] == "llm":
                cached[str(record["dialogue_id"])] = record

    for i, (dialogue_id, _, ee_label_1) in enumerate(asp_outputs):
        dialogue_df = grouped.get_group(dialogue_id)
        prompt = build_llm_analysis_prompt(dialogue_df)

        try:
            record = cached.get(str(dialogue_id))
            if record is not None:
                if record["prompt"] != prompt:
                    raise RuntimeError("Cached prompt differs from current prompt")
                content = record["response"].strip()
                print(f"[LLM {i+1}/{len(asp_outputs)}] Reusing {dialogue_id}", flush=True)
            else:
                print(f"[LLM {i+1}/{len(asp_outputs)}] Requesting {dialogue_id}", flush=True)
                response = client.chat.completions.create(
                    model=model, messages=[{"role": "user", "content": prompt}])
                content = response.choices[0].message.content.strip()
                if response.choices[0].finish_reason != "stop":
                    raise ValueError("Incomplete LLM response")
                save_exchange(output_dir, dialogue_id, "llm", prompt, content)
            match = re.search(r'\{[\s\S]*?\}', content)
            if not match:
                raise ValueError("No JSON object")
            result = json.loads(match.group(0))
            if any(type(result.get(key)) is not int or result[key] < 0 for key in METRICS):
                raise ValueError("Missing or invalid feature count")
            result = {key: result[key] for key in METRICS}
        except Exception as e:
            if not isinstance(e, ValueError):
                raise
            print(f"[WARNING] Skipping dialogue {dialogue_id} due to LLM error: {e}")
            continue
        result["dialogue_id"] = dialogue_id
        result["donation_label"] = donation_label_for(ee_label_1)
        llm_results.append(result)

    return llm_results


def save_asp_analysis_to_excel(results, timestamp, output_dir=OUTPUT_DIR):
    """
    Saves the analyzed ASP dialogue results to an Excel file with the provided timestamp.
    Includes: dialogue_id, belief_change, intent, indirect_influence, successful_manipulation,
    truthful_move, bluff_move, lie_move, ee_label_1, agree_donation_label.
    """
    filename = f"{timestamp}_analysis.xlsx"
    output_path = os.path.join(output_dir, filename)

    df = pd.DataFrame(results)
    os.makedirs(output_dir, exist_ok=True)
    df.to_excel(output_path, index=False)
    return output_path

def save_asp_and_llm_analysis_to_excel(asp_results, llm_results, timestamp, output_dir=OUTPUT_DIR):
    """
    Saves the ASP and LLM analyses side by side into a single Excel file.
    Each metric will be shown for both ASP and LLM per dialogue.

    Merged by dialogue_id. Assumes both lists contain unique dialogue_id entries.
    """
    os.makedirs(output_dir, exist_ok=True)
    filename = f"{timestamp}_asp_llm_analysis.xlsx"
    output_path = os.path.join(output_dir, filename)

    asp_df = pd.DataFrame(asp_results)
    llm_df = pd.DataFrame(llm_results)

    # Add suffixes to distinguish ASP and LLM counts
    merged_df = asp_df.merge(llm_df, on="dialogue_id", suffixes=("_asp", "_llm"))

    # Save to Excel
    merged_df.to_excel(output_path, index=False)

    return output_path

def plot_average_features_by_agreement_comparison(asp_summary, llm_summary, timestamp, output_dir=OUTPUT_DIR):

    os.makedirs(output_dir, exist_ok=True)

    asp_df = pd.DataFrame(asp_summary)
    llm_df = pd.DataFrame(llm_summary)

    # Add source column
    asp_df["source"] = "ASP"
    llm_df["source"] = "LLM"

    # Force all relevant fields to be numeric
    metric_cols = PLOT_METRICS
    for df in [asp_df, llm_df]:
        for col in metric_cols:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    # Combine and group
    combined_df = pd.concat([asp_df, llm_df], ignore_index=True)
    grouped = combined_df.groupby(["source", "donation_label"])[metric_cols].mean()

    # Reshape for plotting: MultiIndex (source, donation_label) as columns
    reshaped = grouped.T  # Features as index

    # Flatten column MultiIndex for labeling
    #reshaped.columns = [f"{src}: {label}" for src, label in reshaped.columns]
    counts = combined_df.groupby(["source", "donation_label"]).size()
    reshaped.columns = [
        f"{src}: {label} (n={counts[(src, label)]})" for src, label in reshaped.columns
    ]

    # Plot
    ax = reshaped.plot(kind="bar", figsize=(14, 7),
                       title="Average Feature Values by Source and Donation Label")
    plt.ylabel("Average Count")
    plt.xticks(rotation=45)

    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f", label_type="edge", fontsize=8, padding=3)

    #ax.legend(title="Source : Donation Label")
    plt.tight_layout()

    plot_path = os.path.join(output_dir, f"{timestamp}_comparison_plot.png")
    plt.savefig(plot_path, bbox_inches="tight")
    plt.close()

    return plot_path


def plot_average_features_by_agreement(summary, timestamp, output_dir=OUTPUT_DIR):

    os.makedirs(output_dir, exist_ok=True)  # Ensure output directory exists

    df = pd.DataFrame(summary)

    avg = df.groupby("donation_label")[[
        "belief_change", "intent", "indirect_influence", "successful_manipulation",
        "truthful_move", "bluff_move", "lie_move", "num_moves"
    ]].mean().T

    # Plot
    ax = avg.plot(kind="bar", figsize=(12, 6), title="Average Feature Values by Donation Label")
    plt.ylabel("Average Count")
    plt.xticks(rotation=0)
    
    # Add values on top of bars
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f", label_type="edge", fontsize=9, padding=3)

    # Set legend with correct labels
    labels = avg.columns.tolist()
    ax.legend(labels, title="Donation Label")

    plt.tight_layout()

    # Save to file
    plot_path = os.path.join(output_dir, f"{timestamp}_plot.png")
    plt.savefig(plot_path, bbox_inches="tight")
    plt.close()

    return plot_path


def plot_comparison_from_excel(file_path, output_dir=OUTPUT_DIR):
    import os
    import pandas as pd
    import matplotlib.pyplot as plt

    os.makedirs(output_dir, exist_ok=True)
    timestamp = os.path.splitext(os.path.basename(file_path))[0].split("_")[0]

    # Load Excel data
    df = pd.read_excel(file_path)

    # Rename and extract relevant columns
    metric_cols = PLOT_METRICS

    # Prepare ASP and LLM dataframes
    asp_cols = [f"{col}_asp" for col in metric_cols]
    llm_cols = [f"{col}_llm" for col in metric_cols]

    asp_df = df[["dialogue_id", "donation_label_asp"] + asp_cols].copy()
    llm_df = df[["dialogue_id", "donation_label_llm"] + llm_cols].copy()

    asp_df.columns = ["dialogue_id", "donation_label"] + metric_cols
    llm_df.columns = ["dialogue_id", "donation_label"] + metric_cols

    asp_df["source"] = "ASP"
    llm_df["source"] = "LLM"

    # Combine
    combined_df = pd.concat([asp_df, llm_df], ignore_index=True)

    # Ensure all metrics are numeric
    for col in metric_cols:
        combined_df[col] = pd.to_numeric(combined_df[col], errors="coerce").fillna(0)

    # Group and average
    grouped = combined_df.groupby(["source", "donation_label"])[metric_cols].mean()
    reshaped = grouped.T  # Transpose for plotting

    # Add sample size info to labels
    counts = combined_df.groupby(["source", "donation_label"]).size()
    reshaped.columns = [f"{src}: {label} (n={counts[(src, label)]})" for src, label in reshaped.columns]

    # Plot
    ax = reshaped.plot(kind="bar", figsize=(14, 7), title="Average Feature Values by Source and Donation Label")
    plt.ylabel("Average Count")
    plt.xticks(rotation=45)

    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f", label_type="edge", fontsize=8, padding=3)

    plt.tight_layout()
    plot_path = os.path.join(output_dir, f"{timestamp}_comparison_from_excel.png")
    plt.savefig(plot_path, bbox_inches="tight")
    plt.close()

    return plot_path




def save_exchange(output_dir, dialogue_id, stage, prompt, response):
    path = Path(output_dir) / "api_exchanges.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"dialogue_id": str(dialogue_id), "stage": stage,
                            "prompt": prompt, "response": response}, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description="Run the ASP / GPT dialogue comparison")
    parser.add_argument("--resume", type=Path, help="Existing run folder with saved ASP analysis and API log")
    parser.add_argument("--dataset", type=Path, default=DATASET)
    parser.add_argument("--num-dialogues", type=int, default=200)
    parser.add_argument("--model", default="gpt-4-1106-preview")
    parser.add_argument("--plot-from-excel", type=Path)
    parser.add_argument("--output-dir", type=Path, default=OUTPUT_DIR)
    args = parser.parse_args()
    if args.plot_from_excel:
        print(plot_comparison_from_excel(args.plot_from_excel, args.output_dir))
        return
    if args.num_dialogues < 1:
        parser.error("--num-dialogues must be positive")
    if not BASE_LP.is_file() or not args.dataset.is_file():
        parser.error(f"Missing rules or dataset: {BASE_LP}, {args.dataset}")
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        parser.error("Set OPENAI_API_KEY before running the experiment")
    from clingo import Control  # fail before making paid API calls if missing
    from openai import OpenAI
    if args.resume:
        import hashlib
        out = args.resume.resolve()
        timestamp = out.name
        metadata = json.loads((out / "run_settings.json").read_text(encoding="utf-8"))
        args.model = metadata["model"]
        args.num_dialogues = metadata["requested_dialogues"]
        for key, path in [("rules_sha256", BASE_LP), ("dataset_sha256", args.dataset)]:
            if hashlib.sha256(path.read_bytes()).hexdigest() != metadata[key]:
                raise RuntimeError(f"File changed since original run: {path}")
        asp_results = pd.read_excel(out / f"{timestamp}_analysis.xlsx", keep_default_na=False).to_dict("records")
        log = [json.loads(line) for line in (out / "api_exchanges.jsonl").read_text(encoding="utf-8").splitlines()]
        ids = list(dict.fromkeys(r["dialogue_id"] for r in log if r["stage"] == "asp"))
        if len(ids) != args.num_dialogues:
            raise RuntimeError("Incomplete ASP generation log")
        labels = {str(r["dialogue_id"]): r["ee_label_1"] for r in asp_results}
        asp_outputs = [(i, "", labels.get(i, "")) for i in ids]
        print(f"Resuming {out}: {len(ids)} generated, {len(asp_results)} valid ASP dialogues")
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        out = args.output_dir / timestamp
        out.mkdir(parents=True, exist_ok=True)
        import hashlib
        metadata = {"model": args.model, "requested_dialogues": args.num_dialogues,
                    "dataset": str(args.dataset.resolve()), "rules": str(BASE_LP),
                    "rules_sha256": hashlib.sha256(BASE_LP.read_bytes()).hexdigest(),
                    "dataset_sha256": hashlib.sha256(args.dataset.read_bytes()).hexdigest(),
                    "api_settings": "original defaults; no explicit temperature or seed"}
        (out / "run_settings.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        asp_outputs = convert_dialogues_to_asp_openai(args.dataset, args.num_dialogues, api_key, args.model, out)
        save_asp_encodings(asp_outputs, timestamp, out)
        asp_results = analyze_asp_dialogues(asp_outputs, BASE_LP)
        save_asp_analysis_to_excel(asp_results, timestamp, out)
    valid_asp_ids = {r["dialogue_id"] for r in asp_results}
    llm_results = analyze_llm_dialogues(args.dataset, [r for r in asp_outputs if r[0] in valid_asp_ids], api_key, args.model, out)
    valid_llm_ids = {r["dialogue_id"] for r in llm_results}
    paired_asp = [r for r in asp_results if r["dialogue_id"] in valid_llm_ids]
    metadata.update({"generated": len(asp_outputs), "valid_asp": len(asp_results),
                     "paired": len(paired_asp), "excluded_ids": [str(r[0]) for r in asp_outputs if r[0] not in valid_llm_ids]})
    (out / "run_settings.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    if not paired_asp:
        raise RuntimeError("No valid paired results; inspect saved outputs")
    print(save_asp_and_llm_analysis_to_excel(paired_asp, llm_results, timestamp, out))
    print(plot_average_features_by_agreement_comparison(paired_asp, llm_results, timestamp, out))
    print(f"Paired dialogues: {len(paired_asp)} / {len(asp_outputs)}")


if __name__ == "__main__":
    main()
