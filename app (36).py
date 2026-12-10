
import streamlit as st
import pandas as pd
import numpy as np
import random
import re

st.set_page_config(page_title="Stats Lab: Card & Dice Probability Simulator", page_icon="🃏", layout="wide")

# ==============================================================================
# STANDARD 52-CARD DECK BUILDER
# ==============================================================================
SUITS = ["Spades (♠)", "Hearts (♥)", "Diamonds (♦)", "Clubs (♣)"]
RANKS = ["A", "2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K"]
FACE_RANKS = {"J", "Q", "K"}

def build_fresh_deck():
    deck = []
    for s in SUITS:
        for r in RANKS:
            card_type = "Face Card (J, Q, K)" if r in FACE_RANKS else "Number / Ace (A, 2–10)"
            deck.append({
                "Card": f"{r} of {s.split()[0]}",
                "Rank": r,
                "Suit": s,
                "Type": card_type
            })
    return deck


# ==============================================================================
# NUMERIC & CONCEPTUAL ANSWER PARSER / VERIFIER
# ==============================================================================
def extract_numbers(text):
    """Extracts fractions (a/b), percentages (x%), and decimals/integers from student text."""
    if not text or not str(text).strip():
        return []
    s = str(text).strip().lower()
    values = []

    for num, den in re.findall(r"(-?\d+(?:\.\d+)?)\s*/\s*(-?\d+(?:\.\d+)?)", s):
        d = float(den)
        if d != 0:
            values.append(float(num) / d)

    for pct in re.findall(r"(-?\d+(?:\.\d+)?)\s*%", s):
        values.append(float(pct) / 100.0)

    cleaned = re.sub(r"-?\d+(?:\.\d+)?\s*/\s*-?\d+(?:\.\d+)?", " ", s)
    for num in re.findall(r"-?\d+(?:\.\d+)?", cleaned):
        val = float(num)
        values.append(val)
        if 1.0 < val <= 100.0:
            values.append(val / 100.0)

    return values


def verify_numeric_answer(user_text, target_val, tol=0.005, required_keywords=None):
    """Checks if student's typed response matches target numeric value (and optional keywords)."""
    if not user_text or not user_text.strip():
        return False
    nums = extract_numbers(user_text)
    num_match = any(abs(v - target_val) <= tol for v in nums)
    if not num_match:
        return False
    if required_keywords:
        low = user_text.lower()
        return any(kw.lower() in low for kw in required_keywords)
    return True


def verify_text_keywords(user_text, keyword_groups):
    """Checks that at least one keyword from each required group is present."""
    if not user_text or not user_text.strip():
        return False
    low = user_text.lower()
    return all(any(kw.lower() in low for kw in group) for group in keyword_groups)


# ==============================================================================
# SESSION STATE INITIALIZATION
# ==============================================================================
if "deck" not in st.session_state:
    st.session_state.deck = build_fresh_deck()
if "card_history" not in st.session_state:
    st.session_state.card_history = []
if "dice_history" not in st.session_state:
    st.session_state.dice_history = []
if "verified_status" not in st.session_state:
    st.session_state.verified_status = {}


def draw_cards(num_draws, with_replacement):
    for _ in range(num_draws):
        if len(st.session_state.deck) == 0:
            st.warning("The 52-card deck is empty! Click **Reshuffle / Clear History** to continue drawing without replacement.")
            break
        idx = random.randrange(len(st.session_state.deck))
        if with_replacement:
            drawn = st.session_state.deck[idx].copy()
            drawn["Mode"] = "With Replacement"
            drawn["Deck Remaining"] = len(st.session_state.deck)
        else:
            drawn = st.session_state.deck.pop(idx)
            drawn["Mode"] = "Without Replacement"
            drawn["Deck Remaining"] = len(st.session_state.deck)
        drawn["Draw #"] = len(st.session_state.card_history) + 1
        st.session_state.card_history.append(drawn)


