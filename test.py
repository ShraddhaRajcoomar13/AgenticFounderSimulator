
import os
import json
import re
import pygame
import speech_recognition as sr
import pyttsx3

from openai import OpenAI


# ============================================================
# CLOUD COST MODEL CONFIGURATION
# ============================================================

COMPUTE_PRICE_PER_INSTANCE_HOUR = 0.05
STORAGE_PRICE_PER_GB_MONTH = 0.023
DATA_TRANSFER_PRICE_PER_GB = 0.09
DATABASE_PRICE_PER_INSTANCE_HOUR = 0.05
CACHE_PRICE_PER_INSTANCE_HOUR = 0.02
LOAD_BALANCER_MONTHLY_PRICE = 25.00
MONITORING_MONTHLY_PRICE = 15.00

HOURS_PER_MONTH = 730
REQUESTS_PER_APP_INSTANCE_MONTH = 1_000_000


# ============================================================
# INITIALISE PYGAME
# ============================================================

pygame.init()

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pygame.display.set_caption("Architecture Escape Room")


# ============================================================
# OPENAI
# ============================================================

api_key = os.getenv("OPENAI_API_KEY")

if api_key:
    client = OpenAI(api_key=api_key)
else:
    client = None


# ============================================================
# SPEECH RECOGNITION / TTS
# ============================================================

recognizer = sr.Recognizer()

tts_engine = pyttsx3.init()
tts_engine.setProperty("rate", 165)


# ============================================================
# LOAD BACKGROUNDS
# ============================================================

background = pygame.image.load("bg.png").convert()

DESIGN_WIDTH = 1071
DESIGN_HEIGHT = 600

scale = min(WINDOW_WIDTH / DESIGN_WIDTH, WINDOW_HEIGHT / DESIGN_HEIGHT)

scaled_width = int(DESIGN_WIDTH * scale)
scaled_height = int(DESIGN_HEIGHT * scale)

background = pygame.transform.smoothscale(background, (scaled_width, scaled_height))

offset_x = (WINDOW_WIDTH - scaled_width) // 2
offset_y = (WINDOW_HEIGHT - scaled_height) // 2

