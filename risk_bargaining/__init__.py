from otree.api import *
import random
import json
import string


doc = "Risk Taking and Bargaining Study"


def make_typing_strings():
    rng = random.Random("risk-bargaining-typing-task")
    return [
        "".join(rng.choice(string.ascii_letters) for _ in range(24))
        for _ in range(8)
    ]


TYPING_STRINGS = make_typing_strings()


class C(BaseConstants):
    NAME_IN_URL = "risk_bargaining"
    PLAYERS_PER_GROUP = 2
    NUM_ROUNDS = 1
    TOTAL_TOKENS = 100
    WAIT_SECONDS = 120
    BARGAINING_SECONDS = 180


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    treatment = models.StringField(blank=True)
    endowment_a = models.IntegerField(initial=50)
    endowment_b = models.IntegerField(initial=50)
    joint_investment = models.IntegerField(min=0, max=100, blank=True)
    fallback_investment = models.IntegerField(min=0, max=100, blank=True)
    agreement_reached = models.BooleanField(initial=False)
    stage3_payoff = models.FloatField(blank=True)
    chat_log = models.LongStringField(blank=True)


class Player(BasePlayer):
    stage1_investment = models.IntegerField(min=0, max=100)
    stage1_payoff = models.FloatField(blank=True)
    endowment = models.IntegerField(initial=50)
    private_proposal = models.IntegerField(min=0, max=100, blank=True)
    negotiation_offer = models.IntegerField(min=0, max=100, blank=True)
    typing_text = models.LongStringField(blank=True)
    typing_seconds = models.FloatField(blank=True)
    typing_completed = models.BooleanField(initial=False)
    confirmed_offer = models.IntegerField(blank=True)
    final_payoff = models.FloatField(blank=True)


