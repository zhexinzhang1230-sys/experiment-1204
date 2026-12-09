from otree.api import *
import random
import json


doc = "Risk Taking and Bargaining Study"


def make_typing_strings():
    rng = random.Random("risk-bargaining-typing-task")
    # Leave out letters that can look like numbers or other letters.
    clear_letters = "ACDEFGHJKMNPRSTUVWXYZacdefghjkmnprstuvwxyz"
    return [
        "".join(rng.choice(clear_letters) for _ in range(24))
        for _ in range(4)
    ]


TYPING_STRINGS = make_typing_strings()
GROUP_NAMES = {
    "T1": "Group 1",
    "T2": "Group 2",
    "T3": "Group 3",
    "T4": "Group 4",
}


class C(BaseConstants):
    NAME_IN_URL = "risk_bargaining"
    PLAYERS_PER_GROUP = 2
    NUM_ROUNDS = 1
    TOTAL_DOLLARS = 10
    BARGAINING_SECONDS = 600


class Subsession(BaseSubsession):
    pass


class Group(BaseGroup):
    treatment = models.StringField(blank=True)
    endowment_a = models.IntegerField(initial=5)
    endowment_b = models.IntegerField(initial=5)
    joint_investment = models.IntegerField(min=0, max=10, blank=True)
    agreement_reached = models.BooleanField(initial=False)
    cooperation_declined = models.BooleanField(initial=False)
    stage3_payoff = models.FloatField(blank=True)
    chat_log = models.LongStringField(blank=True)