def roll_dice_rounds(num_rounds):
    p1_sums = {3, 5, 7}
    p2_sums = {6, 8, 10, 12}
    for _ in range(num_rounds):
        d1 = random.randint(1, 6)
        d2 = random.randint(1, 6)
        total = d1 + d2
        if total in p1_sums:
            winner = "Player 1"
        elif total in p2_sums:
            winner = "Player 2"
        else:
            winner = "Tie (Push)"
        st.session_state.dice_history.append({
            "Round": len(st.session_state.dice_history) + 1,
            "Die 1": d1,
            "Die 2": d2,
            "Sum": total,
            "Outcome": winner
        })


def render_type_in_question(qid, prompt, placeholder, check_fn, explanation):
    """Renders a type-in input box + Verify button. Shows explanation ONLY when correct."""
    with st.container(border=True):
        st.markdown(prompt)
        in_col, btn_col = st.columns([3.2, 1])
        with in_col:
            user_val = st.text_input(
                f"Answer for {qid}:",
                placeholder=placeholder,
                key=f"input_{qid}",
                label_visibility="collapsed"
            )
        with btn_col:
            clicked = st.button("Verify Answer", key=f"btn_{qid}", type="primary", use_container_width=True)

        if clicked:
            if not user_val.strip():
                st.session_state.verified_status[qid] = "empty"
            elif check_fn(user_val):
                st.session_state.verified_status[qid] = "correct"
            else:
                st.session_state.verified_status[qid] = "wrong"

        status = st.session_state.verified_status.get(qid)
        if status == "empty":
            st.warning("⚠️ Please type an answer in the box before clicking **Verify Answer**.")
        elif status == "correct":
            st.success(f"✅ **Correct!** {explanation}")
        elif status == "wrong":
            st.error("❌ **Incorrect.** Double-check your calculation and try again!")


# ==============================================================================
# SIDEBAR & HEADER
# ==============================================================================
with st.sidebar:
    st.header("🧑‍🎓 Probability Lab Controls")
    student_name = st.text_input("Student Name:", placeholder="First & Last Name")
    st.markdown(
        "**Lesson Objectives:**\n"
        "1. Compare **Experimental vs. Theoretical** probability.\n"
        "2. Contrast sampling **With Replacement** (independent) vs. **Without Replacement** (dependent).\n"
        "3. Apply **Addition Rule (Mutually Exclusive)**, **Complement Rule**, and **Multiplication Rule**.\n"
        "4. Analyze a **$6 \\times 6$ Sample Space**, **Expected Value**, and **Simulation Dotplots**."
    )
    st.divider()
    solved_cnt = sum(1 for v in st.session_state.verified_status.values() if v == "correct")
    st.metric("Questions Verified Correct", f"{solved_cnt} / 9")
    st.progress(solved_cnt / 9)

    if st.button("🔄 Reset Entire App Session", use_container_width=True):
        st.session_state.deck = build_fresh_deck()
        st.session_state.card_history = []
        st.session_state.dice_history = []
        st.session_state.verified_status = {}
        st.rerun()

st.title("🎲 Probability Lab: Cards & Dice Games")

tab_cards, tab_dice = st.tabs([
    "🃏 Part 1: Random Card Generator (With & Without Replacement)",
    "🎲 Part 2: Dice Showdown Game, Expected Value & Dotplots"
])

