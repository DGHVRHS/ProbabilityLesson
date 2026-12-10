import streamlit as st
import pandas as pd
import numpy as np
import random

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
# SESSION STATE INITIALIZATION
# ==============================================================================
if "deck" not in st.session_state:
    st.session_state.deck = build_fresh_deck()
if "card_history" not in st.session_state:
    st.session_state.card_history = []
if "dice_history" not in st.session_state:
    st.session_state.dice_history = []


def draw_cards(num_draws, with_replacement):
    for _ in range(num_draws):
        if len(st.session_state.deck) == 0:
            st.warning("The 52-card deck is empty! Click **Reshuffle Full 52-Card Deck** to continue drawing without replacement.")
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
    # Fresh Game Rules:
    # Player 1 wins if sum is in {3, 5, 7} (12/36 = 33.3%)
    # Player 2 wins if sum is in {6, 8, 10, 12} (14/36 = 38.9%)
    # Tie / Push if sum is in {2, 4, 9, 11} (10/36 = 27.8%)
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
    if st.button("🔄 Reset Entire App Session", use_container_width=True):
        st.session_state.deck = build_fresh_deck()
        st.session_state.card_history = []
        st.session_state.dice_history = []
        st.rerun()

st.title("🎲 Interactive Probability Lab: Cards, Replacement & Dice Games")

tab_cards, tab_dice = st.tabs([
    "🃏 Part 1: Random Card Generator (With & Without Replacement)",
    "🎲 Part 2: Dice Showdown Game, Expected Value & Dotplots"
])