class Player(BasePlayer):
    stage1_investment = models.IntegerField(min=0, max=10)
    stage1_payoff = models.FloatField(blank=True)
    endowment = models.IntegerField(initial=5)
    private_proposal = models.IntegerField(min=0, max=10, blank=True)
    typing_text = models.LongStringField(blank=True)
    typing_seconds = models.FloatField(blank=True)
    typing_completed = models.BooleanField(initial=False)
    confirmed_offer = models.IntegerField(blank=True)
    stage3_personal_payoff = models.FloatField(blank=True)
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
            group.endowment_a = 5
            group.endowment_b = 5
            group.get_players()[0].endowment = 5
            group.get_players()[1].endowment = 5

    # In T2, randomize whether the higher or lower Stage 1 investor gets $8.
    t2_groups = [g for g in groups if g.treatment == "T2"]
    high_investor_gets_8 = [True] * (len(t2_groups) // 2)
    low_investor_gets_8 = [False] * (len(t2_groups) // 2)
    directions = high_investor_gets_8 + low_investor_gets_8
    if len(t2_groups) % 2:
        directions.append(random.choice([True, False]))
    random.shuffle(directions)

    for group, high_gets_8 in zip(t2_groups, directions):
        players_in_group = group.get_players()
        if players_in_group[0].stage1_investment == players_in_group[1].stage1_investment:
            higher_risk = random.choice(players_in_group)
        else:
            higher_risk = max(players_in_group, key=lambda p: p.stage1_investment)
        recipient_8 = higher_risk if high_gets_8 else (
            players_in_group[0] if higher_risk == players_in_group[1] else players_in_group[1]
        )
        recipient_2 = players_in_group[0] if recipient_8 == players_in_group[1] else players_in_group[1]
        recipient_8.endowment = 8
        recipient_2.endowment = 2
        group.endowment_a = players_in_group[0].endowment
        group.endowment_b = players_in_group[1].endowment


def calculate_stage1_payoff(group):
    for player in group.get_players():
        investment = player.stage1_investment
        safe_money = C.TOTAL_DOLLARS - investment
        risky_return = 2.5 * investment if random.random() < 0.5 else 0
        player.stage1_payoff = safe_money + risky_return


def calculate_stage3_payoff(group, investment):
    risky_return = 2.5 * investment if random.random() < 0.5 else 0
    team_payoff = (C.TOTAL_DOLLARS - investment) + risky_return
    group.stage3_payoff = team_payoff
    for p in group.get_players():
        p.stage3_personal_payoff = team_payoff * p.endowment / C.TOTAL_DOLLARS


class Introduction(Page):
    form_model = None


class Stage1(Page):
    form_model = "player"
    form_fields = ["stage1_investment"]

    @staticmethod
    def vars_for_template(player):
        return dict(initial_investment=5)


class Stage1WaitPage(WaitPage):
    wait_for_all_groups = True
    title_text = "Please wait"
    body_text = "The computer is matching you with a partner."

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
            "T1": ("You and your partner each get $5.", "There is no task. You can go to Stage 3 now."),
            "T2": ("One of you gets $8. The other gets $2. The computer picked who gets each amount.", "There is no task. You can go to Stage 3 now."),
            "T3": ("You and your partner each get $5 after you both finish typing.", "Type four lines of letters. There are no numbers. If you type a wrong letter, the page tells you right away, and you must press Backspace before you can type more. There is no time limit. Your typing speed does not matter. You only need to finish all four lines."),
            "T4": ("You and your partner each have a task to do. Type four lines of letters. There are no numbers. If you type a wrong letter, the page tells you right away, and you must press Backspace before you can type more.", "The faster typist gets $8, and the other gets $2. If you both take the same amount of time, the computer picks one of you at random to get $8. In that case, each of you has a 50% chance of getting $8, and the other person gets $2."),
        }
        first_message, second_message = treatment_details[group.treatment]
        return dict(
            treatment=group.treatment,
            treatment_class=group.treatment.lower(),
            condition_title=GROUP_NAMES[group.treatment],
            first_message=first_message,
            second_message=second_message,
            endowment=player.endowment,
            partner_endowment=player.get_others_in_group()[0].endowment,
        )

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
            return "Please finish all four lines before you go on."

    @staticmethod
    def before_next_page(player, timeout_happened):
        try:
            player.typing_completed = json.loads(player.typing_text or "[]") == TYPING_STRINGS
        except (TypeError, json.JSONDecodeError):
            player.typing_completed = False


class Stage2WaitPage(WaitPage):
    title_text = "Waiting for your partner"
    body_text = "Your partner is still typing. Please wait here."

    @staticmethod
    def is_displayed(player):
        return player.group.treatment in ["T3", "T4"]

    @staticmethod
    def after_all_players_arrive(group):
        players = group.get_players()
        if group.treatment == "T3":
            for player in players:
                player.endowment = 5
            group.endowment_a = group.endowment_b = 5
        elif group.treatment == "T4":
            first, second = players
            first_time = first.typing_seconds if first.typing_seconds is not None else float("inf")
            second_time = second.typing_seconds if second.typing_seconds is not None else float("inf")
            if first_time == second_time:
                faster = random.choice(players)
            else:
                faster = first if first_time < second_time else second
            slower = second if faster == first else first
            faster.endowment = 8
            slower.endowment = 2
            group.endowment_a = first.endowment
            group.endowment_b = second.endowment


class Stage2Summary(Page):
    form_model = None

    @staticmethod
    def vars_for_template(player):
        group = player.group
        stage2_rules = {
            "T1": "You and your partner each got $5.",
            "T2": "One of you got $8. The other got $2. The computer picked who got each amount.",
            "T3": "You and your partner each typed four lines of letters. Typing speed did not change how much you got. You each got $5.",
            "T4": "You and your partner each typed four lines of letters. The faster typist got $8, and the other got $2. If you took the same amount of time, the computer picked at random who got $8.",
        }
        typing_result = ""
        if group.treatment == "T4":
            partner = player.get_others_in_group()[0]
            if player.typing_seconds == partner.typing_seconds:
                chosen = "you" if player.endowment == 8 else "your partner"
                typing_result = f"You both took the same amount of time. The computer picked {chosen} at random to get $8."
            elif player.typing_seconds < partner.typing_seconds:
                typing_result = "You finished faster than your partner."
            else:
                typing_result = "Your partner finished faster than you."
        return dict(
            treatment=group.treatment,
            treatment_class=group.treatment.lower(),
            condition_title=GROUP_NAMES[group.treatment],
            stage2_rule=stage2_rules[group.treatment],
            typing_result=typing_result,
            endowment=player.endowment,
            partner_endowment=player.get_others_in_group()[0].endowment,
            your_share_percent=player.endowment * 10,
            partner_share_percent=player.get_others_in_group()[0].endowment * 10,
            example_your_amount=player.endowment * 2.5,
            example_partner_amount=player.get_others_in_group()[0].endowment * 2.5,
        )


class PrivateProposal(Page):
    form_model = "player"
    form_fields = ["private_proposal"]

    @staticmethod
    def vars_for_template(player):
        return dict(
            treatment_class=player.group.treatment.lower(),
            condition_title=GROUP_NAMES[player.group.treatment],
            initial_private_proposal=5,
            endowment=player.endowment,
            partner_endowment=player.get_others_in_group()[0].endowment,
            your_share_percent=player.endowment * 10,
            partner_share_percent=player.get_others_in_group()[0].endowment * 10,
            example_your_amount=player.endowment * 2.5,
            example_partner_amount=player.get_others_in_group()[0].endowment * 2.5,
        )


class BargainingStartWaitPage(WaitPage):
    title_text = "Waiting for your partner"
    body_text = "When your partner is ready, you will have 10 minutes to chat."


class Bargaining(Page):
    timeout_seconds = C.BARGAINING_SECONDS

    @staticmethod
    def vars_for_template(player):
        # The private answer is recorded only; it never sets a bargaining choice.
        initial_offer = 5
        share = player.endowment / C.TOTAL_DOLLARS
        return dict(
            endowment=player.endowment,
            partner_endowment=player.get_others_in_group()[0].endowment,
            your_share_percent=player.endowment * 10,
            partner_share_percent=player.get_others_in_group()[0].endowment * 10,
            treatment=player.group.treatment,
            treatment_class=player.group.treatment.lower(),
            initial_offer=initial_offer,
            initial_success_personal=(C.TOTAL_DOLLARS - initial_offer + 2.5 * initial_offer) * share,
            initial_failure_personal=(C.TOTAL_DOLLARS - initial_offer) * share,
            condition_title=GROUP_NAMES[player.group.treatment],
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

        action = data.get("type")
        if action not in ["confirm", "decline"]:
            return

        if not group.agreement_reached and not group.cooperation_declined:
            if action == "decline":
                group.cooperation_declined = True
                group.joint_investment = None
            else:
                try:
                    amount = int(data.get("amount"))
                except (TypeError, ValueError):
                    return
                if not 0 <= amount <= C.TOTAL_DOLLARS:
                    return
                # Moving the slider is only a draft. Confirm saves the choice.
                player.confirmed_offer = amount
                partner_confirmation = partner.field_maybe_none("confirmed_offer")
                if partner_confirmation == amount:
                    group.joint_investment = amount
                    group.agreement_reached = True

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
                declined=group.cooperation_declined,
                investment=group.field_maybe_none("joint_investment"),
            )

        return {p.id_in_group: state_for(p) for p in players}


class Results(Page):
    @staticmethod
    def vars_for_template(player):
        return dict(
            stage1_payoff=player.stage1_payoff,
            stage1_payment_value=float(cu(player.stage1_payoff / 2)),
            stage3_payoff=player.group.stage3_payoff,
            stage3_personal_payoff=player.stage3_personal_payoff,
            stage3_payment_value=float(cu(player.stage3_personal_payoff)),
            agreement_reached=player.group.agreement_reached,
            cooperation_declined=player.group.cooperation_declined,
            investment=player.group.field_maybe_none("joint_investment"),
            treatment=player.group.treatment,
            treatment_class=player.group.treatment.lower(),
            condition_title=GROUP_NAMES[player.group.treatment],
            payment_stage=player.session.vars.get("final_payment_stage", "Stage 3"),
            final_payoff=player.final_payoff,
        )


class Stage3ResultsWaitPage(WaitPage):
    title_text = "Waiting for your partner"
    body_text = "Please wait for your partner. You will see the result together."

    @staticmethod
    def after_all_players_arrive(group):
        if group.agreement_reached and group.field_maybe_none("joint_investment") is not None:
            calculate_stage3_payoff(group, group.joint_investment)
        else:
            group.agreement_reached = False
            group.joint_investment = None
            group.stage3_payoff = C.TOTAL_DOLLARS
            for player in group.get_players():
                player.stage3_personal_payoff = player.endowment


class FinalPaymentWaitPage(WaitPage):
    wait_for_all_groups = False
    title_text = "Preparing your payment"
    body_text = "Please wait. Your payment is being prepared."

    @staticmethod
    def after_all_players_arrive(group):
        session = group.get_players()[0].session
        payment_stage = session.vars.get("final_payment_stage")
        if payment_stage not in ["Stage 1", "Stage 3"]:
            payment_stage = random.choice(["Stage 1", "Stage 3"])
            session.vars["final_payment_stage"] = payment_stage
        for player in group.get_players():
            payment = (
                player.stage1_payoff / 2
                if payment_stage == "Stage 1"
                else player.stage3_personal_payoff
            )
            player.payoff = cu(payment)
            player.final_payoff = float(player.payoff)


page_sequence = [
    Introduction,
    Stage1,
    Stage1WaitPage,
    TreatmentInfo,
    EffortTask,
    Stage2WaitPage,
    Stage2Summary,
    PrivateProposal,
    BargainingStartWaitPage,
    Bargaining,
    Stage3ResultsWaitPage,
    FinalPaymentWaitPage,
    Results,
]