laptop_background = pygame.transform.smoothscale(
    pygame.image.load("bg2laptop.png").convert(),
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

building_background = pygame.transform.smoothscale(
    pygame.image.load("bg3building.png").convert(),
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

lock_background = pygame.transform.smoothscale(
    pygame.image.load("bg4lock.png").convert(),
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

if os.path.exists("cloudscreen.png"):
    cloud_background = pygame.transform.smoothscale(
        pygame.image.load("cloudscreen.png").convert(),
        (WINDOW_WIDTH, WINDOW_HEIGHT)
    )
else:
    cloud_background = None

if os.path.exists("bg6geoid.png"):
    geoid_background = pygame.transform.smoothscale(
        pygame.image.load("bg6geoid.png").convert(),
        (WINDOW_WIDTH, WINDOW_HEIGHT)
    )
else:
    geoid_background = None


# ============================================================
# MAIN ROOM OBJECTS
# ============================================================

button_data = {
    "Lock": {
        "file": "lk.png",
        "bottom_right": (161, 620),
        "size": (139, 160)
    },
    "Laptop": {
        "file": "comp.png",
        "bottom_right": (290, 478),
        "size": (220, 185)
    },
    "Cloud": {
        "file": "cloud.png",
        "bottom_right": (770, 90),
        "size": (500, 130)
    },
    "Building": {
        "file": "tow.png",
        "bottom_right": (672, 441),
        "size": (118, 430)
    },
    "GeoID": {
        "file": "geo.png",
        "bottom_right": (1100, 533),
        "size": (154, 211)
    }
}

buttons = {}

for name, data in button_data.items():
    image = pygame.image.load(data["file"]).convert_alpha()

    new_width = int(data["size"][0] * scale)
    new_height = int(data["size"][1] * scale)

    image = pygame.transform.smoothscale(image, (new_width, new_height))

    rect = image.get_rect()

    x = int(data["bottom_right"][0] * scale) + offset_x
    y = int(data["bottom_right"][1] * scale) + offset_y

    rect.bottomright = (x, y)

    buttons[name] = {
        "image": image,
        "rect": rect
    }


# ============================================================
# SCREEN STATE
# ============================================================

current_screen = "room"
previous_screen = "room"


# ============================================================
# FONTS
# ============================================================

title_font = pygame.font.Font(None, 52)
text_font = pygame.font.Font(None, 28)
small_font = pygame.font.Font(None, 20)
tiny_font = pygame.font.Font(None, 17)
micro_font = pygame.font.Font(None, 15)
code_font = pygame.font.SysFont("consolas", 16)
code_small_font = pygame.font.SysFont("consolas", 14)


# ============================================================
# LAPTOP BUTTONS
# ============================================================

speak_image = pygame.image.load("speak.png").convert_alpha()
listen_image = pygame.image.load("listen.png").convert_alpha()

speak_rect = speak_image.get_rect()
speak_rect.center = (108, 331)

listen_rect = listen_image.get_rect()
listen_rect.center = (257, 331)

clear_rect = pygame.Rect(58, 425, 100, 50)
back_rect = pygame.Rect(207, 425, 100, 50)


# ============================================================
# BUILDING BUTTONS
# ============================================================

building_reset_rect = pygame.Rect(60, 525, 130, 50)
building_call_rect = pygame.Rect(315, 525, 170, 50)
building_back_rect = pygame.Rect(610, 525, 130, 50)


# ============================================================
# LOCK BUTTONS / RECTS
# ============================================================

lock_editor_rect = pygame.Rect(183, 34, 423, 326)
lock_help_rect = pygame.Rect(185, 535, 105, 42)
lock_reset_rect = pygame.Rect(335, 535, 105, 42)
lock_back_rect = pygame.Rect(485, 535, 105, 42)
lock_language_dropdown_rect = pygame.Rect(183, 385, 185, 32)
lock_fix_dropdown_rect = pygame.Rect(385, 385, 220, 32)


# ============================================================
# CLOUD BUTTONS / RECTS
# ============================================================

cloud_growth_button_rect = pygame.Rect(55, 505, 145, 42)
cloud_reset_rect = pygame.Rect(220, 505, 105, 42)
cloud_back_rect = pygame.Rect(345, 505, 105, 42)


# ============================================================
# GEOID BUTTONS / RECTS
# ============================================================

geoid_start_rect = pygame.Rect(335, 505, 270, 44)
geoid_intro_back_rect = pygame.Rect(625, 505, 130, 44)

geoid_speak_rect = pygame.Rect(225, 520, 135, 45)
geoid_end_rect = pygame.Rect(380, 520, 120, 45)
geoid_continue_rect = pygame.Rect(520, 520, 120, 45)

geoid_accept_rect = pygame.Rect(225, 520, 110, 45)
geoid_counter_rect = pygame.Rect(355, 520, 120, 45)

geoid_try_again_rect = pygame.Rect(225, 520, 135, 45)
geoid_back_room_rect = pygame.Rect(380, 520, 170, 45)

geoid_confirm_end_rect = pygame.Rect(265, 430, 170, 45)
geoid_confirm_continue_rect = pygame.Rect(455, 430, 170, 45)


# ============================================================
# ARCHITECTURE CATEGORIES
# ============================================================

architecture_categories = {
    "Frontend": {
        "box": pygame.Rect(400, 60, 367, 85),
        "choices": [
            ("React", "react.png"),
            ("Flutter", "flutter.png"),
            ("Microservices", "microservices.png"),
            ("Excel", "excel.png")
        ]
    },
    "Backend": {
        "box": pygame.Rect(400, 159, 367, 85),
        "choices": [
            ("FastAPI", "fastapi.png"),
            ("Node.js", "nodejs.png"),
            ("Django", "django.png"),
            ("Photoshop", "photoshop.png")
        ]
    },
    "Database": {
        "box": pygame.Rect(400, 258, 367, 85),
        "choices": [
            ("PostgreSQL", "postgresql.png"),
            ("Redis", "redis.png"),
            ("MongoDB", "mongodb.png"),
            ("CSV", "csv.png")
        ]
    },
    "Integration": {
        "box": pygame.Rect(400, 357, 367, 85),
        "choices": [
            ("REST API", "restapi.png"),
            ("Message Queue", "messagequeue.png"),
            ("Direct Database", "database.png")
        ]
    },
    "Authentication": {
        "box": pygame.Rect(400, 455, 367, 85),
        "choices": [
            ("OAuth", "oauth.png"),
            ("Plain Passwords", "plainpasswords.png")
        ]
    }
}

choice_buttons = {}

for category, data in architecture_categories.items():
    box = data["box"]
    choices = data["choices"]

    choice_buttons[category] = []

    number_of_choices = len(choices)
    padding = 8
    gap = 6
    tile_height = box.height - padding * 2
    available_width = box.width - padding * 2 - gap * (number_of_choices - 1)
    tile_width = available_width // number_of_choices

    for index, (choice_name, filename) in enumerate(choices):
        image = pygame.image.load(filename).convert_alpha()
        image = pygame.transform.smoothscale(image, (tile_width, tile_height))

        x = box.x + padding + index * (tile_width + gap)
        y = box.y + padding

        rect = pygame.Rect(x, y, tile_width, tile_height)

        choice_buttons[category].append({
            "name": choice_name,
            "image": image,
            "rect": rect
        })

selected_choices = {
    "Frontend": None,
    "Backend": None,
    "Database": None,
    "Integration": None,
    "Authentication": None
}


# ============================================================
# LAPTOP STATE
# ============================================================

user_speech_text = ""
ai_response_text = ""
status_text = "Select your architecture choices."


# ============================================================
# BUILDING STATE
# ============================================================

building_call_active = False
building_call_transcript = []
building_ai_text = ""
building_user_text = ""
building_status_text = "Press CALL to join the 11pm production incident."


# ============================================================
# LOCK STATE
# ============================================================

default_lock_code = """"""

lock_code_text = default_lock_code

lock_evaluation_text = (
    "Click Help, choose a language and fix category, "
    "then the security mentor will suggest a safer version."
)

lock_status_text = "Identify the vulnerability in this transfer payload."

lock_editor_active = False
lock_highlight_enabled = False

lock_help_open = False
lock_language_dropdown_open = False
lock_fix_dropdown_open = False

lock_selected_language = None
lock_selected_fix = None

lock_languages = [
    "Python",
    "JavaScript",
    "TypeScript",
    "Java",
    "C#",
    "Go"
]

lock_fix_categories = [
    "Validate input",
    "Authentication",
    "Authorization",
    "Rate limiting",
    "Encryption",
    "Audit logging",
    "Secrets management",
    "Timeout",
    "Retry",
    "Circuit breaker",
    "Fail closed",
    "Fail open",
    "Monitoring"
]


# ============================================================
# CLOUD STATE
# ============================================================

cloud_default_inputs = {
    "monthly_active_users": "10,000",
    "sessions_per_user": "10",
    "requests_per_session": "20",
    "average_response_size_kb": "100",
    "data_created_per_user_mb": "5",
    "peak_traffic_multiplier": "3",
    "application_servers": "2",
    "data_retention_years": "1"
}

cloud_inputs = cloud_default_inputs.copy()

cloud_input_labels = {
    "monthly_active_users": "Monthly Active Users",
    "sessions_per_user": "Sessions / User / Month",
    "requests_per_session": "Requests / Session",
    "average_response_size_kb": "Avg Response Size KB",
    "data_created_per_user_mb": "Data Created MB/User",
    "peak_traffic_multiplier": "Peak Traffic Multiplier",
    "application_servers": "App Servers",
    "data_retention_years": "Retention Years"
}

cloud_input_rects = {
    "monthly_active_users": pygame.Rect(245, 112, 110, 26),
    "sessions_per_user": pygame.Rect(245, 145, 110, 26),
    "requests_per_session": pygame.Rect(245, 178, 110, 26),
    "average_response_size_kb": pygame.Rect(245, 211, 110, 26),
    "data_created_per_user_mb": pygame.Rect(245, 244, 110, 26),
    "peak_traffic_multiplier": pygame.Rect(245, 277, 110, 26),
    "application_servers": pygame.Rect(245, 310, 110, 26),
    "data_retention_years": pygame.Rect(245, 343, 110, 26)
}

cloud_active_input = None
cloud_select_all_on_type = False
cloud_error_text = ""

cloud_growth_applied = False
cloud_growth_message = ""

cloud_growth_snapshot = {
    "current_users": None,
    "future_users": None,
    "current_cost": None,
    "future_cost": None
}


# ============================================================
# GEOID / INVESTOR STATE
# ============================================================

investor_phase = "intro"
investor_previous_phase = "intro"

investor_meeting_start_ticks = None
investor_pitch_processed = False
investor_final_generated = False

pitch_text = ""
investor_user_answer_text = ""
investor_message_text = ""
investor_status_text = "Ready to pitch."
investor_error_text = ""

investor_conversation_history = []
investor_offer = None

investor_score = {}
investor_total_score = None
investor_verdict = ""
investor_feedback = {
    "strongest_point": "",
    "biggest_risk": "",
    "what_convinced_me": "",
    "what_worried_me": "",
    "what_investigate_next": "",
    "what_improve": ""
}


# ============================================================
# GENERAL DRAW HELPERS
# ============================================================

def draw_wrapped_text(
    text,
    x,
    y,
    max_width,
    font,
    color=(40, 40, 45),
    max_lines=None
):
    lines_drawn = 0
    paragraphs = str(text).split("\n")

    for paragraph in paragraphs:
        words = paragraph.split()

        if not words:
            y += font.get_height() + 2
            continue

        current_line = ""

        for word in words:
            test_line = (current_line + " " + word).strip()

            if font.size(test_line)[0] <= max_width:
                current_line = test_line
            else:
                if current_line:
                    surface = font.render(current_line, True, color)
                    screen.blit(surface, (x, y))
                    y += font.get_height() + 2
                    lines_drawn += 1

                    if max_lines and lines_drawn >= max_lines:
                        return y

                current_line = word

        if current_line:
            surface = font.render(current_line, True, color)
            screen.blit(surface, (x, y))
            y += font.get_height() + 2
            lines_drawn += 1

            if max_lines and lines_drawn >= max_lines:
                return y

    return y


def draw_button(
    rect,
    label,
    fill=(65, 65, 80),
    outline=(120, 120, 140),
    font=None
):
    if font is None:
        font = text_font

    pygame.draw.rect(screen, fill, rect, border_radius=10)
    pygame.draw.rect(screen, outline, rect, width=2, border_radius=10)

    label_surface = font.render(label, True, (255, 255, 255))
    screen.blit(label_surface, label_surface.get_rect(center=rect.center))


def draw_panel(rect, fill=(18, 24, 38), outline=(70, 95, 140), radius=12):
    pygame.draw.rect(screen, fill, rect, border_radius=radius)
    pygame.draw.rect(screen, outline, rect, width=2, border_radius=radius)


# ============================================================
# SPEECH HELPERS
# ============================================================

def text_to_speech(text):
    try:
        if not text:
            return

        clean_text = (
            str(text)
            .replace("*", "")
            .replace("#", "")
            .replace("_", "")
            .replace("`", "")
        )

        tts_engine.say(clean_text)
        tts_engine.runAndWait()

    except Exception as e:
        print("TTS error:", e)


def capture_microphone_text(
    listening_status,
    processing_status,
    error_prefix,
    draw_function,
    timeout=5,
    phrase_time_limit=30
):
    try:
        if draw_function:
            draw_function()
            pygame.display.flip()

        with sr.Microphone() as source:
            print(listening_status)

            recognizer.adjust_for_ambient_noise(source, duration=0.5)

            audio = recognizer.listen(
                source,
                timeout=timeout,
                phrase_time_limit=phrase_time_limit
            )

        if draw_function:
            draw_function()
            pygame.display.flip()

        text = recognizer.recognize_google(audio)

        print("User said:", text)

        return text

    except sr.WaitTimeoutError:
        print(error_prefix, "No speech detected.")
        return ""

    except sr.UnknownValueError:
        print(error_prefix, "Could not understand speech.")
        return ""

    except sr.RequestError:
        print(error_prefix, "Speech recognition service unavailable.")
        return ""

    except Exception as e:
        print(error_prefix, e)
        return ""


# ============================================================
# LAPTOP FUNCTIONS
# ============================================================

def speech_to_text():
    global user_speech_text
    global status_text

    status_text = "Listening..."

    draw_laptop_screen()
    pygame.display.flip()

    text = capture_microphone_text(
        "Listening...",
        "Processing speech...",
        "Speech error:",
        draw_laptop_screen
    )

    if text:
        user_speech_text = text
        status_text = "Speech captured."
    else:
        status_text = "No clear speech captured."


def get_architecture_summary():
    summary = []

    for category, choice in selected_choices.items():
        if choice:
            summary.append(f"{category}: {choice}")
        else:
            summary.append(f"{category}: Not selected")

    return "\n".join(summary)


def ask_architecture_agent():
    global ai_response_text
    global status_text

    architecture = get_architecture_summary()

    if client is None:
        ai_response_text = (
            "The architecture agent is not connected. "
            "Please configure OPENAI_API_KEY."
        )
        status_text = "OpenAI API key not configured."
        return

    status_text = "Architecture agent thinking..."

    draw_laptop_screen()
    pygame.display.flip()

    system_prompt = """
You are a senior technical architect mentoring teams during a hackathon.

Your job is to challenge the team's reasoning, not simply tell them whether
their choices are right or wrong.

Evaluate the architecture against user requirements, scale, maintainability,
security, reliability, integration, cost, future scalability, simplicity,
and business context.

Do not recommend complexity without justification.
Do not automatically recommend microservices.
A simple architecture may be better for an early stage startup.

Ask challenging architectural questions.
Focus on trade-offs.
Your response will be converted to speech.
Keep the response concise. No more than 3 lines.

Structure the response as: (1 sentence each) - should prompt thought but be simple and understandable and memorable. only main concepts.

WHAT IS GOOD:

...

THINK ABOUT:
...

ONE IMPROVEMENT:
...
"""

    spoken_requirements = (
        user_speech_text
        if user_speech_text
        else
        "No spoken requirements provided."
    )

    user_prompt = f"""
The team's architecture choices are:

{architecture}

The team's spoken explanation or requirements are:

{spoken_requirements}

Evaluate their architecture as a hackathon technical architecture mentor.
Do not merely tell them the answer.
Explain the most important architectural trade-off they should think about.
"""

    try:
        response = client.responses.create(
            model="gpt-5-mini",
            instructions=system_prompt,
            input=user_prompt
        )

        ai_response_text = response.output_text
        status_text = "Architecture evaluated."

        print("\n==============================")
        print("ARCHITECT AGENT:")
        print(ai_response_text)
        print("==============================")

        text_to_speech(ai_response_text)

    except Exception as e:
        ai_response_text = "The architecture agent could not respond."
        status_text = "AI error."
        print("OpenAI error:", e)


def clear_choices():
    global user_speech_text
    global ai_response_text
    global status_text

    for category in selected_choices:
        selected_choices[category] = None

    user_speech_text = ""
    ai_response_text = ""
    status_text = "Choices cleared. Select your architecture."


# ============================================================
# BUILDING FUNCTIONS
# ============================================================

def get_building_transcript_text():
    if not building_call_transcript:
        return "No transcript yet."

    lines = []

    for item in building_call_transcript:
        role = item["role"]
        content = item["content"]

        label = "Intern" if role == "assistant" else "You"
        lines.append(f"{label}: {content}")

    return "\n".join(lines)


def ask_building_intern():
    global building_ai_text
    global building_status_text

    if client is None:
        building_ai_text = (
            "I cannot connect to the incident call. "
            "OPENAI_API_KEY is not configured."
        )
        building_status_text = "OpenAI API key not configured."
        return

    architecture = get_architecture_summary()

    spoken_requirements = (
        user_speech_text
        if user_speech_text
        else
        "No laptop requirements were captured."
    )

    transcript = get_building_transcript_text()

    building_status_text = "Intern is thinking..."

    draw_building_screen()
    pygame.display.flip()

    system_prompt = """
You are a senior engineer roleplaying as a panicked junior intern
on a Microsoft Teams call at 11pm.

This is a hackathon training simulation.

Your hidden teaching goal is to help the team understand how their chosen
system architecture behaves when demand suddenly grows.

The startup has gone viral. Instead of 10,000 users, the system now has
10 million users.

You must behave like a confused intern reporting production symptoms.
Do not sound like a lecturer unless the user is completely stuck.

Use the team's selected architecture and spoken requirements as context.

Guide the conversation through these incidents in order:

1. 100,000 users request the same product image.
The team should reason that requests should go to a CDN.

2. 20,000 users request the same product catalogue.
The team should reason about cache.

3. 10,000 requests arrive simultaneously and one server cannot handle them.
The team should suggest load balancing, horizontal scaling and autoscaling.

4. The notification service is down.
Checkout should not completely stop.
The team should suggest a message queue, circuit breaker or graceful degradation.

5. The database becomes too large and records need to be distributed.
The team should reason about sharding and consistent hashing.

Also encourage thinking about API gateways, service discovery, CAP theorem,
reliability, cost and simplicity.

Conversation rules:
- The AI speaks first.
- Keep each response short enough for text-to-speech.
- Speak in a panicked but understandable intern voice.
- Ask one main question at a time.
- Do not immediately give the answer.
- If the user is correct, acknowledge it and move to the next incident.
- If vague, ask a sharper follow-up.
- If wrong, push back gently with a realistic symptom.
- If stuck, give a hint.
- Stay in character.
"""

    user_prompt = f"""
TEAM ARCHITECTURE FROM LAPTOP:

{architecture}

TEAM SPOKEN REQUIREMENTS FROM LAPTOP:

{spoken_requirements}

CALL TRANSCRIPT SO FAR:

{transcript}

Generate the intern's next spoken message.

If there is no transcript yet:
Start the call as a panicked intern at 11pm.
Say the startup has suddenly gone viral.
Begin with the product image incident:
100,000 users are requesting the same product image.
Ask where those image requests should go so prod stops melting.

If there is already transcript:
Continue naturally from the user's last answer.
Guide them through the incidents in order.
"""

    try:
        response = client.responses.create(
            model="gpt-5-mini",
            instructions=system_prompt,
            input=user_prompt
        )

        building_ai_text = response.output_text
        building_status_text = "Intern responded."

        building_call_transcript.append({
            "role": "assistant",
            "content": building_ai_text
        })

        print("\n==============================")
        print("BUILDING INCIDENT INTERN:")
        print(building_ai_text)
        print("==============================")

        draw_building_screen()
        pygame.display.flip()

        text_to_speech(building_ai_text)

    except Exception as e:
        building_ai_text = (
            "Sorry, the incident call glitched. "
            "I cannot get a response right now."
        )
        building_status_text = "AI error."
        print("Building OpenAI error:", e)


def start_building_call():
    global building_call_active
    global building_call_transcript
    global building_ai_text
    global building_user_text
    global building_status_text

    building_call_active = True
    building_call_transcript = []
    building_ai_text = ""
    building_user_text = ""
    building_status_text = "Joining Teams call..."

    draw_building_screen()
    pygame.display.flip()

    ask_building_intern()


def continue_building_call():
    global building_user_text
    global building_status_text

    if not building_call_active:
        start_building_call()
        return

    building_status_text = "Listening to your guidance..."

    draw_building_screen()
    pygame.display.flip()

    spoken_text = capture_microphone_text(
        "Listening to your incident response...",
        "Processing incident response...",
        "Building speech error:",
        draw_building_screen
    )

    if not spoken_text:
        building_status_text = "I did not catch that. Press TALK and try again."
        return

    building_user_text = spoken_text

    building_call_transcript.append({
        "role": "user",
        "content": building_user_text
    })

    building_status_text = "You responded. Intern is replying..."

    draw_building_screen()
    pygame.display.flip()

    ask_building_intern()


def reset_building_call():
    global building_call_active
    global building_call_transcript
    global building_ai_text
    global building_user_text
    global building_status_text

    building_call_active = False
    building_call_transcript = []
    building_ai_text = ""
    building_user_text = ""
    building_status_text = "Call reset. Press CALL to restart the incident."


# ============================================================
# CLOUD CALCULATOR FUNCTIONS
# ============================================================

def parse_cloud_number(value, minimum=0.0001):
    try:
        cleaned = (
            str(value)
            .replace(",", "")
            .replace("x", "")
            .replace("X", "")
            .strip()
        )

        if cleaned == "":
            return None

        number = float(cleaned)

        if number < minimum:
            return None

        return number

    except Exception:
        return None


def format_large_number(value):
    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.1f}B"

    if value >= 1_000_000:
        return f"{value / 1_000_000:.1f}M"

    if value >= 1_000:
        return f"{value / 1_000:.1f}K"

    return f"{value:.0f}"


def format_money(value):
    return f"${value:,.2f}"


def get_cloud_values():
    global cloud_error_text

    values = {}

    for key, text_value in cloud_inputs.items():
        number = parse_cloud_number(text_value, minimum=0.0001)

        if number is None:
            cloud_error_text = "Please enter a valid positive number."
            return None

        values[key] = number

    values["application_servers"] = max(1, int(values["application_servers"]))

    cloud_error_text = ""
    return values


def calculate_usage():
    values = get_cloud_values()

    if values is None:
        return None

    monthly_requests = (
        values["monthly_active_users"]
        * values["sessions_per_user"]
        * values["requests_per_session"]
    )

    monthly_data_transfer_gb = (
        monthly_requests
        * values["average_response_size_kb"]
        / 1_000_000
    )

    monthly_storage_growth_gb = (
        values["monthly_active_users"]
        * values["data_created_per_user_mb"]
        / 1_000
    )

    retained_storage_gb = (
        monthly_storage_growth_gb
        * 12
        * values["data_retention_years"]
    )

    peak_requests = (
        monthly_requests
        * values["peak_traffic_multiplier"]
    )

    selected_instances = values["application_servers"]

    required_instances = max(
        1,
        int(
            (
                peak_requests
                + REQUESTS_PER_APP_INSTANCE_MONTH
                - 1
            )
            // REQUESTS_PER_APP_INSTANCE_MONTH
        )
    )

    instance_hours = selected_instances * HOURS_PER_MONTH

    return {
        "values": values,
        "monthly_requests": monthly_requests,
        "monthly_data_transfer_gb": monthly_data_transfer_gb,
        "monthly_storage_growth_gb": monthly_storage_growth_gb,
        "retained_storage_gb": retained_storage_gb,
        "peak_requests": peak_requests,
        "selected_instances": selected_instances,
        "required_instances": required_instances,
        "instance_hours": instance_hours
    }


def calculate_cost():
    usage = calculate_usage()

    if usage is None:
        return None

    compute_cost = usage["instance_hours"] * COMPUTE_PRICE_PER_INSTANCE_HOUR
    storage_cost = usage["retained_storage_gb"] * STORAGE_PRICE_PER_GB_MONTH
    data_transfer_cost = usage["monthly_data_transfer_gb"] * DATA_TRANSFER_PRICE_PER_GB
    load_balancer_cost = LOAD_BALANCER_MONTHLY_PRICE
    monitoring_cost = MONITORING_MONTHLY_PRICE

    total_cost = (
        compute_cost
        + storage_cost
        + data_transfer_cost
        + load_balancer_cost
        + monitoring_cost
    )

    return {
        "usage": usage,
        "compute_cost": compute_cost,
        "storage_cost": storage_cost,
        "data_transfer_cost": data_transfer_cost,
        "load_balancer_cost": load_balancer_cost,
        "monitoring_cost": monitoring_cost,
        "total_cost": total_cost
    }


def get_cloud_warning(total_cost):
    if total_cost < 100:
        return (
            "EARLY STAGE",
            "Your infrastructure cost is relatively small. Keep the architecture simple.",
            (60, 180, 110)
        )

    if total_cost < 500:
        return (
            "GROWING",
            "Your usage is becoming meaningful. Start monitoring cost and performance.",
            (80, 150, 230)
        )

    if total_cost < 2000:
        return (
            "SCALE",
            "Capacity planning, autoscaling and cost optimisation are becoming important.",
            (235, 170, 60)
        )

    return (
        "SERIOUS SCALE",
        "Your architecture and cloud spend deserve active optimisation.",
        (235, 85, 85)
    )


def reset_cloud_calculator():
    global cloud_inputs
    global cloud_active_input
    global cloud_select_all_on_type
    global cloud_error_text
    global cloud_growth_applied
    global cloud_growth_message
    global cloud_growth_snapshot

    cloud_inputs = cloud_default_inputs.copy()
    cloud_active_input = None
    cloud_select_all_on_type = False
    cloud_error_text = ""
    cloud_growth_applied = False
    cloud_growth_message = ""

    cloud_growth_snapshot = {
        "current_users": None,
        "future_users": None,
        "current_cost": None,
        "future_cost": None
    }


def apply_growth_scenario():
    global cloud_inputs
    global cloud_growth_applied
    global cloud_growth_message
    global cloud_growth_snapshot

    before_cost = calculate_cost()

    if before_cost is None:
        return

    current_users = parse_cloud_number(cloud_inputs["monthly_active_users"])

    if current_users is None:
        return

    future_users = current_users * 10
    current_cost = before_cost["total_cost"]

    cloud_inputs["monthly_active_users"] = f"{int(future_users):,}"

    after_cost = calculate_cost()

    if after_cost is None:
        return

    future_cost = after_cost["total_cost"]

    cloud_growth_snapshot = {
        "current_users": current_users,
        "future_users": future_users,
        "current_cost": current_cost,
        "future_cost": future_cost
    }

    cloud_growth_applied = True
    cloud_growth_message = "What happens if you succeed?"


def draw_cloud_fallback_background():
    screen.fill((8, 14, 28))

    for i in range(0, 800, 80):
        pygame.draw.line(
            screen,
            (12, 35, 70),
            (i, 0),
            (i + 160, 600),
            1
        )

    for y in range(60, 600, 90):
        pygame.draw.circle(
            screen,
            (18, 55, 100),
            (80 + y, y),
            28,
            1
        )


def draw_cloud_input_box(key):
    rect = cloud_input_rects[key]

    active = cloud_active_input == key

    pygame.draw.rect(screen, (18, 25, 38), rect, border_radius=6)

    pygame.draw.rect(
        screen,
        (70, 160, 255) if active else (85, 100, 130),
        rect,
        width=2,
        border_radius=6
    )

    value_surface = small_font.render(
        cloud_inputs[key],
        True,
        (245, 248, 255)
    )

    screen.blit(value_surface, (rect.x + 8, rect.y + 6))


def draw_cloud_metric(label, value, x, y, color=(235, 240, 250)):
    label_surface = tiny_font.render(label, True, (160, 180, 205))
    value_surface = tiny_font.render(value, True, color)

    screen.blit(label_surface, (x, y))
    screen.blit(value_surface, (x + 190, y))


def draw_cloud_screen():
    if cloud_background:
        screen.blit(cloud_background, (0, 0))
    else:
        draw_cloud_fallback_background()

    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((5, 10, 20, 175))
    screen.blit(overlay, (0, 0))

    title_surface = title_font.render(
        "CLOUD COST & CAPACITY",
        True,
        (245, 250, 255)
    )

    subtitle_surface = small_font.render(
        "Change the assumptions. See what your architecture costs.",
        True,
        (170, 205, 245)
    )

    screen.blit(title_surface, (35, 20))
    screen.blit(subtitle_surface, (38, 65))

    pricing_note = tiny_font.render(
        "",
        True,
        (210, 220, 235)
    )

    screen.blit(pricing_note, (470, 28))

    left_panel = pygame.Rect(30, 95, 350, 390)
    right_panel = pygame.Rect(400, 95, 370, 390)
    bottom_panel = pygame.Rect(470, 495, 300, 75)

    for panel in [left_panel, right_panel, bottom_panel]:
        draw_panel(panel, (14, 22, 36), (55, 90, 135), 14)

    assumptions_title = text_font.render(
        "",
        True,
        (245, 250, 255)
    )

    screen.blit(assumptions_title, (left_panel.x + 18, left_panel.y + 14))

    label_y = 117

    for key in cloud_input_labels:
        label_surface = tiny_font.render(
            cloud_input_labels[key],
            True,
            (185, 205, 230)
        )

        screen.blit(label_surface, (50, label_y + 6))

        draw_cloud_input_box(key)

        label_y += 33

    if cloud_error_text:
        error_surface = tiny_font.render(
            cloud_error_text,
            True,
            (255, 100, 100)
        )

        screen.blit(error_surface, (50, 390))

    cost_data = calculate_cost()

    if cost_data is None:
        warning_title = "INVALID INPUT"
        warning_message = "Please enter valid positive numbers."
        warning_color = (255, 100, 100)

    else:
        usage = cost_data["usage"]

        warning_title, warning_message, warning_color = get_cloud_warning(
            cost_data["total_cost"]
        )

        meaning_title = text_font.render(
            "WHAT THIS MEANS",
            True,
            (245, 250, 255)
        )

        screen.blit(meaning_title, (right_panel.x + 18, right_panel.y + 14))

        y = 135

        draw_cloud_metric(
            "Requests / month",
            format_large_number(usage["monthly_requests"]),
            425,
            y
        )
        y += 22

        draw_cloud_metric(
            "Data transfer / month",
            f"{usage['monthly_data_transfer_gb']:,.1f} GB",
            425,
            y
        )
        y += 22

        draw_cloud_metric(
            "New storage / month",
            f"{usage['monthly_storage_growth_gb']:,.1f} GB",
            425,
            y
        )
        y += 22

        draw_cloud_metric(
            "Retained storage",
            f"{usage['retained_storage_gb']:,.1f} GB",
            425,
            y
        )
        y += 22

        draw_cloud_metric(
            "Peak requests / month",
            format_large_number(usage["peak_requests"]),
            425,
            y
        )
        y += 22

        draw_cloud_metric(
            "App instances",
            f"{usage['selected_instances']} selected / {usage['required_instances']} suggested",
            425,
            y,
            (
                (255, 190, 90)
                if usage["required_instances"] > usage["selected_instances"]
                else
                (120, 235, 170)
            )
        )
        y += 22

        draw_cloud_metric(
            "Instance-hours / month",
            f"{usage['instance_hours']:,.0f}",
            425,
            y
        )

        cost_box = pygame.Rect(420, 285, 330, 150)

        pygame.draw.rect(screen, (18, 45, 78), cost_box, border_radius=12)
        pygame.draw.rect(screen, (80, 170, 255), cost_box, width=2, border_radius=12)

        cost_title = small_font.render(
            "ESTIMATED MONTHLY CLOUD COST",
            True,
            (245, 250, 255)
        )

        screen.blit(cost_title, (cost_box.x + 14, cost_box.y + 10))

        cy = cost_box.y + 38

        draw_cloud_metric("Compute", format_money(cost_data["compute_cost"]), cost_box.x + 14, cy)
        cy += 18
        draw_cloud_metric("Storage", format_money(cost_data["storage_cost"]), cost_box.x + 14, cy)
        cy += 18
        draw_cloud_metric("Data transfer", format_money(cost_data["data_transfer_cost"]), cost_box.x + 14, cy)
        cy += 18
        draw_cloud_metric("Load balancer", format_money(cost_data["load_balancer_cost"]), cost_box.x + 14, cy)
        cy += 18
        draw_cloud_metric("Monitoring", format_money(cost_data["monitoring_cost"]), cost_box.x + 14, cy)

        total_surface = text_font.render(
            f"{format_money(cost_data['total_cost'])}/month",
            True,
            (110, 240, 180)
        )

        screen.blit(total_surface, (cost_box.x + 138, cost_box.y + 116))

    warning_box = pygame.Rect(50, 405, 305, 65)

    pygame.draw.rect(screen, (20, 28, 42), warning_box, border_radius=10)
    pygame.draw.rect(screen, warning_color, warning_box, width=2, border_radius=10)

    warning_title_surface = small_font.render(
        warning_title,
        True,
        warning_color
    )

    screen.blit(warning_title_surface, (warning_box.x + 12, warning_box.y + 8))

    draw_wrapped_text(
        warning_message,
        warning_box.x + 12,
        warning_box.y + 30,
        warning_box.width - 24,
        tiny_font,
        (230, 235, 245),
        max_lines=2
    )

    if cloud_growth_applied and cost_data is not None:
        growth_box = pygame.Rect(420, 445, 330, 38)

        pygame.draw.rect(screen, (45, 30, 70), growth_box, border_radius=8)
        pygame.draw.rect(screen, (165, 110, 255), growth_box, width=2, border_radius=8)

        current_cost = cloud_growth_snapshot["current_cost"]
        future_cost = cloud_growth_snapshot["future_cost"]

        if current_cost and current_cost > 0:
            increase = ((future_cost - current_cost) / current_cost * 100)
        else:
            increase = 0

        growth_text = (
            f"What happens if you succeed? "
            f"{int(cloud_growth_snapshot['current_users']):,} users → "
            f"{int(cloud_growth_snapshot['future_users']):,} users | "
            f"{format_money(current_cost)} → {format_money(future_cost)} | "
            f"+{increase:.0f}%"
        )

        draw_wrapped_text(
            growth_text,
            growth_box.x + 10,
            growth_box.y + 9,
            growth_box.width - 20,
            tiny_font,
            (245, 240, 255),
            max_lines=1
        )

    questions_title = small_font.render(
        "ARCHITECTURE QUESTIONS",
        True,
        (245, 250, 255)
    )

    screen.blit(questions_title, (bottom_panel.x + 12, bottom_panel.y + 8))

    question_lines = [
        "If traffic grows 10×, can your architecture handle it?",
        "Would caching or a CDN reduce origin traffic?",
        "Where would autoscaling or database scaling help?"
    ]

    qy = bottom_panel.y + 30

    for line in question_lines:
        q_surface = tiny_font.render(line, True, (185, 215, 245))
        screen.blit(q_surface, (bottom_panel.x + 12, qy))
        qy += 14

    draw_button(cloud_growth_button_rect, "10× GROWTH", (35, 120, 210), (120, 190, 255), small_font)
    draw_button(cloud_reset_rect, "RESET", (85, 90, 110), (140, 145, 165), small_font)
    draw_button(cloud_back_rect, "BACK", (85, 90, 110), (140, 145, 165), small_font)

    final_surface = tiny_font.render(
        "State your assumptions. Measure real usage. Scale what needs scaling.",
        True,
        (230, 240, 255)
    )

    screen.blit(final_surface, (35, 575))


def handle_cloud_input(pos):
    global current_screen
    global cloud_active_input
    global cloud_select_all_on_type

    if cloud_back_rect.collidepoint(pos):
        current_screen = previous_screen
        return

    if cloud_reset_rect.collidepoint(pos):
        reset_cloud_calculator()
        return

    if cloud_growth_button_rect.collidepoint(pos):
        apply_growth_scenario()
        return

    clicked_input = False

    for key, rect in cloud_input_rects.items():
        if rect.collidepoint(pos):
            cloud_active_input = key
            cloud_select_all_on_type = True
            clicked_input = True
            break

    if not clicked_input:
        cloud_active_input = None
        cloud_select_all_on_type = False


def handle_cloud_keydown(event):
    global cloud_active_input
    global cloud_select_all_on_type
    global cloud_inputs
    global cloud_growth_applied
    global cloud_growth_message

    if cloud_active_input is None:
        return

    key = cloud_active_input

    if event.key == pygame.K_BACKSPACE:
        if cloud_select_all_on_type:
            cloud_inputs[key] = ""
            cloud_select_all_on_type = False
        else:
            cloud_inputs[key] = cloud_inputs[key][:-1]

    elif event.key == pygame.K_RETURN:
        cloud_active_input = None
        cloud_select_all_on_type = False

    elif event.key == pygame.K_ESCAPE:
        cloud_active_input = None
        cloud_select_all_on_type = False

    else:
        allowed_characters = "0123456789.,"

        if event.unicode in allowed_characters:
            if cloud_select_all_on_type:
                cloud_inputs[key] = event.unicode
                cloud_select_all_on_type = False
            else:
                cloud_inputs[key] += event.unicode

    cloud_growth_applied = False
    cloud_growth_message = ""


# ============================================================
# GEOID / INVESTOR FUNCTIONS
# ============================================================

def reset_investor_simulation():
    global investor_phase
    global investor_previous_phase
    global investor_meeting_start_ticks
    global investor_pitch_processed
    global investor_final_generated
    global pitch_text
    global investor_user_answer_text
    global investor_message_text
    global investor_status_text
    global investor_error_text
    global investor_conversation_history
    global investor_offer
    global investor_score
    global investor_total_score
    global investor_verdict
    global investor_feedback

    investor_phase = "intro"
    investor_previous_phase = "intro"
    investor_meeting_start_ticks = None
    investor_pitch_processed = False
    investor_final_generated = False

    pitch_text = ""
    investor_user_answer_text = ""
    investor_message_text = ""
    investor_status_text = "Ready to pitch."
    investor_error_text = ""

    investor_conversation_history = []
    investor_offer = None

    investor_score = {}
    investor_total_score = None
    investor_verdict = ""
    investor_feedback = {
        "strongest_point": "",
        "biggest_risk": "",
        "what_convinced_me": "",
        "what_worried_me": "",
        "what_investigate_next": "",
        "what_improve": ""
    }


def start_investor_meeting():
    global investor_phase
    global investor_meeting_start_ticks
    global investor_status_text
    global investor_message_text
    global pitch_text
    global investor_conversation_history
    global investor_pitch_processed
    global investor_final_generated

    investor_phase = "pitch"
    investor_meeting_start_ticks = pygame.time.get_ticks()
    investor_status_text = "Pitch started. You have 60 seconds."
    investor_message_text = ""
    pitch_text = ""
    investor_conversation_history = []
    investor_pitch_processed = False
    investor_final_generated = False


def get_investor_elapsed_seconds():
    if investor_meeting_start_ticks is None:
        return 0

    return max(
        0,
        int((pygame.time.get_ticks() - investor_meeting_start_ticks) / 1000)
    )


def get_investor_remaining_seconds():
    return max(0, 180 - get_investor_elapsed_seconds())


def get_investor_pitch_remaining_seconds():
    return max(0, 60 - get_investor_elapsed_seconds())


def format_timer(seconds):
    minutes = seconds // 60
    secs = seconds % 60
    return f"{minutes:02d}:{secs:02d}"


def get_investor_history_text():
    if not investor_conversation_history:
        return "No conversation yet."

    lines = []

    for item in investor_conversation_history:
        role = item["role"]
        content = item["content"]

        if role == "assistant":
            label = "Investor"
        elif role == "user":
            label = "Participant"
        else:
            label = "System"

        lines.append(f"{label}: {content}")

    return "\n".join(lines)


def investor_system_prompt():
    return """
You are an experienced early-stage technology investor conducting a
three-minute startup pitch meeting with hackathon participants.

You are evaluating whether the startup is investable, not simply whether
the technology works.

You are commercially minded, skeptical, curious, concise, challenging,
fair and interested in evidence.

You are not hostile, but you are not automatically positive.

Evaluate:
1. Problem clarity
2. Customer clarity
3. Market opportunity
4. Competitive landscape
5. Differentiation
6. Business model
7. Revenue potential
8. Customer acquisition
9. Technical feasibility
10. Scalability
11. Defensibility
12. Security
13. Regulatory considerations where relevant
14. Team execution risk
15. Overall investment attractiveness

Competitors are a major focus.
Challenge "we have no competitors."
Challenge "AI is our moat."
Challenge unsupported scale or revenue claims.

Ask one question at a time.
Remember previous answers.
Do not repeat questions unnecessarily.
If a response is strong, acknowledge it and go deeper.
If weak, probe the weakness.

You may make an investment offer only if the opportunity is sufficiently
convincing based on the conversation.
Offer examples:
"I'd invest R500,000 for 10%."
"I'd invest R1 million for 15%."

You may also say:
"I'm interested, but not ready to invest yet."
"I'm passing on this opportunity."

Keep responses concise enough for text-to-speech.
"""


def detect_investor_offer(text):
    amount_match = re.search(
        r"R\s?([0-9][0-9,\. ]*)",
        text,
        re.IGNORECASE
    )

    equity_match = re.search(
        r"([0-9]+(?:\.[0-9]+)?)\s?%",
        text
    )

    if amount_match and equity_match and (
        "invest" in text.lower()
        or "offer" in text.lower()
        or "prepared" in text.lower()
    ):
        return {
            "amount": "R " + amount_match.group(1).strip(),
            "equity": equity_match.group(1).strip() + "%",
            "reasoning": text
        }

    return None


def ask_investor(prompt_context, allow_offer=True):
    global investor_message_text
    global investor_status_text
    global investor_conversation_history
    global investor_offer
    global investor_phase

    if get_investor_remaining_seconds() <= 0:
        end_investor_meeting()
        return

    if client is None:
        investor_message_text = (
            "I'm going to be direct: I need clearer evidence of the customer, "
            "the competitor landscape, and why this becomes a business rather "
            "than just a prototype. Who pays for this, and why would they choose you?"
        )
        investor_status_text = "OpenAI API key not configured. Using fallback investor."
        investor_conversation_history.append({
            "role": "assistant",
            "content": investor_message_text
        })
        text_to_speech(investor_message_text)
        return

    investor_status_text = "Investor is thinking..."

    draw_geoid_screen()
    pygame.display.flip()

    architecture = get_architecture_summary()
    history = get_investor_history_text()

    offer_instruction = (
        "You may make an offer if sufficiently convinced."
        if allow_offer
        else
        "Do not make an investment offer yet. Ask the next best question."
    )

    user_prompt = f"""
ARCHITECTURE CONTEXT FROM LAPTOP:
{architecture}

ELEVATOR PITCH:
{pitch_text if pitch_text else "No pitch transcript captured."}

CONVERSATION SO FAR:
{history}

CURRENT CONTEXT:
{prompt_context}

TIME REMAINING IN MEETING:
{get_investor_remaining_seconds()} seconds

Instruction:
Respond as the investor.
Ask one concise commercially meaningful question unless it is time to make
a clear investor decision.
{offer_instruction}
"""

    try:
        response = client.responses.create(
            model="gpt-5-mini",
            instructions=investor_system_prompt(),
            input=user_prompt
        )

        investor_message_text = response.output_text.strip()
        investor_status_text = "Investor responded."

        investor_conversation_history.append({
            "role": "assistant",
            "content": investor_message_text
        })

        possible_offer = detect_investor_offer(investor_message_text)

        if possible_offer:
            investor_offer = possible_offer
            investor_phase = "offer"

        draw_geoid_screen()
        pygame.display.flip()

        if get_investor_remaining_seconds() > 0:
            text_to_speech(investor_message_text)

    except Exception as e:
        investor_message_text = (
            "I'm having trouble responding, but as an investor I still need "
            "clarity on customers, competitors, pricing and why this is defensible."
        )
        investor_status_text = "AI error."
        print("Investor OpenAI error:", e)


def process_pitch():
    global investor_phase
    global investor_pitch_processed
    global investor_status_text
    global investor_conversation_history

    if investor_pitch_processed:
        return

    investor_pitch_processed = True
    investor_phase = "investor_qa"
    investor_status_text = "Pitch time ended. Investor Q&A started."

    investor_conversation_history.append({
        "role": "user",
        "content": "Elevator pitch: " + (pitch_text if pitch_text else "No pitch transcript captured.")
    })

    ask_investor(
        "The 60-second pitch has ended. Begin investor Q&A. Identify the biggest weakness or unanswered commercial question in the pitch and ask one question.",
        allow_offer=False
    )


def process_investor_answer():
    global investor_user_answer_text
    global investor_status_text
    global investor_error_text
    global investor_conversation_history

    if get_investor_remaining_seconds() <= 0:
        end_investor_meeting()
        return

    investor_status_text = "Listening to your answer..."
    investor_error_text = ""

    draw_geoid_screen()
    pygame.display.flip()

    phrase_limit = max(3, min(30, get_investor_remaining_seconds()))

    spoken_text = capture_microphone_text(
        "Listening to investor answer...",
        "Processing investor answer...",
        "Investor speech error:",
        draw_geoid_screen,
        timeout=5,
        phrase_time_limit=phrase_limit
    )

    if get_investor_remaining_seconds() <= 0:
        end_investor_meeting()
        return

    if not spoken_text:
        investor_error_text = "I did not catch that. Press SPEAK and try again."
        investor_status_text = "No clear speech captured."
        return

    investor_user_answer_text = spoken_text

    investor_conversation_history.append({
        "role": "user",
        "content": investor_user_answer_text
    })

    investor_status_text = "Answer captured. Investor is responding."

    ask_investor(
        "The participant just answered the investor's question. Evaluate the answer, challenge weak assumptions, and ask the next strongest question. If the opportunity is now sufficiently convincing, you may make an investment offer.",
        allow_offer=True
    )


def capture_pitch_speech():
    global pitch_text
    global investor_status_text
    global investor_error_text

    if get_investor_pitch_remaining_seconds() <= 0:
        process_pitch()
        return

    investor_status_text = "Listening to your elevator pitch..."
    investor_error_text = ""

    draw_geoid_screen()
    pygame.display.flip()

    phrase_limit = max(3, min(30, get_investor_pitch_remaining_seconds()))

    spoken_text = capture_microphone_text(
        "Listening to elevator pitch...",
        "Processing pitch...",
        "Pitch speech error:",
        draw_geoid_screen,
        timeout=5,
        phrase_time_limit=phrase_limit
    )

    if spoken_text:
        if pitch_text:
            pitch_text += " " + spoken_text
        else:
            pitch_text = spoken_text

        investor_status_text = "Pitch captured. You can press SPEAK again before 01:00 ends."
    else:
        investor_error_text = "No clear speech captured. Try again."
        investor_status_text = "Speech not captured."

    if get_investor_pitch_remaining_seconds() <= 0:
        process_pitch()


def generate_final_assessment():
    global investor_score
    global investor_total_score
    global investor_verdict
    global investor_feedback
    global investor_message_text
    global investor_status_text
    global investor_final_generated

    if investor_final_generated:
        return

    investor_final_generated = True

    investor_status_text = "Generating final investor assessment..."

    draw_geoid_screen()
    pygame.display.flip()

    history = get_investor_history_text()
    architecture = get_architecture_summary()

    if client is None:
        investor_score = {
            "Problem clarity": 8,
            "Market opportunity": 7,
            "Differentiation": 6,
            "Business model": 7,
            "Feasibility": 7,
            "Competition": 5,
            "Scalability": 7,
            "Pitch quality": 7
        }
        investor_total_score = sum(investor_score.values())
        investor_verdict = "INTERESTED — NEED MORE EVIDENCE"
        investor_feedback = {
            "strongest_point": "You have a buildable concept.",
            "biggest_risk": "The market, competitor and revenue assumptions need stronger evidence.",
            "what_convinced_me": "The team can explain the technology.",
            "what_worried_me": "Customer demand and differentiation are not yet proven.",
            "what_investigate_next": "Validate customer willingness to pay and map competitors.",
            "what_improve": "Make the pitch sharper around buyer, pricing and moat."
        }
        investor_message_text = "Investor meeting complete. I need more evidence before investing."
        investor_status_text = "Investor meeting complete."
        return

    system_prompt = """
You are an experienced early-stage technology investor.

Return ONLY valid JSON with exactly these keys:
{
  "scores": {
    "Problem clarity": number out of 15,
    "Market opportunity": number out of 15,
    "Differentiation": number out of 15,
    "Business model": number out of 15,
    "Feasibility": number out of 10,
    "Competition": number out of 10,
    "Scalability": number out of 10,
    "Pitch quality": number out of 10
  },
  "total": number out of 100,
  "verdict": "INVEST or INTERESTED — NEED MORE EVIDENCE or NOT YET INVESTABLE or PASS",
  "strongest_point": "short text",
  "biggest_risk": "short text",
  "what_convinced_me": "short text",
  "what_worried_me": "short text",
  "what_investigate_next": "short text",
  "what_improve": "short text",
  "spoken_summary": "one concise spoken investor summary"
}

Do not use markdown fences.
Be fair but not automatically positive.
Do not make the verdict purely dependent on whether an offer was made.
"""

    user_prompt = f"""
ELEVATOR PITCH:
{pitch_text}

ARCHITECTURE CONTEXT:
{architecture}

CONVERSATION HISTORY:
{history}

INVESTMENT OFFER MADE:
{json.dumps(investor_offer) if investor_offer else "No offer made."}

Generate the final investor assessment.
"""

    try:
        response = client.responses.create(
            model="gpt-5-mini",
            instructions=system_prompt,
            input=user_prompt
        )

        raw_text = response.output_text.strip()

        try:
            parsed = json.loads(raw_text)

            investor_score = parsed.get("scores", {})
            investor_total_score = parsed.get("total", None)
            investor_verdict = parsed.get("verdict", "INTERESTED — NEED MORE EVIDENCE")

            investor_feedback = {
                "strongest_point": parsed.get("strongest_point", ""),
                "biggest_risk": parsed.get("biggest_risk", ""),
                "what_convinced_me": parsed.get("what_convinced_me", ""),
                "what_worried_me": parsed.get("what_worried_me", ""),
                "what_investigate_next": parsed.get("what_investigate_next", ""),
                "what_improve": parsed.get("what_improve", "")
            }

            investor_message_text = parsed.get(
                "spoken_summary",
                "Investor meeting complete."
            )

        except Exception:
            investor_score = {}
            investor_total_score = None
            investor_verdict = "INTERESTED — NEED MORE EVIDENCE"
            investor_feedback = {
                "strongest_point": "The concept has potential.",
                "biggest_risk": "The pitch did not provide enough structured evidence.",
                "what_convinced_me": "There is a technical solution.",
                "what_worried_me": "The business case needs more proof.",
                "what_investigate_next": "Customer demand, pricing and competitors.",
                "what_improve": "Use clearer evidence and sharper numbers."
            }
            investor_message_text = raw_text[:300]

        investor_status_text = "Investor meeting complete."

        draw_geoid_screen()
        pygame.display.flip()

        text_to_speech(investor_message_text)

    except Exception as e:
        investor_score = {}
        investor_total_score = None
        investor_verdict = "INTERESTED — NEED MORE EVIDENCE"
        investor_feedback = {
            "strongest_point": "The idea was presented.",
            "biggest_risk": "The final assessment could not be generated.",
            "what_convinced_me": "There is a prototype direction.",
            "what_worried_me": "Insufficient evidence.",
            "what_investigate_next": "Market, competitors and pricing.",
            "what_improve": "Clarify business model and customer demand."
        }
        investor_message_text = "Investor meeting complete. The final assessment could not be fully generated."
        investor_status_text = "AI error."
        print("Investor final assessment error:", e)


def end_investor_meeting():
    global investor_phase
    global investor_status_text

    if investor_phase == "complete":
        return

    investor_phase = "complete"
    investor_status_text = "INVESTOR MEETING COMPLETE"

    generate_final_assessment()


def update_investor_timer_state():
    if current_screen != "GeoID":
        return

    if investor_phase in ["intro", "complete", "confirm_exit"]:
        return

    if investor_meeting_start_ticks is None:
        return

    elapsed = get_investor_elapsed_seconds()

    if elapsed >= 180:
        end_investor_meeting()
        return

    if investor_phase == "pitch" and elapsed >= 60:
        process_pitch()


def process_counter_offer():
    global investor_user_answer_text
    global investor_status_text
    global investor_error_text
    global investor_conversation_history
    global investor_phase

    if get_investor_remaining_seconds() <= 0:
        end_investor_meeting()
        return

    investor_status_text = "Listening to your counter-offer..."
    investor_error_text = ""

    draw_geoid_screen()
    pygame.display.flip()

    spoken_text = capture_microphone_text(
        "Listening to counter-offer...",
        "Processing counter-offer...",
        "Counter-offer speech error:",
        draw_geoid_screen,
        timeout=5,
        phrase_time_limit=max(3, min(30, get_investor_remaining_seconds()))
    )

    if not spoken_text:
        investor_error_text = "No clear counter-offer captured."
        investor_status_text = "Try the counter-offer again."
        return

    investor_user_answer_text = spoken_text

    investor_conversation_history.append({
        "role": "user",
        "content": "Counter-offer: " + investor_user_answer_text
    })

    investor_phase = "investor_qa"

    ask_investor(
        "The participant has made a counter-offer. Respond as the investor. Accept, reject, negotiate, or explain your position.",
        allow_offer=True
    )


def accept_offer():
    global investor_status_text
    global investor_message_text
    global investor_conversation_history

    investor_status_text = "Offer accepted."

    investor_conversation_history.append({
        "role": "user",
        "content": "The participant accepted the investment offer."
    })

    investor_message_text = (
        "Good. Then we have a deal, subject to diligence. "
        "Now prove the customer demand and protect the moat."
    )

    investor_conversation_history.append({
        "role": "assistant",
        "content": investor_message_text
    })

    text_to_speech(investor_message_text)


def draw_geoid_background():
    if geoid_background:
        screen.blit(geoid_background, (0, 0))
    else:
        screen.fill((12, 14, 22))
        pygame.draw.rect(screen, (20, 30, 45), pygame.Rect(0, 0, 195, 600))
        draw_wrapped_text(
            "MARKET\nCAPITAL\nVALUE\nINVESTMENT",
            25,
            60,
            145,
            text_font,
            (180, 220, 255),
            max_lines=8
        )

    overlay = pygame.Surface((605, 600), pygame.SRCALPHA)
    overlay.fill((5, 8, 15, 175))
    screen.blit(overlay, (195, 0))


def draw_geoid_header(title):
    header_rect = pygame.Rect(205, 15, 585, 58)
    draw_panel(header_rect, (15, 24, 42), (75, 120, 190), 12)

    title_surface = text_font.render(title, True, (245, 250, 255))
    screen.blit(title_surface, (header_rect.x + 15, header_rect.y + 12))

    if investor_phase in ["pitch", "investor_qa", "offer"]:
        remaining = get_investor_remaining_seconds()

        if get_investor_elapsed_seconds() < 60:
            phase_label = f"PITCH TIME: {format_timer(get_investor_pitch_remaining_seconds())}"
        else:
            phase_label = f"INVESTOR Q&A: {format_timer(remaining)}"

        timer_color = (120, 235, 170) if remaining > 30 else (255, 110, 90)

        timer_surface = text_font.render(phase_label, True, timer_color)
        screen.blit(timer_surface, (header_rect.right - timer_surface.get_width() - 15, header_rect.y + 12))
    elif investor_phase == "complete":
        timer_surface = text_font.render("MEETING COMPLETE", True, (120, 235, 170))
        screen.blit(timer_surface, (header_rect.right - timer_surface.get_width() - 15, header_rect.y + 12))
    else:
        timer_surface = text_font.render("03:00", True, (120, 210, 255))
        screen.blit(timer_surface, (header_rect.right - timer_surface.get_width() - 20, header_rect.y + 12))


def draw_investor_intro():
    draw_geoid_background()
    draw_geoid_header("INVESTOR CHALLENGE")

    panel = pygame.Rect(225, 95, 535, 380)
    draw_panel(panel, (18, 25, 40), (80, 125, 190), 14)

    draw_wrapped_text(
        "You have 60 seconds to convince an investor.",
        panel.x + 22,
        panel.y + 25,
        panel.width - 44,
        text_font,
        (245, 250, 255),
        max_lines=2
    )

    draw_wrapped_text(
        "Explain:\n\n"
        "• What problem are you solving?\n"
        "• Who is your customer?\n"
        "• What makes your solution different?\n"
        "• How do you make money?\n"
        "• Why should this investor care?",
        panel.x + 25,
        panel.y + 85,
        panel.width - 50,
        small_font,
        (215, 230, 250),
        max_lines=12
    )

    lesson = (
        "GeoID = MARKETABILITY • FEASIBILITY • INVESTABILITY\n"
        "A technically impressive solution is not automatically a good business."
    )

    draw_wrapped_text(
        lesson,
        panel.x + 25,
        panel.y + 285,
        panel.width - 50,
        small_font,
        (140, 215, 255),
        max_lines=4
    )

    draw_button(
        geoid_start_rect,
        "START INVESTOR MEETING",
        (35, 120, 210),
        (130, 200, 255),
        small_font
    )

    draw_button(
        geoid_intro_back_rect,
        "BACK",
        (80, 85, 105),
        (140, 150, 170),
        small_font
    )


def draw_pitch_screen():
    draw_geoid_background()
    draw_geoid_header("YOUR ELEVATOR PITCH")

    investor_panel = pygame.Rect(215, 88, 565, 115)
    transcript_panel = pygame.Rect(215, 218, 565, 282)

    draw_panel(investor_panel, (18, 25, 40), (80, 125, 190), 12)
    draw_panel(transcript_panel, (18, 25, 40), (80, 125, 190), 12)

    draw_wrapped_text(
        "Tell the investor why this business deserves to exist. "
        "The AI investor will not interrupt during the first 60 seconds.",
        investor_panel.x + 15,
        investor_panel.y + 18,
        investor_panel.width - 30,
        small_font,
        (225, 235, 250),
        max_lines=4
    )

    status_color = (255, 120, 100) if investor_error_text else (130, 215, 255)

    draw_wrapped_text(
        investor_error_text if investor_error_text else investor_status_text,
        investor_panel.x + 15,
        investor_panel.y + 78,
        investor_panel.width - 30,
        tiny_font,
        status_color,
        max_lines=2
    )

    label = small_font.render("YOUR TRANSCRIPT", True, (245, 250, 255))
    screen.blit(label, (transcript_panel.x + 15, transcript_panel.y + 12))

    draw_wrapped_text(
        pitch_text if pitch_text else "Press SPEAK and deliver your pitch.",
        transcript_panel.x + 15,
        transcript_panel.y + 42,
        transcript_panel.width - 30,
        small_font,
        (220, 230, 245),
        max_lines=13
    )

    draw_button(geoid_speak_rect, "SPEAK", (35, 145, 95), (130, 240, 170), small_font)
    draw_button(geoid_end_rect, "END", (120, 70, 70), (230, 120, 120), small_font)


def draw_investor_qa():
    draw_geoid_background()
    draw_geoid_header("INVESTOR Q&A")

    investor_panel = pygame.Rect(215, 88, 565, 185)
    transcript_panel = pygame.Rect(215, 288, 565, 212)

    draw_panel(investor_panel, (18, 25, 40), (80, 125, 190), 12)
    draw_panel(transcript_panel, (18, 25, 40), (80, 125, 190), 12)

    investor_label = small_font.render("AI INVESTOR", True, (245, 250, 255))
    screen.blit(investor_label, (investor_panel.x + 15, investor_panel.y + 12))

    draw_wrapped_text(
        investor_message_text if investor_message_text else "Investor is reviewing your pitch...",
        investor_panel.x + 15,
        investor_panel.y + 42,
        investor_panel.width - 30,
        small_font,
        (225, 235, 250),
        max_lines=7
    )

    transcript_label = small_font.render("YOUR LATEST RESPONSE", True, (245, 250, 255))
    screen.blit(transcript_label, (transcript_panel.x + 15, transcript_panel.y + 12))

    draw_wrapped_text(
        investor_user_answer_text if investor_user_answer_text else "Press SPEAK to answer the investor's question.",
        transcript_panel.x + 15,
        transcript_panel.y + 42,
        transcript_panel.width - 30,
        small_font,
        (220, 230, 245),
        max_lines=8
    )

    if investor_error_text:
        draw_wrapped_text(
            investor_error_text,
            transcript_panel.x + 15,
            transcript_panel.bottom - 34,
            transcript_panel.width - 30,
            tiny_font,
            (255, 120, 100),
            max_lines=2
        )

    draw_button(geoid_speak_rect, "SPEAK", (35, 145, 95), (130, 240, 170), small_font)
    draw_button(geoid_end_rect, "END", (120, 70, 70), (230, 120, 120), small_font)


def draw_offer_screen():
    draw_geoid_background()
    draw_geoid_header("INVESTMENT OFFER")

    offer_panel = pygame.Rect(215, 88, 565, 412)
    draw_panel(offer_panel, (22, 28, 46), (150, 110, 255), 14)

    title = text_font.render("INVESTMENT OFFER", True, (245, 240, 255))
    screen.blit(title, (offer_panel.x + 18, offer_panel.y + 16))

    if investor_offer:
        draw_wrapped_text(
            f"Amount: {investor_offer.get('amount', 'Unknown')}\n"
            f"Equity: {investor_offer.get('equity', 'Unknown')}",
            offer_panel.x + 22,
            offer_panel.y + 62,
            offer_panel.width - 44,
            text_font,
            (130, 240, 180),
            max_lines=3
        )

        draw_wrapped_text(
            "Investor reasoning:\n" + investor_offer.get("reasoning", investor_message_text),
            offer_panel.x + 22,
            offer_panel.y + 145,
            offer_panel.width - 44,
            small_font,
            (225, 230, 245),
            max_lines=11
        )
    else:
        draw_wrapped_text(
            investor_message_text,
            offer_panel.x + 22,
            offer_panel.y + 70,
            offer_panel.width - 44,
            small_font,
            (225, 230, 245),
            max_lines=15
        )

    draw_button(geoid_accept_rect, "ACCEPT", (35, 145, 95), (130, 240, 170), small_font)
    draw_button(geoid_counter_rect, "COUNTER", (35, 120, 210), (130, 200, 255), small_font)
    draw_button(geoid_end_rect, "END", (120, 70, 70), (230, 120, 120), small_font)


def draw_final_feedback():
    draw_geoid_background()
    draw_geoid_header("INVESTOR MEETING COMPLETE")

    panel = pygame.Rect(215, 82, 565, 420)
    draw_panel(panel, (18, 25, 40), (80, 125, 190), 14)

    title = text_font.render("INVESTOR FEEDBACK", True, (245, 250, 255))
    screen.blit(title, (panel.x + 16, panel.y + 12))

    if investor_total_score is not None:
        score_text = f"SCORE: {investor_total_score}/100"
    else:
        score_text = "SCORE: Pending"

    verdict_text = f"VERDICT: {investor_verdict if investor_verdict else 'Pending'}"

    score_surface = text_font.render(score_text, True, (130, 240, 180))
    verdict_surface = small_font.render(verdict_text, True, (255, 220, 120))

    screen.blit(score_surface, (panel.x + 16, panel.y + 50))
    screen.blit(verdict_surface, (panel.x + 16, panel.y + 82))

    y = panel.y + 112

    if investor_score:
        score_lines = [
            ("Problem clarity", 15),
            ("Market opportunity", 15),
            ("Differentiation", 15),
            ("Business model", 15),
            ("Feasibility", 10),
            ("Competition", 10),
            ("Scalability", 10),
            ("Pitch quality", 10)
        ]

        left_x = panel.x + 18
        right_x = panel.x + 275
        sy = y

        for index, (key, max_score) in enumerate(score_lines):
            value = investor_score.get(key, "-")
            text = f"{key}: {value}/{max_score}"

            surface = tiny_font.render(text, True, (215, 230, 250))

            if index < 4:
                screen.blit(surface, (left_x, sy + index * 18))
            else:
                screen.blit(surface, (right_x, sy + (index - 4) * 18))

        y += 88

    feedback_text = (
        f"STRONGEST POINT: {investor_feedback.get('strongest_point', '')}\n"
        f"BIGGEST RISK: {investor_feedback.get('biggest_risk', '')}\n\n"
        f"What convinced me: {investor_feedback.get('what_convinced_me', '')}\n"
        f"What worried me: {investor_feedback.get('what_worried_me', '')}\n"
        f"What I would investigate next: {investor_feedback.get('what_investigate_next', '')}\n"
        f"What you should improve: {investor_feedback.get('what_improve', '')}"
    )

    draw_wrapped_text(
        feedback_text,
        panel.x + 18,
        y,
        panel.width - 36,
        tiny_font,
        (225, 230, 245),
        max_lines=12
    )

    draw_button(geoid_try_again_rect, "TRY AGAIN", (35, 120, 210), (130, 200, 255), small_font)
    draw_button(geoid_back_room_rect, "BACK TO ROOM", (85, 90, 110), (140, 145, 165), small_font)


def draw_confirm_exit():
    draw_geoid_background()
    draw_geoid_header("END INVESTOR MEETING?")

    box = pygame.Rect(230, 190, 520, 260)
    draw_panel(box, (28, 22, 34), (230, 120, 120), 14)

    draw_wrapped_text(
        "Are you sure you want to end the investor meeting?",
        box.x + 30,
        box.y + 45,
        box.width - 60,
        text_font,
        (255, 240, 240),
        max_lines=3
    )

    draw_wrapped_text(
        "This will stop the pitch simulation and generate the final investor assessment from whatever has been discussed so far.",
        box.x + 30,
        box.y + 115,
        box.width - 60,
        small_font,
        (235, 220, 220),
        max_lines=4
    )

    draw_button(geoid_confirm_end_rect, "END MEETING", (140, 60, 60), (240, 120, 120), small_font)
    draw_button(geoid_confirm_continue_rect, "CONTINUE", (35, 145, 95), (130, 240, 170), small_font)


def draw_geoid_screen():
    if investor_phase == "intro":
        draw_investor_intro()
    elif investor_phase == "pitch":
        draw_pitch_screen()
    elif investor_phase == "investor_qa":
        draw_investor_qa()
    elif investor_phase == "offer":
        draw_offer_screen()
    elif investor_phase == "complete":
        draw_final_feedback()
    elif investor_phase == "confirm_exit":
        draw_confirm_exit()


def handle_geoid_click(pos):
    global current_screen
    global investor_phase
    global investor_previous_phase

    if investor_phase == "intro":
        if geoid_start_rect.collidepoint(pos):
            start_investor_meeting()
            return

        if geoid_intro_back_rect.collidepoint(pos):
            current_screen = previous_screen
            return

    elif investor_phase == "pitch":
        if geoid_speak_rect.collidepoint(pos):
            capture_pitch_speech()
            return

        if geoid_end_rect.collidepoint(pos):
            investor_previous_phase = investor_phase
            investor_phase = "confirm_exit"
            return

    elif investor_phase == "investor_qa":
        if geoid_speak_rect.collidepoint(pos):
            process_investor_answer()
            return

        if geoid_end_rect.collidepoint(pos):
            investor_previous_phase = investor_phase
            investor_phase = "confirm_exit"
            return

    elif investor_phase == "offer":
        if geoid_accept_rect.collidepoint(pos):
            accept_offer()
            return

        if geoid_counter_rect.collidepoint(pos):
            process_counter_offer()
            return

        if geoid_end_rect.collidepoint(pos):
            investor_previous_phase = investor_phase
            investor_phase = "confirm_exit"
            return

    elif investor_phase == "confirm_exit":
        if geoid_confirm_end_rect.collidepoint(pos):
            end_investor_meeting()
            return

        if geoid_confirm_continue_rect.collidepoint(pos):
            investor_phase = investor_previous_phase
            return

    elif investor_phase == "complete":
        if geoid_try_again_rect.collidepoint(pos):
            reset_investor_simulation()
            start_investor_meeting()
            return

        if geoid_back_room_rect.collidepoint(pos):
            reset_investor_simulation()
            current_screen = previous_screen
            return


# ============================================================
# LOCK FUNCTIONS
# ============================================================

def draw_code_plain(code, x, y, max_lines=18):
    lines = code.split("\n")

    for index, line in enumerate(lines[:max_lines]):
        surface = code_font.render(line, True, (245, 245, 245))
        screen.blit(surface, (x, y + index * 18))


def draw_code_highlighted(code, x, y, max_lines=18):
    default_color = (245, 245, 245)
    comment_color = (95, 180, 95)
    bracket_color = (255, 220, 80)
    string_color = (255, 180, 120)
    keyword_color = (190, 150, 255)

    lines = code.split("\n")

    for line_index, line in enumerate(lines[:max_lines]):
        cursor_x = x
        line_y = y + line_index * 18
        i = 0

        while i < len(line):
            char = line[i]

            if char == "#":
                token = line[i:]
                surface = code_font.render(token, True, comment_color)
                screen.blit(surface, (cursor_x, line_y))
                break

            if char in ["'", '"']:
                token = char
                quote = char
                i += 1

                while i < len(line):
                    token += line[i]

                    if line[i] == quote:
                        i += 1
                        break

                    i += 1

                surface = code_font.render(token, True, string_color)
                screen.blit(surface, (cursor_x, line_y))
                cursor_x += surface.get_width()
                continue

            if char in "(){}[]":
                surface = code_font.render(char, True, bracket_color)
                screen.blit(surface, (cursor_x, line_y))
                cursor_x += surface.get_width()
                i += 1
                continue

            if char.isalpha() or char == "_":
                token = char
                i += 1

                while i < len(line) and (line[i].isalnum() or line[i] == "_"):
                    token += line[i]
                    i += 1

                color = keyword_color if token in ["import", "from"] else default_color
                surface = code_font.render(token, True, color)
                screen.blit(surface, (cursor_x, line_y))
                cursor_x += surface.get_width()
                continue

            surface = code_font.render(char, True, default_color)
            screen.blit(surface, (cursor_x, line_y))
            cursor_x += surface.get_width()
            i += 1


def draw_dropdown(
    rect,
    selected_value,
    placeholder,
    options,
    is_open,
    max_visible=6
):
    pygame.draw.rect(screen, (38, 42, 55), rect, border_radius=6)
    pygame.draw.rect(screen, (120, 130, 155), rect, width=2, border_radius=6)

    label = selected_value if selected_value else placeholder

    label_surface = small_font.render(label, True, (245, 245, 245))
    screen.blit(label_surface, (rect.x + 8, rect.y + 8))

    arrow = small_font.render("▼", True, (245, 245, 245))
    screen.blit(arrow, (rect.right - 22, rect.y + 8))

    option_rects = []

    if is_open:
        visible_options = options[:max_visible]

        for index, option in enumerate(visible_options):
            option_rect = pygame.Rect(
                rect.x,
                rect.bottom + index * rect.height,
                rect.width,
                rect.height
            )

            pygame.draw.rect(screen, (50, 55, 70), option_rect)
            pygame.draw.rect(screen, (120, 130, 155), option_rect, width=1)

            option_surface = small_font.render(option, True, (245, 245, 245))
            screen.blit(option_surface, (option_rect.x + 8, option_rect.y + 8))

            option_rects.append((option, option_rect))

    return option_rects


def draw_lock_vulnerabilities():
    vulnerabilities = [
        "Vulnerability 1",
        "API accepts:",
        "amount = -500",
        "What happens?",
        "Financial manipulation.",
        "",
        "Vulnerability 2",
        "/user/102 -> /user/103",
        "Sees someone else data.",
        "Broken access control / IDOR",
        "",
        "Vulnerability 3",
        "Login: admin",
        "password123",
        "Weak authentication.",
        "",
        "Vulnerability 4",
        "Payment unavailable.",
        '"Probably succeeded."',
        "Dangerous.",
        "Fail closed + reconcile",
        "",
        "Vulnerability 5",
        "Downstream no response.",
        "System waits forever.",
        "Timeout + circuit breaker"
    ]

    x = 663
    y = 60

    for line in vulnerabilities:
        if line == "":
            y += 6
            continue

        surface = tiny_font.render(line, True, (70, 235, 120))
        screen.blit(surface, (x, y))
        y += 16


def ask_lock_agent():
    global lock_code_text
    global lock_evaluation_text
    global lock_status_text
    global lock_highlight_enabled
    global lock_help_open

    if client is None:
        lock_evaluation_text = (
            "OpenAI API key is not configured. "
            "Hint: validate the amount so negative transfers are rejected."
        )
        lock_status_text = "OpenAI API key not configured."
        lock_highlight_enabled = True
        return

    if not lock_selected_language or not lock_selected_fix:
        lock_status_text = "Choose both a language and a fix category."
        return

    lock_status_text = "Security mentor is reviewing..."

    draw_lock_screen()
    pygame.display.flip()

    system_prompt = """
You are a secure coding mentor in a hackathon escape room.

Return ONLY valid JSON with exactly these keys:
{
  "code": "corrected and properly formatted code",
  "evaluation": "two short sentences evaluating the chosen fix"
}

Do not use markdown fences.
The corrected code should match the selected programming language.
Make the code concise and readable.

If the fix is Validate input, prevent negative or invalid transfer amounts.
If Authorization, ensure the authenticated user can transfer from the source account.
If Authentication, focus on identity verification.
If Rate limiting, focus on abuse control.
If Encryption, protect data in transit or at rest.
If Audit logging, record security-relevant transfer events.
If Secrets management, avoid hard-coded secrets.
If Timeout, Retry, Circuit breaker, Fail closed, Fail open, or Monitoring,
focus on safe production behaviour for payment systems.

Prefer fail-closed behaviour for financial transfers when uncertain.
"""

    user_prompt = f"""
Selected language:
{lock_selected_language}

Selected fix category:
{lock_selected_fix}

Current editor content:
{lock_code_text}

Task:
Return corrected code and a two-sentence evaluation.

Important vulnerability:
An attacker may try amount = -500.

Financial APIs must not allow negative or invalid transfer amounts.
"""

    try:
        response = client.responses.create(
            model="gpt-5-mini",
            instructions=system_prompt,
            input=user_prompt
        )

        raw_text = response.output_text.strip()

        try:
            parsed = json.loads(raw_text)

            lock_code_text = parsed.get("code", lock_code_text)
            lock_evaluation_text = parsed.get("evaluation", "Review complete.")

        except Exception:
            lock_code_text = raw_text
            lock_evaluation_text = (
                "The mentor returned a fix, but not in structured JSON. "
                "Check whether the solution rejects unsafe financial inputs."
            )

        lock_status_text = "Help applied. Syntax highlighting enabled."
        lock_highlight_enabled = True
        lock_help_open = False

    except Exception as e:
        lock_evaluation_text = (
            "The security mentor could not respond. "
            "A safe transfer API should validate amount > 0 and fail closed."
        )
        lock_status_text = "AI error."
        lock_highlight_enabled = True

        print("Lock OpenAI error:", e)


def reset_lock_screen():
    global lock_code_text
    global lock_evaluation_text
    global lock_status_text
    global lock_editor_active
    global lock_highlight_enabled
    global lock_help_open
    global lock_language_dropdown_open
    global lock_fix_dropdown_open
    global lock_selected_language
    global lock_selected_fix

    lock_code_text = default_lock_code

    lock_evaluation_text = (
        "Click Help, choose a language and fix category, "
        "then the security mentor will suggest a safer version."
    )

    lock_status_text = "Identify the vulnerability in this transfer payload."

    lock_editor_active = False
    lock_highlight_enabled = False
    lock_help_open = False
    lock_language_dropdown_open = False
    lock_fix_dropdown_open = False
    lock_selected_language = None
    lock_selected_fix = None


# ============================================================
# DRAW LAPTOP SCREEN
# ============================================================

def draw_laptop_screen():
    screen.blit(laptop_background, (0, 0))

    screen.blit(speak_image, speak_rect)
    screen.blit(listen_image, listen_rect)

    draw_button(clear_rect, "CLEAR", (65, 65, 80))
    draw_button(back_rect, "BACK", (65, 65, 80))

    speech_box = pygame.Rect(20, 20, 350, 90)

    pygame.draw.rect(screen, (245, 245, 245), speech_box, border_radius=10)
    pygame.draw.rect(screen, (80, 80, 100), speech_box, width=2, border_radius=10)

    speech_label = small_font.render("YOUR REQUIREMENTS", True, (50, 50, 60))
    screen.blit(speech_label, (speech_box.x + 10, speech_box.y + 7))

    speech_display = (
        user_speech_text
        if user_speech_text
        else
        "Click SPEAK and describe your solution..."
    )

    draw_wrapped_text(
        speech_display,
        speech_box.x + 10,
        speech_box.y + 30,
        speech_box.width - 20,
        small_font,
        (40, 40, 45),
        max_lines=3
    )

    for category, data in architecture_categories.items():
        box = data["box"]

        pygame.draw.rect(screen, (235, 235, 240), box, border_radius=12)

        category_surface = small_font.render(category, True, (35, 35, 45))
        screen.blit(category_surface, (box.x + 8, box.y - 18))

        for choice in choice_buttons[category]:
            rect = choice["rect"]

            if selected_choices[category] == choice["name"]:
                pygame.draw.rect(
                    screen,
                    (30, 120, 255),
                    rect.inflate(6, 6),
                    width=4,
                    border_radius=8
                )

            screen.blit(choice["image"], rect)

    status_box = pygame.Rect(20, 500, 350, 80)

    pygame.draw.rect(screen, (245, 245, 245), status_box, border_radius=10)
    pygame.draw.rect(screen, (80, 80, 100), status_box, width=2, border_radius=10)

    agent_label = small_font.render("ARCHITECT AGENT", True, (40, 40, 50))
    screen.blit(agent_label, (status_box.x + 10, status_box.y + 7))

    display_status = ai_response_text if ai_response_text else status_text

    draw_wrapped_text(
        display_status,
        status_box.x + 10,
        status_box.y + 29,
        status_box.width - 20,
        small_font,
        (40, 40, 45),
        max_lines=3
    )


# ============================================================
# DRAW BUILDING SCREEN
# ============================================================

def draw_building_screen():
    screen.blit(building_background, (0, 0))

    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 25))
    screen.blit(overlay, (0, 0))

    title_box = pygame.Rect(20, 15, 760, 55)
    draw_panel(title_box, (28, 32, 48), (95, 105, 150), 12)

    title = text_font.render(
        "11:00 PM PROD INCIDENT - TEAMS CALL",
        True,
        (255, 255, 255)
    )

    screen.blit(title, (title_box.x + 18, title_box.y + 16))

    status_surface = small_font.render(
        building_status_text,
        True,
        (230, 230, 240)
    )

    screen.blit(status_surface, (title_box.x + 430, title_box.y + 20))

    intern_box = pygame.Rect(35, 95, 350, 360)
    user_box = pygame.Rect(415, 95, 350, 360)

    for box in [intern_box, user_box]:
        pygame.draw.rect(screen, (245, 245, 250), box, border_radius=14)
        pygame.draw.rect(screen, (95, 95, 120), box, width=2, border_radius=14)

    intern_label = text_font.render("Panicked Intern", True, (35, 35, 45))
    user_label = text_font.render("Your Guidance", True, (35, 35, 45))

    screen.blit(intern_label, (intern_box.x + 15, intern_box.y + 15))
    screen.blit(user_label, (user_box.x + 15, user_box.y + 15))

    intern_display = (
        building_ai_text
        if building_ai_text
        else
        "The intern has not joined yet. Press CALL."
    )

    user_display = (
        building_user_text
        if building_user_text
        else
        "Your spoken response will appear here after you press TALK."
    )

    draw_wrapped_text(
        intern_display,
        intern_box.x + 15,
        intern_box.y + 55,
        intern_box.width - 30,
        small_font,
        (35, 35, 45),
        max_lines=14
    )

    draw_wrapped_text(
        user_display,
        user_box.x + 15,
        user_box.y + 55,
        user_box.width - 30,
        small_font,
        (35, 35, 45),
        max_lines=14
    )

    architecture_box = pygame.Rect(35, 465, 730, 45)
    pygame.draw.rect(screen, (25, 28, 40), architecture_box, border_radius=10)

    architecture_display = (
        "Laptop choices: "
        + ", ".join(
            [
                f"{category}={choice if choice else 'None'}"
                for category, choice in selected_choices.items()
            ]
        )
    )

    draw_wrapped_text(
        architecture_display,
        architecture_box.x + 12,
        architecture_box.y + 13,
        architecture_box.width - 24,
        tiny_font,
        (235, 235, 245),
        max_lines=1
    )

    draw_button(building_reset_rect, "RESET", (95, 95, 110))
    draw_button(
        building_call_rect,
        "TALK" if building_call_active else "CALL",
        (30, 150, 85)
    )
    draw_button(building_back_rect, "BACK", (95, 95, 110))