# ==============================================================================
# PART 1: RANDOM CARD GENERATOR + TWO-WAY TABLE + 6 TYPE-IN QUESTIONS
# ==============================================================================
with tab_cards:
    st.header("🃏 Part 1: Random Card Generator & Two-Way Probability Table")

    ctrl_col, disp_col = st.columns([1.05, 1.45])

    with ctrl_col:
        with st.container(border=True):
            st.subheader("1. Configure Sampling Mode")
            rep_mode = st.radio(
                "Choose whether drawn cards return to the deck:",
                ["With Replacement (52 cards every draw)", "Without Replacement (deck shrinks after each draw)"],
                index=0
            )
            is_with_rep = rep_mode.startswith("With Replacement")

            if is_with_rep and len(st.session_state.deck) < 52:
                st.session_state.deck = build_fresh_deck()

            st.metric("Cards Currently in Deck", f"{len(st.session_state.deck)} / 52")

            b1, b2, b3 = st.columns(3)
            with b1:
                if st.button("Draw 1 Card", type="primary", use_container_width=True):
                    draw_cards(1, is_with_rep)
                    st.rerun()
            with b2:
                if st.button("Draw 5 Cards", use_container_width=True):
                    draw_cards(5, is_with_rep)
                    st.rerun()
            with b3:
                if st.button("Draw 30 Cards", use_container_width=True):
                    draw_cards(30, is_with_rep)
                    st.rerun()

            b4, b5 = st.columns(2)
            with b4:
                if st.button("Simulate 500 Draws (LLN)", use_container_width=True):
                    draw_cards(500, True)
                    st.rerun()
            with b5:
                if st.button("🔀 Reshuffle / Clear History", use_container_width=True):
                    st.session_state.deck = build_fresh_deck()
                    st.session_state.card_history = []
                    st.rerun()

        if st.session_state.card_history:
            last_card = st.session_state.card_history[-1]
            suit_color = "🔴" if ("Hearts" in last_card["Suit"] or "Diamonds" in last_card["Suit"]) else "⚫"
            st.success(
                f"**Latest Draw (#{last_card['Draw #']}):** {suit_color} **{last_card['Card']}**  \n"
                f"Category: *{last_card['Type']}* | Mode: *{last_card['Mode']}*"
            )
        else:
            st.info("Click **Draw 1 Card** or **Draw 30 Cards** above to start collecting your experimental dataset!")

    with disp_col:
        st.subheader("2. Live Two-Way Tally Table & Experimental Proportions")
        total_draws = len(st.session_state.card_history)
        hist_df = pd.DataFrame(st.session_state.card_history) if total_draws > 0 else pd.DataFrame(columns=["Card", "Rank", "Suit", "Type", "Mode", "Deck Remaining", "Draw #"])

        rows = []
        for s in SUITS:
            sub = hist_df[hist_df["Suit"] == s] if total_draws > 0 else pd.DataFrame()
            face_cnt = int((sub["Type"] == "Face Card (J, Q, K)").sum()) if len(sub) > 0 else 0
            num_cnt = int((sub["Type"] == "Number / Ace (A, 2–10)").sum()) if len(sub) > 0 else 0
            r_tot = face_cnt + num_cnt
            prop = round(r_tot / total_draws, 3) if total_draws > 0 else 0.0
            rows.append({
                "Card Suit": s,
                "Face Card (J, Q, K)": face_cnt,
                "Number / Ace (A, 2–10)": num_cnt,
                "Row Total": r_tot,
                "Experimental Proportion": f"{r_tot}/{total_draws} ({prop:.3f})" if total_draws > 0 else "0/0 (0.000)"
            })

        tot_face = sum(r["Face Card (J, Q, K)"] for r in rows)
        tot_num = sum(r["Number / Ace (A, 2–10)"] for r in rows)
        rows.append({
            "Card Suit": "Column Total",
            "Face Card (J, Q, K)": tot_face,
            "Number / Ace (A, 2–10)": tot_num,
            "Row Total": total_draws,
            "Experimental Proportion": f"{total_draws}/{total_draws} (1.000)" if total_draws > 0 else "0/0 (0.000)"
        })

        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

        if total_draws > 0:
            chart_data = []
            for s in SUITS:
                cnt = int((hist_df["Suit"] == s).sum())
                chart_data.append({"Suit": s, "Type": "Experimental (Your Draws)", "Probability": round(cnt / total_draws, 3)})
                chart_data.append({"Suit": s, "Type": "Theoretical (True Deck = 0.25)", "Probability": 0.25})

            suit_spec = {
                "title": f"Experimental vs. Theoretical Suit Proportions (n = {total_draws} draws)",
                "height": 230,
                "padding": {"top": 12, "left": 5, "right": 5, "bottom": 5},
                "data": {"values": chart_data},
                "mark": {"type": "bar"},
                "encoding": {
                    "x": {"field": "Suit", "type": "nominal", "title": None},
                    "xOffset": {"field": "Type"},
                    "y": {"field": "Probability", "type": "quantitative", "scale": {"domain": [0, max(0.5, max(d["Probability"] for d in chart_data) + 0.05)]}},
                    "color": {"field": "Type", "type": "nominal", "scale": {"range": ["#2563eb", "#94a3b8"]}}
                }
            }
            st.vega_lite_chart(suit_spec, use_container_width=True)

            with st.expander("📜 View Draw-by-Draw Log (Notice How Remaining Deck Changes Without Replacement)"):
                st.dataframe(hist_df[["Draw #", "Card", "Suit", "Type", "Mode", "Deck Remaining"]].iloc[::-1], hide_index=True, use_container_width=True)

    # --------------------------------------------------------------------------
    # PART 1 TYPE-IN QUESTIONS (Q1 - Q6)
    # --------------------------------------------------------------------------
    st.divider()
    st.subheader("📝 Part 1 Check-In Questions (Type Your Answer & Click Verify)")
    st.caption("Tip: You can enter probabilities as fractions (e.g., `10/30`), decimals (e.g., `0.333`), or percentages (e.g., `33.3%`).")

    cq1, cq2 = st.columns(2)
    with cq1:
        render_type_in_question(
            qid="card_q1",
            prompt="**Question 1 (Experimental Probability):** Suppose in **30 draws** with replacement, a student draws **10 Spades**. Calculate the experimental probability $\\hat{P}(\\text{Spade})$.",
            placeholder="Enter fraction, decimal, or % (e.g., 10/30 or 0.333)",
            check_fn=lambda txt: verify_numeric_answer(txt, 10 / 30, tol=0.005),
            explanation="Divide favorable outcomes by total trials: $\\hat{P}(\\text{Spade}) = \\frac{10}{30} = \\frac{1}{3} \\approx 0.333$ (33.3%). Small samples naturally vary around the theoretical probability of $0.25$."
        )

        render_type_in_question(
            qid="card_q2",
            prompt="**Question 2 (Mutually Exclusive Events):** Let $C$ be drawing a **Club** and $H$ be drawing a **Heart**. If $\\hat{P}(C) = 0.22$ and $\\hat{P}(H) = 0.28$, calculate $\\hat{P}(C \\text{ or } H)$.",
            placeholder="Enter decimal or % (e.g., 0.50 or 50%)",
            check_fn=lambda txt: verify_numeric_answer(txt, 0.50, tol=0.005),
            explanation="Because Clubs and Hearts are **mutually exclusive** (no card is both), add their probabilities: $\\hat{P}(C \\text{ or } H) = 0.22 + 0.28 = 0.50$ (50%)."
        )

        render_type_in_question(
            qid="card_q3",
            prompt="**Question 3 (Complement Rule):** Let $N$ be drawing a **Number/Ace Card (A, 2–10)** from a standard 52-card deck ($P(N) = 40/52$). Use the complement rule to find $P(N^C)$.",
            placeholder="Enter fraction, decimal, or % (e.g., 12/52 or 0.231)",
            check_fn=lambda txt: verify_numeric_answer(txt, 12 / 52, tol=0.005),
            explanation="Using the complement rule: $P(N^C) = 1 - \\frac{40}{52} = \\frac{12}{52} = \\frac{3}{13} \\approx 0.231$ (23.1%), which is the probability of drawing a Face Card (J, Q, K)."
        )

    with cq2:
        render_type_in_question(
            qid="card_q4",
            prompt="**Question 4 (With Replacement — Independent):** Two cards are drawn **WITH replacement** from a 52-card deck. Find the theoretical probability that the **first card is a Heart** AND the **second card is an Ace**.",
            placeholder="Enter fraction or decimal (e.g., 1/52 or 0.0192)",
            check_fn=lambda txt: verify_numeric_answer(txt, 1 / 52, tol=0.001),
            explanation="With replacement, the deck resets to 52 cards before the second draw: $P(\\text{Heart}) \\times P(\\text{Ace}) = \\frac{13}{52} \\times \\frac{4}{52} = \\frac{1}{4} \\times \\frac{1}{13} = \\frac{1}{52} \\approx 0.0192$."
        )

        render_type_in_question(
            qid="card_q5",
            prompt="**Question 5 (Without Replacement — Dependent):** Two cards are drawn **WITHOUT replacement** from a 52-card deck. Find the theoretical probability that **BOTH cards are Face Cards (J, Q, K)**.",
            placeholder="Enter fraction or decimal (e.g., 132/2652 or 0.0498)",
            check_fn=lambda txt: verify_numeric_answer(txt, (12 / 52) * (11 / 51), tol=0.001),
            explanation="Without replacement, removing 1 Face Card leaves 11 Face Cards out of 51 remaining cards: $\\frac{12}{52} \\times \\frac{11}{51} = \\frac{132}{2652} = \\frac{11}{221} \\approx 0.0498$ (4.98%)."
        )

        render_type_in_question(
            qid="card_q6",
            prompt="**Question 6 (Sample Space Sum & Law of Large Numbers):** What value must $\\hat{P}(\\spadesuit) + \\hat{P}(\\heartsuit) + \\hat{P}(\\diamondsuit) + \\hat{P}(\\clubsuit)$ always equal, and what number does each individual suit's proportion approach as draws increase into the thousands?",
            placeholder="Include both the total sum (1) and the single-suit limit (0.25)",
            check_fn=lambda txt: (
                any(abs(v - 1.0) <= 0.001 for v in extract_numbers(txt))
                and any(abs(v - 0.25) <= 0.005 for v in extract_numbers(txt))
            ),
            explanation="The four suits form the complete sample space so their probabilities always sum to **1 (100%)**, and by the Law of Large Numbers each suit's proportion converges toward **0.25 (25%)**."
        )