def assign_treatments_and_payoffs(subsession):
    """Pair high-risk with low-risk participants, then randomize treatments."""
    players = list(subsession.get_players())
    if len(players) < 2:
        return
    if len(players) % C.PLAYERS_PER_GROUP:
        raise ValueError("The participant count must be even because participants work in pairs.")

    # Randomize ties before ranking, then pair the top half with the bottom half.
    random.shuffle(players)
    ranked = sorted(players, key=lambda p: p.stage1_investment, reverse=True)
    half = len(ranked) // 2
    pairs = [[ranked[i], ranked[-1 - i]] for i in range(half)]
    subsession.set_group_matrix(pairs)

    groups = list(subsession.get_groups())
    treatment_cycle = ["T1", "T2", "T3", "T4"] * (
        (len(groups) + 3) // 4
    )
    treatment_cycle = treatment_cycle[:len(groups)]
    random.shuffle(treatment_cycle)

    for group, treatment in zip(groups, treatment_cycle):
        group.treatment = treatment
        if group.treatment in ["T1", "T3"]:
            group.endowment_a = 50
            group.endowment_b = 50
            group.get_players()[0].endowment = 50
            group.get_players()[1].endowment = 50

    # In T2, randomize whether the higher or lower Stage 1 investor gets 80.
    t2_groups = [g for g in groups if g.treatment == "T2"]
    high_investor_gets_80 = [True] * (len(t2_groups) // 2)
    low_investor_gets_80 = [False] * (len(t2_groups) // 2)
    directions = high_investor_gets_80 + low_investor_gets_80
    if len(t2_groups) % 2:
        directions.append(random.choice([True, False]))
    random.shuffle(directions)

    for group, high_gets_80 in zip(t2_groups, directions):
        players_in_group = group.get_players()
        if players_in_group[0].stage1_investment == players_in_group[1].stage1_investment:
            higher_risk = random.choice(players_in_group)
        else:
            higher_risk = max(players_in_group, key=lambda p: p.stage1_investment)
        recipient_80 = higher_risk if high_gets_80 else (
            players_in_group[0] if higher_risk == players_in_group[1] else players_in_group[1]
        )
        recipient_20 = players_in_group[0] if recipient_80 == players_in_group[1] else players_in_group[1]
        recipient_80.endowment = 80
        recipient_20.endowment = 20
        group.endowment_a = players_in_group[0].endowment
        group.endowment_b = players_in_group[1].endowment


def calculate_stage1_payoff(group):
    for player in group.get_players():
        investment = player.stage1_investment
        safe_tokens = C.TOTAL_TOKENS - investment
        risky_return = 2.5 * investment if random.random() < 0.5 else 0
        player.stage1_payoff = safe_tokens + risky_return


def calculate_stage3_payoff(group, investment):
    risky_return = 2.5 * investment if random.random() < 0.5 else 0
    team_payoff = (C.TOTAL_TOKENS - investment) + risky_return
    group.stage3_payoff = team_payoff
    for p in group.get_players():
        p.final_payoff = team_payoff / 2


class Introduction(Page):
    form_model = None


class Stage1(Page):
    form_model = "player"
    form_fields = ["stage1_investment"]

    @staticmethod
    def vars_for_template(player):
        return dict(initial_investment=50)


class Stage1WaitPage(WaitPage):
    wait_for_all_groups = True
    title_text = "Waiting for the group"
    body_text = "Please wait here. The computer is setting up the next stage."

    @staticmethod
    def after_all_players_arrive(subsession):
        assign_treatments_and_payoffs(subsession)
        for group in subsession.get_groups():
            calculate_stage1_payoff(group)


class TreatmentInfo(Page):
    @staticmethod
    def vars_for_template(player):
        group = player.group
        treatment_details = {
            "T1": ("50/50 tokens · Rest", "You and your partner each received 50 tokens for Stage 2.", "Please rest for two minutes."),
            "T2": ("80/20 tokens · Rest", "In your group, one member gets 80 tokens and the other member gets 20 tokens for Stage 2.", "Please rest for two minutes."),
            "T3": ("50/50 tokens · Typing", "After you both finish, you and your partner will each have 50 tokens for Stage 2.", "You will complete a short typing task."),
            "T4": ("80/20 tokens · Typing", "In your group, the faster typist gets 80 tokens and the other member gets 20 tokens for Stage 2. If you tie, the computer will choose randomly.", "You will complete a short typing task."),
        }
        condition_title, split_message, task_message = treatment_details[group.treatment]
        return dict(
            treatment=group.treatment,
            treatment_class=group.treatment.lower(),
            condition_title=condition_title,
            split_message=split_message,
            task_message=task_message,
            endowment=player.endowment,
            partner_endowment=player.get_others_in_group()[0].endowment,
        )

class PassiveWait(Page):
    timeout_seconds = C.WAIT_SECONDS
    form_model = None

    @staticmethod
    def is_displayed(player):
        return player.group.treatment in ["T1", "T2"]


class EffortTask(Page):
    form_model = "player"
    form_fields = ["typing_text", "typing_seconds"]

    @staticmethod
    def is_displayed(player):
        return player.group.treatment in ["T3", "T4"]

    @staticmethod
    def vars_for_template(player):
        return dict()

    @staticmethod
    def js_vars(player):
        return dict(target_strings=TYPING_STRINGS)

    @staticmethod
    def error_message(player, values):
        try:
            completed_strings = json.loads(values.get("typing_text") or "[]")
        except (TypeError, json.JSONDecodeError):
            completed_strings = []
        if completed_strings != TYPING_STRINGS:
            return "Please finish all 8 strings before continuing."

    @staticmethod
    def before_next_page(player, timeout_happened):
        try:
            player.typing_completed = json.loads(player.typing_text or "[]") == TYPING_STRINGS
        except (TypeError, json.JSONDecodeError):
            player.typing_completed = False


class Stage2WaitPage(WaitPage):
    title_text = "Waiting for your partner"
    body_text = "Please wait for your partner. You will move on together."

    @staticmethod
    def after_all_players_arrive(group):
        players = group.get_players()
        if group.treatment == "T3":
            for player in players:
                player.endowment = 50
            group.endowment_a = group.endowment_b = 50
        elif group.treatment == "T4":
            first, second = players
            first_time = first.typing_seconds if first.typing_seconds is not None else float("inf")
            second_time = second.typing_seconds if second.typing_seconds is not None else float("inf")
            if first_time == second_time:
                faster = random.choice(players)
            else:
                faster = first if first_time < second_time else second
            slower = second if faster == first else first
            faster.endowment = 80
            slower.endowment = 20
            group.endowment_a = first.endowment
            group.endowment_b = second.endowment


class PrivateProposal(Page):
    form_model = "player"
    form_fields = ["private_proposal"]

    @staticmethod
    def vars_for_template(player):
        group = player.group
        condition_titles = {
            "T1": "50/50 tokens · Rest",
            "T2": "80/20 tokens · Rest",
            "T3": "50/50 tokens · Typing",
            "T4": "80/20 tokens · Typing",
        }
        stage2_rules = {
            "T1": "In Stage 2, both people in your group received 50 tokens.",
            "T2": "In Stage 2, one person in your group received 80 tokens and the other person received 20 tokens.",
            "T3": "In Stage 2, both people in your group received 50 tokens after both completed the typing task.",
            "T4": "In Stage 2, the faster typist in your group received 80 tokens and the other person received 20 tokens. A tie was decided randomly.",
        }
        return dict(
            treatment=group.treatment,
            treatment_class=group.treatment.lower(),
            condition_title=condition_titles[group.treatment],
            stage2_rule=stage2_rules[group.treatment],
            endowment=player.endowment,
            partner_endowment=player.get_others_in_group()[0].endowment,
        )


class BargainingStartWaitPage(WaitPage):
    title_text = "Waiting for your partner"
    body_text = "When both of you have made your private choice, your three-minute discussion will begin."


class Bargaining(Page):
    form_model = "player"
    form_fields = ["negotiation_offer"]
    timeout_seconds = C.BARGAINING_SECONDS

    @staticmethod
    def vars_for_template(player):
        initial_offer = player.field_maybe_none("private_proposal") or 50
        return dict(
            endowment=player.endowment,
            partner_endowment=player.get_others_in_group()[0].endowment,
            treatment=player.group.treatment,
            treatment_class=player.group.treatment.lower(),
            initial_offer=initial_offer,
            initial_success_team=100 - initial_offer + 2.5 * initial_offer,
            initial_failure_team=100 - initial_offer,
            condition_title={
                "T1": "50/50 tokens · Rest",
                "T2": "80/20 tokens · Rest",
                "T3": "50/50 tokens · Typing",
                "T4": "80/20 tokens · Typing",
            }[player.group.treatment],
        )

    @staticmethod
    def js_vars(player):
        return dict(id_in_group=player.id_in_group)

    @staticmethod
    def live_method(player, data):
        if not data:
            return
        group = player.group
        players = group.get_players()
        partner = player.get_others_in_group()[0]

        if data.get("type") != "confirm":
            return

        try:
            amount = int(data.get("amount"))
        except (TypeError, ValueError):
            return
        if not 0 <= amount <= 100:
            return

        if not group.agreement_reached:
            # Only a Confirm click changes the stored confirmation. Moving the
            # slider is just a local draft and does not reach this method.
            player.confirmed_offer = amount
            partner_confirmation = partner.field_maybe_none("confirmed_offer")
            if partner_confirmation == amount:
                group.joint_investment = amount
                group.agreement_reached = True
            else:
                group.joint_investment = None
                group.agreement_reached = False

        confirmed_values = [
            p.field_maybe_none("confirmed_offer") for p in players
        ]
        all_confirmed = all(value is not None for value in confirmed_values)
        confirmation_mismatch = (
            all_confirmed and len(set(confirmed_values)) > 1
        )

        def state_for(recipient):
            other = recipient.get_others_in_group()[0]
            return dict(
                kind="offer_state",
                own_confirmation=recipient.field_maybe_none("confirmed_offer"),
                partner_confirmed=(
                    other.field_maybe_none("confirmed_offer") is not None
                ),
                confirmation_mismatch=confirmation_mismatch,
                agreement=group.agreement_reached,
                investment=group.field_maybe_none("joint_investment"),
            )

        return {p.id_in_group: state_for(p) for p in players}


class Results(Page):
    @staticmethod
    def vars_for_template(player):
        return dict(
            stage1_payoff=player.stage1_payoff,
            stage1_payment_value=player.stage1_payoff / 2,
            stage3_payoff=player.group.stage3_payoff,
            stage3_personal_payoff=player.group.stage3_payoff / 2,
            agreement_reached=player.group.agreement_reached,
            investment=player.group.joint_investment,
            treatment=player.group.treatment,
            treatment_class=player.group.treatment.lower(),
            condition_title={
                "T1": "50/50 tokens · Rest",
                "T2": "80/20 tokens · Rest",
                "T3": "50/50 tokens · Typing",
                "T4": "80/20 tokens · Typing",
            }[player.group.treatment],
            payment_stage=player.session.vars.get("final_payment_stage", "Stage 3"),
            final_payoff=player.final_payoff,
        )


class Stage3ResultsWaitPage(WaitPage):
    title_text = "Waiting for your partner"
    body_text = "Please wait for your partner. You will see the results together."

    @staticmethod
    def after_all_players_arrive(group):
        if not group.agreement_reached or group.field_maybe_none("joint_investment") is None:
            group.fallback_investment = random.randint(0, 100)
            group.joint_investment = group.fallback_investment
            group.agreement_reached = False
        calculate_stage3_payoff(group, group.joint_investment)


class FinalPaymentWaitPage(WaitPage):
    wait_for_all_groups = True
    title_text = "Preparing your result"
    body_text = "Please wait. The computer is choosing which stage will count for payment."

    @staticmethod
    def after_all_players_arrive(subsession):
        session = subsession.session
        session.vars["final_payment_stage"] = random.choice(["Stage 1", "Stage 3"])
        for player in subsession.get_players():
            player.final_payoff = (
                player.stage1_payoff / 2
                if session.vars["final_payment_stage"] == "Stage 1"
                else player.group.stage3_payoff / 2
            )


page_sequence = [
    Introduction,
    Stage1,
    Stage1WaitPage,
    TreatmentInfo,
    PassiveWait,
    EffortTask,
    Stage2WaitPage,
    PrivateProposal,
    BargainingStartWaitPage,
    Bargaining,
    Stage3ResultsWaitPage,
    FinalPaymentWaitPage,
    Results,
]