# ============================================================
# DRAW LOCK SCREEN
# ============================================================

def draw_lock_screen():
    screen.blit(lock_background, (0, 0))

    instruction_surface = tiny_font.render(
        "Find the vulnerability in this transfer payload. Hint: what if amount becomes negative?",
        True,
        (240, 240, 240)
    )

    screen.blit(instruction_surface, (183, 12))

    pygame.draw.rect(screen, (30, 30, 30), lock_editor_rect)

    pygame.draw.rect(
        screen,
        (90, 170, 255) if lock_editor_active else (85, 85, 95),
        lock_editor_rect,
        width=2
    )

    previous_clip = screen.get_clip()
    screen.set_clip(lock_editor_rect)

    code_x = lock_editor_rect.x + 12
    code_y = lock_editor_rect.y + 14

    if lock_highlight_enabled:
        draw_code_highlighted(lock_code_text, code_x, code_y, max_lines=17)
    else:
        draw_code_plain(lock_code_text, code_x, code_y, max_lines=17)

    if lock_editor_active:
        lines = lock_code_text.split("\n")
        cursor_line = min(len(lines) - 1, 16)

        cursor_x = code_x + code_font.size(lines[-1][:50])[0]
        cursor_y = code_y + cursor_line * 18

        pygame.draw.line(
            screen,
            (245, 245, 245),
            (cursor_x + 2, cursor_y),
            (cursor_x + 2, cursor_y + 16),
            width=1
        )

    screen.set_clip(previous_clip)

    draw_lock_vulnerabilities()

    status_box = pygame.Rect(183, 425, 423, 88)

    draw_panel(status_box, (24, 27, 36), (80, 90, 115), 8)

    status_title = small_font.render("SECURITY MENTOR", True, (220, 220, 240))
    screen.blit(status_title, (status_box.x + 10, status_box.y + 8))

    draw_wrapped_text(
        lock_status_text + " " + lock_evaluation_text,
        status_box.x + 10,
        status_box.y + 30,
        status_box.width - 20,
        tiny_font,
        (230, 230, 235),
        max_lines=3
    )

    if lock_help_open:
        draw_dropdown(
            lock_language_dropdown_rect,
            lock_selected_language,
            "Language",
            lock_languages,
            lock_language_dropdown_open,
            max_visible=6
        )

        draw_dropdown(
            lock_fix_dropdown_rect,
            lock_selected_fix,
            "Fix category",
            lock_fix_categories,
            lock_fix_dropdown_open,
            max_visible=6
        )
    else:
        hint_surface = tiny_font.render(
            "Click HELP to choose language + fix category.",
            True,
            (230, 230, 235)
        )

        screen.blit(hint_surface, (183, 390))

    draw_button(lock_help_rect, "HELP", (40, 115, 180))
    draw_button(lock_reset_rect, "RESET", (90, 90, 105))
    draw_button(lock_back_rect, "BACK", (90, 90, 105))