# ==============================================================================
# PART 1: RANDOM CARD GENERATOR + TWO-WAY TABLE + 7 FRESH QUESTIONS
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
            # Visual comparison: Experimental vs Theoretical Suit Proportions
            chart_data = []
            for s in SUITS:
                cnt = int((hist_df["Suit"] == s).sum())
                chart_data.append({"Suit": s, "Type": "Experimental (Your Draws)", "Probability": round(cnt / total_draws, 3)})
                chart_data.append({"Suit": s, "Type": "Theoretical (True Deck = 0.25)", "Probability": 0.25})

            suit_spec = {
                "title": f"Experimental vs. Theoretical Suit Proportions (n = {total_draws} draws)",
                "height": 230,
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
    # PART 1 QUESTIONS (ALL FRESH SCENARIOS & VALUES)
    # --------------------------------------------------------------------------
    st.divider()
    st.subheader("📝 Part 1 Check-In Questions: Card Probabilities & Replacement")

    cq1, cq2 = st.columns(2)
    with cq1:
        with st.container(border=True):
            st.markdown("**Question 1 (Experimental vs. Theoretical):** Suppose in 30 draws with replacement, a student draws **10 Spades**. What is $\\hat{P}(\\text{Spade})$, and why does it differ from $P(\\text{Spade}) = 0.25$?")
            a_c1 = st.radio(
                "Q1:",
                [
                    "P̂(Spade) = 10/30 ≈ 0.333; small samples naturally fluctuate around 0.25 due to random chance.",
                    "P̂(Spade) = 10/52 ≈ 0.192; the simulator must be biased toward Spades.",
                    "P̂(Spade) = 13/30 ≈ 0.433; theoretical probability changes after every shuffle."
                ],
                index=None, key="card_q1"
            )
            if a_c1:
                if a_c1.startswith("P̂(Spade) = 10/30"):
                    st.success("✅ Correct! Divide favorable trials by total trials ($10/30 \\approx 0.333$). Sampling variability causes small samples to differ from $13/52 = 0.25$.")
                else:
                    st.error("❌ Remember: Experimental probability uses your **total trials (30)** in the denominator: $10/30 \\approx 0.333$.")

        with st.container(border=True):
            st.markdown("**Question 2 (Mutually Exclusive Events):** Let $C$ be drawing a **Club** and $H$ be drawing a **Heart**. Can one card be both? If $\\hat{P}(C) = 0.22$ and $\\hat{P}(H) = 0.28$, what is $\\hat{P}(C \\text{ or } H)$?")
            a_c2 = st.radio(
                "Q2:",
                [
                    "No — they are mutually exclusive (disjoint), so P̂(C or H) = 0.22 + 0.28 = 0.50.",
                    "Yes — clubs and hearts are both red suits, so P̂(C or H) = 0.22 × 0.28 = 0.0616.",
                    "No — they are independent, so P̂(C or H) = 1 - (0.22 + 0.28) = 0.50."
                ],
                index=None, key="card_q2"
            )
            if a_c2:
                if a_c2.startswith("No — they are mutually exclusive"):
                    st.success("✅ Spot on! Mutually exclusive events share zero outcomes, so $P(C \\text{ or } H) = P(C) + P(H) = 0.50$.")
                else:
                    st.error("❌ Two events with no outcomes in common are called **mutually exclusive** (or disjoint), and we **add** their probabilities.")

        with st.container(border=True):
            st.markdown("**Question 3 (Complement Rule):** Let $N$ be drawing a **Number/Ace Card (A, 2–10)**. Using theoretical probabilities, find $P(N^C)$ and explain what $N^C$ represents.")
            a_c3 = st.radio(
                "Q3:",
                [
                    "P(Nᶜ) = 1 - 40/52 = 12/52 ≈ 0.231; it represents drawing a Face Card (J, Q, K).",
                    "P(Nᶜ) = 40/52 ≈ 0.769; it represents drawing an Ace or a Face Card.",
                    "P(Nᶜ) = 1 - 12/52 = 40/52; it represents drawing a red card."
                ],
                index=None, key="card_q3"
            )
            if a_c3:
                if a_c3.startswith("P(Nᶜ) = 1 - 40/52"):
                    st.success("✅ Exact! There are 40 Number/Ace cards, so $P(N^C) = 1 - \\frac{40}{52} = \\frac{12}{52} \\approx 0.231$, the probability of NOT drawing a Number/Ace card (i.e., drawing J, Q, or K).")
                else:
                    st.error("❌ $N$ has 40 cards (A through 10 across 4 suits), so its complement $N^C$ consists of the remaining $52 - 40 = 12$ Face Cards.")

    with cq2:
        with st.container(border=True):
            st.markdown("**Question 4 (With Replacement — Independent Draws):** Two cards are drawn **WITH replacement**. What is the theoretical probability that the **first card is a Heart** AND the **second card is an Ace**?")
            a_c4 = st.radio(
                "Q4:",
                [
                    "(13/52) × (4/52) = (1/4) × (1/13) = 1/52 ≈ 0.0192",
                    "(13/52) × (4/51) = 52/2652 ≈ 0.0196",
                    "(13/52) + (4/52) = 17/52 ≈ 0.3269"
                ],
                index=None, key="card_q4"
            )
            if a_c4:
                if a_c4.startswith("(13/52) × (4/52)"):
                    st.success("✅ Nailed it! With replacement, the deck resets to 52 cards, so $P(\\text{Heart}) \\times P(\\text{Ace}) = \\frac{13}{52} \\cdot \\frac{4}{52} = \\frac{1}{52}$.")
                else:
                    st.error("❌ Because the first card is **replaced**, the denominator stays **52** for the second draw, and 'AND' requires multiplying.")

        with st.container(border=True):
            st.markdown("**Question 5 (Without Replacement — Dependent Draws):** Now suppose two cards are drawn **WITHOUT replacement**. What is the theoretical probability that **BOTH cards are Face Cards (J, Q, K)**?")
            a_c5 = st.radio(
                "Q5:",
                [
                    "(12/52) × (11/51) = 132/2652 ≈ 0.0498",
                    "(12/52) × (12/52) = 144/2704 ≈ 0.0533",
                    "(12/52) × (11/52) = 132/2704 ≈ 0.0488"
                ],
                index=None, key="card_q5"
            )
            if a_c5:
                if a_c5.startswith("(12/52) × (11/51)"):
                    st.success("✅ Great job! Without replacement, after removing 1 Face Card, only **11 Face Cards** remain out of **51 total cards**: $\\frac{12}{52} \\times \\frac{11}{51} \\approx 0.0498$.")
                else:
                    st.error("❌ Without replacement, both the number of remaining Face Cards ($12 \\to 11$) AND the deck size ($52 \\to 51$) decrease by 1!")

        with st.container(border=True):
            st.markdown("**Question 6 (Sample Space & Law of Large Numbers):** Why must $\\hat{P}(\\spadesuit) + \\hat{P}(\\heartsuit) + \\hat{P}(\\diamondsuit) + \\hat{P}(\\clubsuit) = 1$ always hold, and what happens if we click **Simulate 500 Draws** repeatedly?")
            a_c6 = st.radio(
                "Q6:",
                [
                    "The 4 suits form the entire mutually exclusive sample space (100% of outcomes), and as draws increase into the thousands, each suit's proportion converges toward 0.25.",
                    "Each suit is guaranteed to appear exactly 125 times in every 500 draws.",
                    "The sum equals 1 only when sampling with replacement."
                ],
                index=None, key="card_q6"
            )
            if a_c6:
                if a_c6.startswith("The 4 suits form"):
                    st.success("✅ Exactly! All outcomes in a sample space sum to 1 (100%), and the Law of Large Numbers guarantees convergence toward 0.25 over many trials.")
                else:
                    st.error("❌ Try clicking **Simulate 500 Draws** above—counts won't be *exact* multiples of 125, but the proportions cluster tightly around 0.25!")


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
    # PART 2 QUESTIONS: DICE GAME, EXPECTED VALUE & SIMULATION DOTPLOT (ALL FRESH)
    # --------------------------------------------------------------------------
    st.divider()
    st.subheader("📝 Part 2 Check-In Questions: Sample Space, Expected Value & Simulation Dotplots")

    dq1, dq2 = st.columns(2)

    with dq1:
        with st.container(border=True):
            st.markdown("**Question 7 (Sum Showdown Probabilities):** Using the $6 \\times 6$ sample space grid above, which player has the higher theoretical probability of winning?")
            a_d1 = st.radio(
                "Q7:",
                [
                    "Player 2 has a higher probability: P(Player 2) = 14/36 (≈ 38.9%) vs. P(Player 1) = 12/36 (≈ 33.3%).",
                    "Player 1 has a higher probability: P(Player 1) = 15/36 (≈ 41.7%) vs. P(Player 2) = 12/36 (≈ 33.3%).",
                    "Both players have an equal 13/36 probability of winning."
                ],
                index=None, key="dice_q1"
            )
            if a_d1:
                if a_d1.startswith("Player 2 has a higher"):
                    st.success("✅ Correct! Sums {3, 5, 7} give 2 + 4 + 6 = **12/36** ways for Player 1, while sums {6, 8, 10, 12} give 5 + 5 + 3 + 1 = **14/36** ways for Player 2.")
                else:
                    st.error("❌ Count the cells in the $6 \\times 6$ grid: P1 gets $2 + 4 + 6 = 12$ cells; P2 gets $5 + 5 + 3 + 1 = 14$ cells.")

        with st.container(border=True):
            st.markdown("**Question 8 (Expected Value in Quality Control):** A factory produces solar cells where the true probability of a cell having a micro-crack is **$0.12$**. If an engineer inspects a random batch of **25 solar cells**, how many cracked cells should they expect, and if Batch #1 has 4 cracked cells, will Batch #2 definitely have 4?")
            a_d2 = st.radio(
                "Q8:",
                [
                    "Expected count = 25 × 0.12 = 3.0 cracked cells; Batch #2 will NOT necessarily have 4 because independent random batches vary around the expected value of 3.",
                    "Expected count = 4.0 cracked cells; Batch #2 will also have 4 because batches are identical.",
                    "Expected count = 25 / 0.12 ≈ 208 cells; Batch #2 will have 0 cracked cells to balance out Batch #1."
                ],
                index=None, key="dice_q2"
            )
            if a_d2:
                if a_d2.startswith("Expected count = 25 × 0.12"):
                    st.success("✅ Spot on! $E(X) = n \\cdot p = 25(0.12) = 3$ cracked cells, and random variation means individual batches fluctuate around 3.")
                else:
                    st.error("❌ Multiply sample size by probability: $25 \\times 0.12 = 3$ expected cracked cells.")

    with dq2:
        with st.container(border=True):
            st.markdown(
                "**Question 9 & 10 (Simulation Dotplot Analysis):** A basketball player makes **$75\\%$ ($p = 0.75$)** of her free throws. "
                "A student simulates **30 trials**, where each trial consists of shooting **8 free throws**, and plots the number of shots made per trial below:"
            )

            # Fresh 30-trial simulation dotplot (counts at 3, 4, 5, 6, 7, 8 -> sum = 30)
            dot_counts = {3: 1, 4: 3, 5: 6, 6: 10, 7: 7, 8: 3}
            dot_records = []
            for made_val, freq in dot_counts.items():
                for stack in range(1, freq + 1):
                    dot_records.append({"Shots Made (out of 8)": made_val, "Trial Stack": stack})

            dot_spec = {
                "title": "Simulation of 30 Trials (8 Free Throws per Trial, p = 0.75)",
                "height": 190,
                "data": {"values": dot_records},
                "mark": {"type": "circle", "size": 110, "color": "#0d9488"},
                "encoding": {
                    "x": {"field": "Shots Made (out of 8)", "type": "quantitative", "scale": {"domain": [2.5, 8.5]}, "axis": {"tickMinStep": 1}},
                    "y": {"field": "Trial Stack", "type": "quantitative", "title": "Number of Trials", "axis": {"tickMinStep": 2}}
                }
            }
            st.vega_lite_chart(dot_spec, use_container_width=True)

            a_d3 = st.radio(
                "Based on the dotplot, what does the single dot at 3 represent, and what is the estimated probability of making 7 or more shots (out of 8)?",
                [
                    "The dot at 3 represents 1 simulated trial of 8 free throws where she made exactly 3 shots; P̂(≥ 7 makes) = (7 + 3) / 30 = 10/30 ≈ 0.333.",
                    "The dot at 3 represents making 3 shots in a row; P̂(≥ 7 makes) = 7 / 30 ≈ 0.233.",
                    "The dot at 3 represents 3 trials where she missed every shot; P̂(≥ 7 makes) = 10 / 8 = 1.25."
                ],
                index=None, key="dice_q3"
            )
            if a_d3:
                if a_d3.startswith("The dot at 3 represents 1 simulated trial"):
                    st.success("✅ Nailed it! Each dot is one 8-shot trial, and $7 + 3 = 10$ out of $30$ trials had 7 or 8 makes ($10/30 \\approx 33.3\\%$).")
                else:
                    st.error("❌ Count the dots at 7 (7 dots) and 8 (3 dots) out of the 30 total dots: $(7 + 3)/30 = 10/30 \\approx 0.333$.")
