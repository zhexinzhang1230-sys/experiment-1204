from os import environ

SESSION_CONFIGS = [
    dict(
        name="risk_bargaining",
        display_name="Joint Risk-Taking Bargaining",
        # This number is only for the built-in demo. Choose the real session size in oTree.
        num_demo_participants=8,
        app_sequence=["risk_bargaining"],
    ),
]

SESSION_CONFIG_DEFAULTS = dict(
    real_world_currency_per_point=1.0,
    participation_fee=0.0,
    doc="",
)

PARTICIPANT_FIELDS = []
SESSION_FIELDS = ["final_payment_stage"]
REAL_WORLD_CURRENCY_CODE = "USD"
USE_POINTS = True
POINTS_DECIMAL_PLACES = 2
POINTS_CUSTOM_NAME = "dollars"
LANGUAGE_CODE = "en"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = environ.get("OTREE_ADMIN_PASSWORD", "change-me")
DEMO_PAGE_INTRO_HTML = ""
SECRET_KEY = "replace-this-for-production"
ROOMS = [
    dict(
        name='room1',
        display_name='Room 1',
        participant_label_file='_rooms/excenlab.txt',
        use_secure_urls=True
    ),

]
OTREE_AUTH_LEVEL = "STUDY"