def handle_lock_click(pos):
    global current_screen
    global lock_editor_active
    global lock_help_open
    global lock_language_dropdown_open
    global lock_fix_dropdown_open
    global lock_selected_language
    global lock_selected_fix
    global lock_status_text

    if lock_back_rect.collidepoint(pos):
        current_screen = previous_screen
        return

    if lock_reset_rect.collidepoint(pos):
        reset_lock_screen()
        return

    if lock_help_rect.collidepoint(pos):
        if not lock_help_open:
            lock_help_open = True
            lock_status_text = "Choose a language and fix category."
        else:
            ask_lock_agent()

        return

    if lock_editor_rect.collidepoint(pos):
        lock_editor_active = True
    else:
        lock_editor_active = False

    if lock_help_open:
        if lock_language_dropdown_rect.collidepoint(pos):
            lock_language_dropdown_open = not lock_language_dropdown_open
            lock_fix_dropdown_open = False
            return

        if lock_fix_dropdown_rect.collidepoint(pos):
            lock_fix_dropdown_open = not lock_fix_dropdown_open
            lock_language_dropdown_open = False
            return

        if lock_language_dropdown_open:
            for index, option in enumerate(lock_languages[:6]):
                option_rect = pygame.Rect(
                    lock_language_dropdown_rect.x,
                    lock_language_dropdown_rect.bottom + index * lock_language_dropdown_rect.height,
                    lock_language_dropdown_rect.width,
                    lock_language_dropdown_rect.height
                )

                if option_rect.collidepoint(pos):
                    lock_selected_language = option
                    lock_language_dropdown_open = False
                    lock_status_text = "Language selected. Now choose a fix category."

                    if lock_selected_fix:
                        ask_lock_agent()

                    return

        if lock_fix_dropdown_open:
            for index, option in enumerate(lock_fix_categories[:6]):
                option_rect = pygame.Rect(
                    lock_fix_dropdown_rect.x,
                    lock_fix_dropdown_rect.bottom + index * lock_fix_dropdown_rect.height,
                    lock_fix_dropdown_rect.width,
                    lock_fix_dropdown_rect.height
                )

                if option_rect.collidepoint(pos):
                    lock_selected_fix = option
                    lock_fix_dropdown_open = False
                    lock_status_text = "Fix category selected."

                    if lock_selected_language:
                        ask_lock_agent()

                    return