# ==============================================================================
# PART 2: INTERACTIVE DICE GAME + SAMPLE SPACE + EXPECTED VALUE & DOTPLOTS
# ==============================================================================
with tab_dice:
    st.header("🎲 Part 2: Dice Showdown Game & Probability Investigations")
    st.info(
        "**Game Rules ('Sum Showdown'):** Roll two fair 6-sided dice and find their sum.\n"
        "- **Player 1 Wins** if the sum is an **odd number $\\le 7$**: **$\\{3, 5, 7\\}$**\n"
        "- **Player 2 Wins** if the sum is an **even number $\\ge 6$**: **$\\{6, 8, 10, 12\\}$**\n"
        "- **Tie (Push)** if the sum is **$\\{2, 4, 9, 11\\}$**"
    )

    d_col1, d_col2 = st.columns([1.15, 1.35])

    with d_col1:
        st.subheader("1. Interactive $6 \\times 6$ Sample Space Grid")
        grid_rows = []
        p1_set = {3, 5, 7}
        p2_set = {6, 8, 10, 12}
        for r1 in range(1, 7):
            row_dict = {"Die 1 \\ Die 2": f"Die 1 = {r1}"}
            for c2 in range(1, 7):
                s = r1 + c2
                tag = "P1" if s in p1_set else ("P2" if s in p2_set else "Tie")
                row_dict[f"Die 2 = {c2}"] = f"{s} ({tag})"
            grid_rows.append(row_dict)
        st.dataframe(pd.DataFrame(grid_rows), hide_index=True, use_container_width=True)
        st.caption("Legend: **P1** = Player 1 wins ({3, 5, 7}) | **P2** = Player 2 wins ({6, 8, 10, 12}) | **Tie** = {2, 4, 9, 11}")

    with d_col2:
        st.subheader("2. Play 'Sum Showdown' Live")
        rb1, rb2, rb3 = st.columns(3)
        with rb1:
            if st.button("🎲 Roll 1 Round", type="primary", use_container_width=True):
                roll_dice_rounds(1)
                st.rerun()
        with rb2:
            if st.button("🎲 Roll 20 Rounds", use_container_width=True):
                roll_dice_rounds(20)
                st.rerun()
        with rb3:
            if st.button("⚡ Simulate 200 Rounds", use_container_width=True):
                roll_dice_rounds(200)
                st.rerun()

        if st.button("🧹 Clear Dice History", use_container_width=True):
            st.session_state.dice_history = []
            st.rerun()

        if st.session_state.dice_history:
            ddf = pd.DataFrame(st.session_state.dice_history)
            n_rounds = len(ddf)
            last_r = ddf.iloc[-1]
            st.success(f"**Last Roll (Round #{last_r['Round']}):** Die 1 = **{last_r['Die 1']}**, Die 2 = **{last_r['Die 2']}** → Sum = **{last_r['Sum']}** (**{last_r['Outcome']}**)")

            p1_wins = int((ddf["Outcome"] == "Player 1").sum())
            p2_wins = int((ddf["Outcome"] == "Player 2").sum())
            ties = int((ddf["Outcome"] == "Tie (Push)").sum())

            m1, m2, m3 = st.columns(3)
            m1.metric("Player 1 Wins", f"{p1_wins} ({p1_wins/n_rounds:.1%})", "Theory: 12/36 (33.3%)")
            m2.metric("Player 2 Wins", f"{p2_wins} ({p2_wins/n_rounds:.1%})", "Theory: 14/36 (38.9%)")
            m3.metric("Ties (Push)", f"{ties} ({ties/n_rounds:.1%})", "Theory: 10/36 (27.8%)")

            dice_comp = pd.DataFrame([
                {"Outcome": "Player 1 ({3, 5, 7})", "Source": "Experimental", "Probability": round(p1_wins / n_rounds, 3)},
                {"Outcome": "Player 1 ({3, 5, 7})", "Source": "Theoretical", "Probability": round(12 / 36, 3)},
                {"Outcome": "Player 2 ({6, 8, 10, 12})", "Source": "Experimental", "Probability": round(p2_wins / n_rounds, 3)},
                {"Outcome": "Player 2 ({6, 8, 10, 12})", "Source": "Theoretical", "Probability": round(14 / 36, 3)},
                {"Outcome": "Tie ({2, 4, 9, 11})", "Source": "Experimental", "Probability": round(ties / n_rounds, 3)},
                {"Outcome": "Tie ({2, 4, 9, 11})", "Source": "Theoretical", "Probability": round(10 / 36, 3)},
            ])
            d_spec = {
                "height": 210,
                "padding": {"top": 10, "left": 5, "right": 5, "bottom": 5},
                "data": {"values": dice_comp.to_dict(orient="records")},
                "mark": {"type": "bar"},
                "encoding": {
                    "x": {"field": "Outcome", "type": "nominal", "title": None},
                    "xOffset": {"field": "Source"},
                    "y": {"field": "Probability", "type": "quantitative", "scale": {"domain": [0, 0.6]}},
                    "color": {"field": "Source", "type": "nominal", "scale": {"range": ["#10b981", "#64748b"]}}
                }
            }
            st.vega_lite_chart(d_spec, use_container_width=True)
        else:
            st.info("Click **Roll 1 Round** or **Roll 20 Rounds** to test whether Player 1 or Player 2 wins more often!")

    # --------------------------------------------------------------------------
    # PART 2 TYPE-IN QUESTIONS (Q7 - Q9)
    # --------------------------------------------------------------------------
    st.divider()
    st.subheader("📝 Part 2 Check-In Questions (Type Your Answer & Click Verify)")

    dq1, dq2 = st.columns(2)

    with dq1:
        render_type_in_question(
            qid="dice_q7",
            prompt="**Question 7 (Sum Showdown Theoretical Probability):** Using the $6 \\times 6$ sample space grid above, which player has the higher theoretical probability of winning (**Player 1** or **Player 2**), and what is that player's theoretical probability?",
            placeholder="e.g., Player 2 with 14/36 (or 0.389)",
            check_fn=lambda txt: (
                verify_numeric_answer(txt, 14 / 36, tol=0.005)
                and verify_text_keywords(txt, [["player 2", "p2", "two"]])
            ),
            explanation="**Player 2** has the higher probability: sums $\\{6, 8, 10, 12\\}$ appear in $5 + 5 + 3 + 1 = \\mathbf{14/36}$ ($\\approx 38.9\\%$) outcomes, whereas Player 1's sums $\\{3, 5, 7\\}$ appear in $2 + 4 + 6 = \\mathbf{12/36}$ ($\\approx 33.3\\%$) outcomes."
        )

        render_type_in_question(
            qid="dice_q8",
            prompt="**Question 8 (Expected Value in Quality Control):** A factory produces solar cells where the true probability of a micro-crack is **$0.12$**. If an engineer inspects a random batch of **25 solar cells**, how many cracked cells should they expect to find?",
            placeholder="Enter expected number of cracked cells",
            check_fn=lambda txt: verify_numeric_answer(txt, 3.0, tol=0.01),
            explanation="Multiply sample size by probability: $E(X) = 25 \\times 0.12 = \\mathbf{3}$ cracked cells. Individual batches will still vary randomly around 3 from batch to batch."
        )

    with dq2:
        with st.container(border=True):
            st.markdown(
                "**Question 9 (Simulation Dotplot Analysis):** A basketball player makes **$75\\%$ ($p = 0.75$)** of her free throws. "
                "A student simulates **30 trials**, where each trial consists of shooting **8 free throws**, and plots the number of shots made per trial below:"
            )
            st.caption("**Simulation of 30 Trials (8 Free Throws per Trial, p = 0.75)**")

            dot_counts = {3: 1, 4: 3, 5: 6, 6: 10, 7: 7, 8: 3}
            dot_records = []
            for made_val, freq in dot_counts.items():
                for stack in range(1, freq + 1):
                    dot_records.append({
                        "Shots Made (out of 8)": made_val,
                        "Trial Stack": stack,
                        "Total Trials at Value": freq
                    })

            dot_spec = {
                "height": 230,
                "padding": {"top": 18, "left": 10, "right": 10, "bottom": 10},
                "data": {"values": dot_records},
                "mark": {"type": "circle", "size": 115, "color": "#0d9488", "opacity": 0.95},
                "encoding": {
                    "x": {
                        "field": "Shots Made (out of 8)",
                        "type": "quantitative",
                        "scale": {"domain": [2.4, 8.6]},
                        "axis": {"tickMinStep": 1, "values": [3, 4, 5, 6, 7, 8]}
                    },
                    "y": {
                        "field": "Trial Stack",
                        "type": "quantitative",
                        "title": "Number of Trials",
                        "scale": {"domain": [0, 12]},
                        "axis": {"tickMinStep": 2, "values": [0, 2, 4, 6, 8, 10, 12]}
                    },
                    "tooltip": [
                        {"field": "Shots Made (out of 8)", "type": "quantitative"},
                        {"field": "Total Trials at Value", "type": "quantitative", "title": "Dot Count at this Value"}
                    ]
                }
            }
            st.vega_lite_chart(dot_spec, use_container_width=True)

            st.markdown("Based on the simulation dotplot above, estimate the probability of making **7 or more shots** (out of 8 free throws).")
            q9_in, q9_btn = st.columns([3.2, 1])
            with q9_in:
                u_q9 = st.text_input(
                    "Answer for Q9:",
                    placeholder="Enter fraction, decimal, or % (e.g., 10/30 or 0.333)",
                    key="input_dice_q9",
                    label_visibility="collapsed"
                )
            with q9_btn:
                c_q9 = st.button("Verify Answer", key="btn_dice_q9", type="primary", use_container_width=True)

            if c_q9:
                if not u_q9.strip():
                    st.session_state.verified_status["dice_q9"] = "empty"
                elif verify_numeric_answer(u_q9, 10 / 30, tol=0.005):
                    st.session_state.verified_status["dice_q9"] = "correct"
                else:
                    st.session_state.verified_status["dice_q9"] = "wrong"

            st_q9 = st.session_state.verified_status.get("dice_q9")
            if st_q9 == "empty":
                st.warning("⚠️ Please type an answer in the box before clicking **Verify Answer**.")
            elif st_q9 == "correct":
                st.success("✅ **Correct!** Out of 30 simulated trials, 7 trials had 7 makes and 3 trials had 8 makes: $\\hat{P}(\\ge 7\\text{ makes}) = \\frac{7 + 3}{30} = \\frac{10}{30} \\approx 0.333$ (33.3%).")
            elif st_q9 == "wrong":
                st.error("❌ **Incorrect.** Double-check your calculation and try again!")