def handle_lock_keydown(event):
    global lock_code_text
    global lock_highlight_enabled

    if not lock_editor_active:
        return

    lock_highlight_enabled = False

    if event.key == pygame.K_BACKSPACE:
        lock_code_text = lock_code_text[:-1]

    elif event.key == pygame.K_RETURN:
        lock_code_text += "\n"

    elif event.key == pygame.K_TAB:
        lock_code_text += "   "

    elif event.key == pygame.K_ESCAPE:
        pass

    else:
        if event.unicode:
            lock_code_text += event.unicode


# ============================================================
# GENERIC OBJECT SCREEN
# ============================================================

def draw_object_screen(object_name):
    screen.fill((25, 25, 35))

    title = title_font.render(object_name, True, (255, 255, 255))
    title_rect = title.get_rect(center=(WINDOW_WIDTH // 2, 100))
    screen.blit(title, title_rect)

    message = text_font.render(
        f"You opened the {object_name}!",
        True,
        (220, 220, 220)
    )

    message_rect = message.get_rect(center=(WINDOW_WIDTH // 2, 200))
    screen.blit(message, message_rect)

    generic_back_rect = pygame.Rect(300, 500, 200, 60)
    draw_button(generic_back_rect, "BACK", (70, 70, 90))


# ============================================================
# MAIN GAME LOOP
# ============================================================

running = True

while running:

    update_investor_timer_state()

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:

            if current_screen == "Lock":
                handle_lock_keydown(event)

            elif current_screen == "Cloud":
                handle_cloud_keydown(event)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

            if current_screen == "room":

                if buttons["Laptop"]["rect"].collidepoint(event.pos):
                    print("LAPTOP CLICKED!")
                    previous_screen = current_screen
                    current_screen = "Laptop"

                else:
                    for name, button in buttons.items():

                        if name == "Laptop":
                            continue

                        if button["rect"].collidepoint(event.pos):
                            print(f"{name} clicked!")
                            previous_screen = current_screen
                            current_screen = name
                            break

            elif current_screen == "Laptop":

                if speak_rect.collidepoint(event.pos):
                    speech_to_text()

                elif listen_rect.collidepoint(event.pos):
                    ask_architecture_agent()

                elif clear_rect.collidepoint(event.pos):
                    clear_choices()

                elif back_rect.collidepoint(event.pos):
                    current_screen = previous_screen

                else:
                    choice_clicked = False

                    for category, choices in choice_buttons.items():
                        for choice in choices:

                            if choice["rect"].collidepoint(event.pos):
                                selected_choices[category] = choice["name"]

                                print(category, "->", choice["name"])

                                choice_clicked = True
                                break

                        if choice_clicked:
                            break

            elif current_screen == "Building":

                if building_call_rect.collidepoint(event.pos):
                    if building_call_active:
                        continue_building_call()
                    else:
                        start_building_call()

                elif building_reset_rect.collidepoint(event.pos):
                    reset_building_call()

                elif building_back_rect.collidepoint(event.pos):
                    current_screen = previous_screen

            elif current_screen == "Lock":

                handle_lock_click(event.pos)

            elif current_screen == "Cloud":

                handle_cloud_input(event.pos)

            elif current_screen == "GeoID":

                handle_geoid_click(event.pos)

            else:
                generic_back_rect = pygame.Rect(300, 500, 200, 60)

                if generic_back_rect.collidepoint(event.pos):
                    current_screen = previous_screen

    if current_screen == "room":

        screen.fill((0, 0, 0))
        screen.blit(background, (offset_x, offset_y))

        for button in buttons.values():
            screen.blit(button["image"], button["rect"])

    elif current_screen == "Laptop":

        draw_laptop_screen()

    elif current_screen == "Building":

        draw_building_screen()

    elif current_screen == "Lock":

        draw_lock_screen()

    elif current_screen == "Cloud":

        draw_cloud_screen()

    elif current_screen == "GeoID":

        draw_geoid_screen()

    else:

        draw_object_screen(current_screen)

    pygame.display.flip()


pygame.quit()
